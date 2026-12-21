"""Tools / tech stack card -> assets/tools.svg. Edit ROWS and rerun: python3 scripts/tools.py"""
import base64, pathlib
from xml.sax.saxutils import escape
ROOT = pathlib.Path(__file__).resolve().parent.parent
ROWS = [
    ("Languages", ["Python", "SQL", "Java", "JavaScript", "TypeScript"]),
    ("Data & BI", ["SQL Server", "SSIS", "SSAS", "Power BI", "PostgreSQL", "MySQL", "Oracle"]),
    ("AI", ["LLM tool calling", "Gemini API", "Ollama"]),
    ("Web", ["HTML", "CSS", "React", "Node.js"]),
    ("Tools", ["Git", "GitHub", "Docker", "Odoo", "VS Code", "Figma"]),
]
W, ROW, PAD, LX, VX = 1300, 64, 30, 40, 250

def b64(n):
    return base64.b64encode((ROOT / "assets/fonts" / n).read_bytes()).decode()

from fontTools.ttLib import TTFont
_MED = TTFont(ROOT / "assets/fonts/NotoSerif-Medium-subset.woff")
_CMAP, _HMTX, _UPM = _MED.getBestCmap(), _MED["hmtx"], _MED["head"].unitsPerEm

def tw(s, size):  # real advance width from the embedded font
    return sum(_HMTX[_CMAP[ord(c)]][0] for c in s if ord(c) in _CMAP) * size / _UPM

H = PAD * 2 + ROW * len(ROWS) - 14
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', f"""<style>
@font-face {{ font-family: "NotoSerifT"; font-weight: 400; src: url(data:font/woff;base64,{b64("NotoSerif-Regular-subset.woff")}) format("woff"); }}
@font-face {{ font-family: "NotoSerifT"; font-weight: 500; src: url(data:font/woff;base64,{b64("NotoSerif-Medium-subset.woff")}) format("woff"); }}
text {{ font-family: "NotoSerifT", "Noto Serif", Georgia, serif; }}
.k {{ font-size: 19px; fill: #8f6266; }}
.v {{ font-size: 22px; font-weight: 500; fill: #f4e9e9; }}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="#150204" stroke="#3f050a"/>
<rect x="0" y="22" width="4" height="{H - 44}" fill="#e0262e"/>"""]
for i, (k, vals) in enumerate(ROWS):
    y = PAD + i * ROW + 30
    if i:
        out.append(f'<line x1="{LX}" y1="{y - 40}" x2="{W - LX}" y2="{y - 40}" stroke="#2a0509"/>')
    out.append(f'<text class="k" x="{LX}" y="{y}">{escape(k)}</text>')
    x = VX
    for j, v in enumerate(vals):
        if j:
            out.append(f'<rect x="{x - 24:.0f}" y="{y - 11}" width="6" height="6" transform="rotate(45 {x - 21:.0f} {y - 8})" fill="#e0262e"/>')
        out.append(f'<text class="v" x="{x:.0f}" y="{y}">{escape(v)}</text>')
        x += tw(v, 22) + 42
out.append("</svg>")
(ROOT / "assets/tools.svg").write_text("\n".join(out), encoding="utf-8")
