# Bech32 checksums in Makoto

The Kamotsu package `bech32` implements the six checksum digits for BIP-173 Bech32
and BIP-350 Bech32m over a human-readable part and binary data. It validates ASCII
range, uniform case, HRP length and the 1023-character BCH code limit.
The string encoder writes lowercase text and the decoder checks a selected HRP,
checksum variant and uniform case before releasing payload bytes. ZIP32 seed
fingerprints use this checked-string behavior with HRP `zip32seedfp`.
Iroha's I105 single-key account representation uses Bech32m with HRP `snx`
over its canonical controller bytes before mapping the digits into the I105 alphabet.

Run `kamotsu test --native` from this repository. The checked native conformance
driver takes its expected results from the Rust bech32 crate resolved in the Iroha workspace.

```sh
python3 conformance/check.py --kamotsu "$KAMOTSU" --rlib "$BECH32_RLIB" --zip32-rlib "$ZIP32_RLIB"
```

[Apache License 2.0](LICENSE)
