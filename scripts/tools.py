"""Tools / tech stack card -> assets/tools.svg. Edit ROWS and rerun: python3 scripts/tools.py

Text uses the GitHub UI font (system font of the viewer), so each row is one flowing <text>:
the browser lays the words out with the real font and the red separators stay evenly spaced.
"""
import pathlib
from xml.sax.saxutils import escape
import sys as _sys; _sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from theme import paint
ROOT = pathlib.Path(__file__).resolve().parent.parent
ROWS = [
    ("Languages", ["Python", "SQL", "Java", "JavaScript", "TypeScript"]),
    ("Data & BI", ["SQL Server", "SSIS", "SSAS", "Power BI", "PostgreSQL", "MySQL", "Oracle"]),
    ("AI", ["LLM tool calling", "Gemini API", "Ollama"]),
    ("Web", ["HTML", "CSS", "React", "Node.js"]),
    ("Tools", ["Git", "GitHub", "Docker", "Odoo", "VS Code", "Figma"]),
]
W, ROW, PAD, LX, VX = 1300, 64, 30, 40, 250
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
SEP = '<tspan class="sep" dx="16" dy="-2">\u25C6</tspan><tspan dx="16" dy="2">'

H = PAD * 2 + ROW * len(ROWS) - 14
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', f"""<style>
text {{ font-family: {FONT}; }}
.k {{ font-size: 19px; fill: #8f6266; }}
.v {{ font-size: 22px; font-weight: 600; fill: #f4e9e9; }}
.sep {{ font-size: 11px; fill: #e0262e; }}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="#150204" stroke="#3f050a"/>
<rect x="0" y="22" width="4" height="{H - 44}" fill="#e0262e"/>"""]
for i, (k, vals) in enumerate(ROWS):
    y = PAD + i * ROW + 30
    if i:
        out.append(f'<line x1="{LX}" y1="{y - 40}" x2="{W - LX}" y2="{y - 40}" stroke="#2a0509"/>')
    out.append(f'<text class="k" x="{LX}" y="{y}">{escape(k)}</text>')
    body = "<tspan>" + "</tspan>".join([escape(vals[0])] + [SEP + escape(v) for v in vals[1:]]) + "</tspan>"
    out.append(f'<text class="v" x="{VX}" y="{y}">{body}</text>')
out.append("</svg>")
(ROOT / "assets/tools.svg").write_text(paint("\n".join(out) + "\n"), encoding="utf-8")
