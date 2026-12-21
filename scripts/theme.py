"""Colour theme for every generated card and HUD panel.

The generators are written with the red palette; paint() swaps those colours for the active theme
just before each SVG is saved. Switch themes by editing scripts/theme.json ({"theme": "blue"} or "red")
and rerunning the scripts (or the daily workflow).
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent

# red (source) colour -> blue colour
BLUE = {
    "#e0262e": "#4a6cf7",   # accent: bars, separators, hexagons
    "#ff4d55": "#7f97f2",   # accent text (project stack line)
    "#150204": "#04082c",   # card background
    "#3f050a": "#111f69",   # card border
    "#2a0509": "#0e113e",   # dividers
    "#8f6266": "#6a72a8",   # muted labels
    "#d2bfc1": "#cbcddb",   # body text
    "#f4e9e9": "#eaf1ff",   # headings, values
    "#ff6b70": "#7f97f2", "#a6151f": "#2f49b8", "#f4b4b7": "#b4c3fb", "#620710": "#172e80",   # language shades
}
THEMES = {"red": {}, "blue": BLUE}


def active():
    try:
        return json.loads((HERE / "theme.json").read_text())["theme"]
    except Exception:
        return "red"


def paint(svg):
    for src, dst in THEMES.get(active(), {}).items():
        svg = re.sub(src, dst, svg, flags=re.I)
    return svg
