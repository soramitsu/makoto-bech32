"""Compare the six checksum digits with rust-bech32 0.11.1 on binary payloads."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--rlib", type=Path, required=True)
parser.add_argument("--zip32-rlib", type=Path, required=True)
parser.add_argument("--kamotsu", type=Path, required=True)
args = parser.parse_args()
with tempfile.TemporaryDirectory(prefix="bech32-comparison-") as temp:
    root = Path(temp).resolve()
    crate = args.rlib.resolve(strict=True)
    subprocess.run(["rustc", "--edition=2024", HERE / "reference.rs", "--extern", f"bech32={crate}",
                    "--extern", f"zip32={args.zip32_rlib.resolve(strict=True)}", "-L", f"dependency={crate.parent}", "-o", root / "oracle"], check=True)
    (root / "src").mkdir()
    (root / "src/main.mkt").write_bytes((HERE / "driver.mkt").read_bytes())
    (root / "Kamotsu.toml").write_text(
        '[package]\nname = "parity"\nversion = "0.1.0"\nedition = "2027"\n[toolchain]\nmakoto = "0.1.0"\n'
        f'[dependencies]\nbech32 = {{ path = {json.dumps(os.path.relpath(HERE.parent, root))} }}\n[capabilities]\nio = true\n')
    subprocess.run([args.kamotsu.resolve(), "build"], cwd=root, check=True)
    fixtures = subprocess.check_output([root / "oracle"])
    count = int(subprocess.check_output([root / "target/debug/parity"], input=fixtures))
    if count != 620:
        raise AssertionError(f"unexpected comparison count {count}")
    print(f"{count} encodings and refusals matched Rust bech32, including the ZIP32 fingerprint consumer.")
