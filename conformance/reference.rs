//! Feed checksum digits and encoding refusals from rust-bech32 to the native Makoto comparator.
use std::io::{self, Write};
use bech32::{Bech32, Bech32m, Hrp};

fn main() -> io::Result<()> {
    let alphabet = b"qpzry9x8gf2tvdw0s3jn54khce6mua7l";
    let mut stream = io::BufWriter::new(io::stdout().lock());
    for hrp in ["a", "SNX", "some.network", "MIXed"] {
        for len in (0..56).chain([90, 253, 590, 633, 634, 635]) {
            for variant in [0u8, 1] {
                let data: Vec<_> = (0..len).map(|i| (i * 79 + len) as u8).collect();
                let encoded = Hrp::parse(hrp).ok().and_then(|h| if variant == 0 {
                    bech32::encode::<Bech32>(h, &data).ok()
                } else {
                    bech32::encode::<Bech32m>(h, &data).ok()
                });
                stream.write_all(&[variant, hrp.len() as u8])?;
                stream.write_all(hrp.as_bytes())?;
                stream.write_all(&(len as u16).to_le_bytes())?;
                stream.write_all(&data)?;
                match encoded {
                    Some(s) => {
                        stream.write_all(&[1])?;
                        for &c in &s.as_bytes()[s.len() - 6..] {
                            let digit = alphabet.iter().position(|&a| a == c.to_ascii_lowercase()).unwrap();
                            stream.write_all(&[digit as u8])?;
                        }
                    }
                    None => stream.write_all(&[0])?,
                }
            }
        }
    }
    Ok(())
}
