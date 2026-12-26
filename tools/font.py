"""Install only the licensed Bold face into the ignored local font directory."""

import sys
from pathlib import Path
from zipfile import ZipFile

name = "Cartridge-Bold.woff2"
source = Path(sys.argv[1]).expanduser()
if not source.is_file():
    sys.exit(
        "Set CARTRIDGE to the owner-supplied Cartridge.zip or Cartridge-Bold.woff2"
    )
if source.suffix.lower() == ".zip":
    with ZipFile(source) as archive:
        data = archive.read("Cartridge/" + name)
elif source.name == name:
    data = source.read_bytes()
else:
    sys.exit("Expected Cartridge.zip or " + name)
if data[:4] != b"wOF2" or int.from_bytes(data[8:12], "big") != len(data):
    sys.exit("Invalid WOFF2 file")
dest = Path("public/fonts") / name
dest.parent.mkdir(exist_ok=True)
dest.write_bytes(data)
