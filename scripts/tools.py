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

def tw(s, size):  # rough Poppins advance width
    return sum((.36 if c in "il.,'|" else .62 if c.isupper() else .3 if c == " " else .56) for c in s) * size

H = PAD * 2 + ROW * len(ROWS) - 14
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', f"""<style>
@font-face {{ font-family: "PoppinsT"; font-weight: 400; src: url(data:font/woff;base64,{b64("Poppins-Regular-subset.woff")}) format("woff"); }}
@font-face {{ font-family: "PoppinsT"; font-weight: 500; src: url(data:font/woff;base64,{b64("Poppins-Medium-subset.woff")}) format("woff"); }}
text {{ font-family: "PoppinsT", "Poppins", "Segoe UI", Helvetica, Arial, sans-serif; }}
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
            out.append(f'<rect x="{x - 21:.0f}" y="{y - 13}" width="6" height="6" transform="rotate(45 {x - 18:.0f} {y - 10})" fill="#e0262e"/>')
        out.append(f'<text class="v" x="{x:.0f}" y="{y}">{escape(v)}</text>')
        x += tw(v, 22) + 42
out.append("</svg>")
(ROOT / "assets/tools.svg").write_text("\n".join(out), encoding="utf-8")
