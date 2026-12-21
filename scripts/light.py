"""Light-mode twins for the profile images.

GitHub shows a <picture> <source media="(prefers-color-scheme: light)"> to viewers on light mode.
This script recolours every generated SVG from the dark theme to the light one (assets/NAME-light.svg)
and wraps each README image that has a light twin in such a <picture>. Raster twins (header GIF,
EVA artwork) are made once by hand and only picked up here. Safe to rerun: it unwraps first.
Usage: python3 scripts/light.py   (run after the other generators)
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import theme  # noqa: E402

cfg = json.loads((ROOT / "scripts" / "theme.json").read_text())
dark, light = theme.THEMES[cfg["theme"]], theme.THEMES.get(cfg.get("light", ""))
readme = ROOT / "README.md"
text = readme.read_text(encoding="utf-8")
# drop wrappers from a previous run
text = re.sub(r'<picture><source media="\(prefers-color-scheme: light\)" srcset="[^"]*" />(<img [^>]*>)</picture>', r"\1", text)

if light:
    # dark colour -> light colour, going through the red source colour both themes are defined from
    swap = {dark.get(src, src).lower(): dst for src, dst in light.items()}
    swap.setdefault("#0d1117", light.get("#0d1117", "#ffffff"))
    pattern = re.compile("|".join(re.escape(k) for k in swap), re.I)
    names = ["tools.svg"] + [p.name for p in sorted((ROOT / "assets").glob("*.svg"))
                             if re.match(r"(project-|stats-|hud-)", p.name) and not p.stem.endswith("-light")]
    for name in names:
        src = ROOT / "assets" / name
        if src.exists():
            out = pattern.sub(lambda m: swap[m.group(0).lower()], src.read_text(encoding="utf-8"))
            (ROOT / "assets" / name.replace(".svg", "-light.svg")).write_text(out, encoding="utf-8")

    def wrap(m):
        tag, name, ext = m.group(0), m.group(1), m.group(2)
        twin = ROOT / "assets" / f"{name}-light.{ext}"
        if not twin.exists():
            return tag
        ver = hashlib.sha1(twin.read_bytes()).hexdigest()[:8]
        return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/{name}-light.{ext}?v={ver}" />'
                f"{tag}</picture>")
    text = re.sub(r'<img [^>]*src="\./assets/([A-Za-z0-9_-]+?)\.(svg|gif|png)\?v=[0-9a-f]+"[^>]*>', wrap, text)

readme.write_text(text, encoding="utf-8")
