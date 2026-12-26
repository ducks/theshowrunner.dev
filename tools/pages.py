"""Stage the public GitHub Pages artifact without copying local preview state."""

import base64
import os
from pathlib import Path
from shutil import copyfile

site = Path("_site")
site.mkdir()
for name in ("favicon.svg", "room.webp", "site.css", "site.js", "typography.css"):
    copyfile(Path("public", name), site / name)

forge = os.environ["FORGE_URL"].rstrip("/") + "/"
for name in ("index.html", "series/index.html"):
    html = Path("public", name).read_text()
    html = html.replace('href="/cutting-floor/', f'href="{forge}')
    target = site / name
    target.parent.mkdir(exist_ok=True)
    target.write_text(html)

font = base64.b64decode(os.environ["CARTRIDGE_BOLD_BASE64"], validate=True)
if not font.startswith(b"wOF2"):
    raise ValueError("Expected the Cartridge Bold WOFF2 webfont")
(site / "fonts").mkdir()
(site / "fonts/Cartridge-Bold.woff2").write_bytes(font)
