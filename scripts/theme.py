"""Colour theme for every generated card and HUD panel.

The generators are written with the red palette; paint() swaps those colours for the active theme
just before each SVG is saved. Switch themes by editing scripts/theme.json ("red", "blue", "mono" or "green")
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
MONO = {
    "#e0262e": "#ededed", "#ff4d55": "#bdbdbd", "#150204": "#111111", "#3f050a": "#2e2e2e",
    "#2a0509": "#1f1f1f", "#8f6266": "#7a7a7a", "#d2bfc1": "#c8c8c8", "#f4e9e9": "#ffffff",
    "#ff6b70": "#bdbdbd", "#a6151f": "#8a8a8a", "#f4b4b7": "#5f5f5f", "#620710": "#3c3c3c",
}
GREEN = {
    "#e0262e": "#39d353", "#ff4d55": "#7ee787", "#150204": "#04140a", "#3f050a": "#0f3d1e",
    "#2a0509": "#0a2614", "#8f6266": "#5f8f6c", "#d2bfc1": "#c3dcc9", "#f4e9e9": "#eafff0",
    "#ff6b70": "#7ee787", "#a6151f": "#238636", "#f4b4b7": "#aff5b4", "#620710": "#0e4429",
}
MONO_LIGHT = {   # the mono theme inverted, for viewers on GitHub's light mode
    "#e0262e": "#1f1f1f", "#ff4d55": "#555555", "#150204": "#f6f8fa", "#3f050a": "#d0d7de",
    "#2a0509": "#e4e7eb", "#8f6266": "#6e7781", "#d2bfc1": "#3d444d", "#f4e9e9": "#111111",
    "#ff6b70": "#555555", "#a6151f": "#888888", "#f4b4b7": "#aaaaaa", "#620710": "#cccccc",
    "#0d1117": "#ffffff",   # HUD panels sit on the page background
}
THEMES = {"red": {}, "blue": BLUE, "mono": MONO, "green": GREEN, "mono-light": MONO_LIGHT}


def active():
    try:
        return json.loads((HERE / "theme.json").read_text())["theme"]
    except Exception:
        return "red"


def paint(svg):
    for src, dst in THEMES.get(active(), {}).items():
        svg = re.sub(src, dst, svg, flags=re.I)
    return svg
