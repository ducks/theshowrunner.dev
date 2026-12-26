"""Stage the public GitHub Pages artifact without copying local preview state."""

import base64
import os
from pathlib import Path
from shutil import copyfile
from render import render

site = Path("_site")
site.mkdir()
for name in ("favicon.svg", "room.webp", "site.css", "site.js", "typography.css"):
    copyfile(Path("public", name), site / name)

forge = os.environ["FORGE_URL"].rstrip("/") + "/"
render(site)
(site / "series").mkdir()
copyfile("public/series/index.html", site / "series/index.html")
for target in site.rglob("index.html"):
    html = target.read_text()
    target.write_text(html.replace('href="/cutting-floor/', f'href="{forge}'))

font = base64.b64decode(os.environ["CARTRIDGE_BOLD_BASE64"], validate=True)
if not font.startswith(b"wOF2"):
    raise ValueError("Expected the Cartridge Bold WOFF2 webfont")
(site / "fonts").mkdir()
(site / "fonts/Cartridge-Bold.woff2").write_bytes(font)
