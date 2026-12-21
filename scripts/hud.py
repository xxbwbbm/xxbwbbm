"""Hexagon HUD panels (NERV-terminal style) -> assets/hud-strip.svg and assets/hud-footer.svg.

Everything is drawn here: a flat-top honeycomb, hazard stripes, EMERGENCY cells, a seven-segment
clock that ticks, gauges that spin, equalizer bars and readouts that change. Animation is SMIL,
which GitHub keeps when the SVG is shown as an image. Deterministic (seeded) so reruns are stable.
Usage: python3 scripts/hud.py
"""
import json
import math
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
RED, BG, EDGE, DARK = "#e0262e", "#0b0102", "#3f050a", "#0b0102"
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
T0 = 10 * 3600 + 31 * 60 + 18          # the clock starts at 10:31:18 and runs from there


def load_stats():
    """Numbers shown in the readouts; the stats script leaves them in assets/stats.json."""
    try:
        return json.loads((ROOT / "assets" / "stats.json").read_text())
    except Exception:
        return {"commits": 435, "total": 529, "current": 3, "longest": 11, "prs": 87}


# ---------------------------------------------------------------- primitives

def hexagon(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * k)):.1f},{cy + r * math.sin(math.radians(60 * k)):.1f}"
                    for k in range(6))


def cycle(i, n, dur, begin):
    """Discrete opacity animation: visible only during slot i of n."""
    if n == 1:
        return ""
    a, b = i / n, (i + 1) / n
    if i == 0:
        vals, keys = "1;0", f"0;{b:.4f}"
    elif i == n - 1:
        vals, keys = "0;1", f"0;{a:.4f}"
    else:
        vals, keys = "0;1;0", f"0;{a:.4f};{b:.4f}"
    return (f'<animate attributeName="opacity" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
            f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')


def readout(x, y, texts, step, cls, anchor="start", begin=0):
    """A line of text that flips through several values (one every `step` seconds)."""
    n = len(texts)
    return "".join(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" opacity="{1 if i == 0 else 0}">'
                   f'{t}{cycle(i, n, n * step, -begin)}</text>' for i, t in enumerate(texts))


SEGS = {  # seven-segment digit, segments a b c d e f g
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def seg_paths(x, y, w=46, h=86, t=9):
    """Polygons for the seven segments of one digit with its top-left at x, y."""
    m = h / 2
    def hz(yy):   # horizontal bar
        return f"{x + t / 2 + 2},{yy} {x + t + 2},{yy - t / 2} {x + w - t - 2},{yy - t / 2} {x + w - t / 2 - 2},{yy} {x + w - t - 2},{yy + t / 2} {x + t + 2},{yy + t / 2}"
    def vt(xx, y1, y2):
        return f"{xx},{y1 + t / 2 + 2} {xx + t / 2},{y1 + t + 2} {xx + t / 2},{y2 - t - 2} {xx},{y2 - t / 2 - 2} {xx - t / 2},{y2 - t - 2} {xx - t / 2},{y1 + t + 2}"
    return {"a": hz(y + t / 2), "g": hz(y + m), "d": hz(y + h - t / 2),
            "f": vt(x + t / 2, y, y + m), "b": vt(x + w - t / 2, y, y + m),
            "e": vt(x + t / 2, y + m, y + h), "c": vt(x + w - t / 2, y + m, y + h)}


def digit_static(x, y, ch, **kw):
    p = seg_paths(x, y, **kw)
    return "".join(f'<polygon points="{p[s]}" fill="{RED}"/>' for s in SEGS[ch])


def digit_running(x, y, n, step, offset, **kw):
    """Digit that counts 0..n-1, one step every `step` seconds, starting `offset` seconds in."""
    p = seg_paths(x, y, **kw)
    out = [f'<g opacity=".07">' + "".join(f'<polygon points="{v}" fill="{RED}"/>' for v in p.values()) + "</g>"]
    now = int(offset // step) % n             # slot shown before the animation starts
    for i in range(n):
        out.append(f'<g opacity="{1 if i == now else 0}">' + "".join(f'<polygon points="{p[s]}" fill="{RED}"/>' for s in SEGS[str(i)])
                   + cycle(i, n, n * step, -offset) + "</g>")
    return "".join(out)


def stripes(x, y, w, h, gap=26):
    cid = f"st{x}{y}"
    lines = "".join(f'<line x1="{x + k}" y1="{y + h}" x2="{x + k + h}" y2="{y}" stroke="{RED}" stroke-width="{gap / 2}"/>'
                    for k in range(-h, w + gap, gap))
    return f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})">{lines}</g>'


def donut(cx, cy, r, frac, label, dur):
    c = 2 * math.pi * r
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-opacity=".18" stroke-width="12"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-width="12" '
            f'stroke-dasharray="{c * frac:.1f} {c:.1f}">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></circle>'
            f'<text x="{cx}" y="{cy + r + 28}" class="tiny" text-anchor="middle">{label}</text>')


def eq_bars(x, y, n, rnd):
    out = []
    for i in range(n):
        hs = [rnd.randint(6, 40) for _ in range(5)]
        vals = ";".join(str(v) for v in hs + hs[:1])
        ys = ";".join(str(y - v) for v in hs + hs[:1])
        out.append(f'<rect x="{x + i * 9}" y="{y - hs[0]}" width="6" height="{hs[0]}" fill="{RED}">'
                   f'<animate attributeName="height" values="{vals}" dur="{rnd.uniform(1.6, 2.6):.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y" values="{ys}" dur="{rnd.uniform(1.6, 2.6):.1f}s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def emergency(cx, cy, r):
    return (f'<polygon points="{hexagon(cx, cy, r)}" fill="{RED}"/>'
            f'<polygon points="{cx - 7},{cy - 16} {cx + 7},{cy - 16} {cx},{cy - 27}" fill="{DARK}"/>'
            f'<text x="{cx}" y="{cy + 5}" class="em" text-anchor="middle">EMERGENCY</text>'
            f'<polygon points="{cx - 7},{cy + 16} {cx + 7},{cy + 16} {cx},{cy + 27}" fill="{DARK}"/>')


# ---------------------------------------------------------------- panels

def honeycomb(W, H, r, keep_out, rule, rnd):
    """Flat-top grid; `rule(cx, cy)` picks 'fill', 'emergency', 'outline' or None for each cell."""
    out, gap = [], 4
    col = 0
    x = -r / 2
    while x < W + r:
        y = (r * math.sqrt(3) / 2) * (1 if col % 2 else 0) - r
        while y < H + r:
            if not any(a - r * .7 < x < b + r * .7 and c - r * .7 < y < d + r * .7 for a, c, b, d in keep_out):
                kind = rule(x, y)
                if kind == "fill":
                    blink = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rnd.uniform(2.5, 6):.1f}s" '
                             f'begin="-{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/>') if rnd.random() < .12 else ""
                    out.append(f'<polygon points="{hexagon(x, y, r - gap)}" fill="{RED}">{blink}</polygon>')
                elif kind == "emergency":
                    out.append(emergency(x, y, r - gap))
                elif kind == "outline":
                    out.append(f'<polygon points="{hexagon(x, y, r - gap)}" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>')
            y += r * math.sqrt(3)
        x += r * 1.5
        col += 1
    return "".join(out)


def svg(W, H, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<!-- Generated by scripts/hud.py -->
<style>
  text {{ font-family: {FONT}; fill: {RED}; }}
  .tiny {{ font-size: 12px; font-weight: 600; letter-spacing: .5px; }}
  .small {{ font-size: 15px; font-weight: 600; }}
  .em {{ font-size: 11px; font-weight: 800; fill: {DARK}; letter-spacing: .3px; }}
  .word {{ font-size: 64px; font-weight: 800; letter-spacing: 4px; }}
  .mid {{ font-size: 22px; font-weight: 700; }}
</style>
<clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="6"/></clipPath>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{BG}"/>
{body}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="none" stroke="{EDGE}"/>
</svg>
'''


def footer(s):
    W, H, r = 1300, 560, 50
    rnd = random.Random(4)
    clock = (520, 180, 960, 330)          # x1, y1, x2, y2 areas kept clear of hexes
    word = (70, 110, 430, 330)
    info = (450, 400, 1010, 520)
    gauge = (1040, 360, 1250, 520)
    def rule(x, y):
        if x < 64:
            return None
        if 430 < x < 1040 and 40 < y < 400:
            return "emergency" if rnd.random() < .78 else "outline"
        return "fill" if rnd.random() < .55 else ("outline" if rnd.random() < .3 else None)
    body = [honeycomb(W, H, r, [clock, word, info, gauge], rule, rnd), stripes(0, 0, 56, H)]
    # clock
    cx0, cy0 = 538, 205
    body.append(f'<rect x="{clock[0]}" y="{clock[1]}" width="{clock[2] - clock[0]}" height="{clock[3] - clock[1]}" fill="{BG}" stroke="{RED}" stroke-width="2"/>')
    body.append(digit_static(cx0, cy0, "1") + digit_static(cx0 + 58, cy0, "0"))
    for k, (n, step, dx) in enumerate([(6, 600, 150), (10, 60, 208), (6, 10, 300), (10, 1, 358)]):
        body.append(digit_running(cx0 + dx, cy0, n, step, T0 % (n * step)))
    for dx in (126, 276):
        body.append(f'<g><rect x="{cx0 + dx}" y="{cy0 + 22}" width="9" height="9" fill="{RED}"/><rect x="{cx0 + dx}" y="{cy0 + 56}" width="9" height="9" fill="{RED}"/>'
                    f'<animate attributeName="opacity" values="1;0;1" keyTimes="0;.5;1" calcMode="discrete" dur="1s" repeatCount="indefinite"/></g>')
    body.append(f'<text x="{cx0}" y="{cy0 + 112}" class="tiny">ACTIVE TIME REMAINING</text>')
    body.append(readout(clock[2] - 16, cy0 + 112, ["SYNC RATIO 77%", "SYNC RATIO 79%", "SYNC RATIO 81%", "SYNC RATIO 78%"], 1.5, "tiny", "end"))
    # wordmark block
    body.append(f'<text x="{word[0] + 10}" y="{word[1] + 90}" class="word">XXBWBBM</text>')
    for i, line in enumerate(["ALWAYS LEARNING SOMETHING NEW", "NO RISK, NO LEGACY", "YOUNG, WILD &amp; FREE"]):
        body.append(f'<text x="{word[0] + 14}" y="{word[1] + 130 + i * 22}" class="small">{line}</text>')
    body.append(eq_bars(word[0] + 14, word[3] - 8, 14, rnd))
    body.append(f'<text x="{word[0] + 150}" y="{word[3] - 10}" class="tiny">PILOT AUDIO</text>')
    # info block with live numbers
    y0 = info[1] + 22
    lines = ["WORKSTATION NAME: xxbwbbm", "PILOT: Anh Khua, Information Systems @ UIT",
             f"COMMITS (12 MONTHS): {s['commits']}    CONTRIBUTIONS: {s['total']}"]
    for i, line in enumerate(lines):
        body.append(f'<text x="{info[0] + 20}" y="{y0 + i * 22}" class="small">{line}</text>')
    body.append(readout(info[0] + 20, y0 + 78,
                        [f"LOAD AVERAGE  ( {a} )" for a in ["0.15 0.40 0.46", "0.22 0.38 0.45", "0.31 0.41 0.45", "0.18 0.36 0.44"]],
                        2, "mid"))
    # gauges
    body.append(donut(gauge[0] + 50, gauge[1] + 60, 34, .62, f"STREAK {s['current']:02d}", 7))
    body.append(donut(gauge[0] + 165, gauge[1] + 60, 34, .38, f"BEST {s['longest']:02d}", 11))
    return svg(W, H, "\n".join(body))


def strip(s):
    W, H, r = 1300, 120, 40
    rnd = random.Random(9)
    text_zone = (560, 20, 900, 100)
    def rule(x, y):
        if x < 64:
            return None
        return "fill" if rnd.random() < .6 else ("outline" if rnd.random() < .35 else None)
    body = [honeycomb(W, H, r, [text_zone], rule, rnd), stripes(0, 0, 56, H)]
    body.append(f'<text x="730" y="44" class="small" text-anchor="middle">ACTIVITY MONITOR</text>')
    body.append(readout(730, 70, [f"{s['total']} CONTRIBUTIONS / {s['prs']} PULL REQUESTS",
                                  f"STREAK {s['current']:02d} / BEST {s['longest']:02d}",
                                  f"{s['commits']} COMMITS IN 12 MONTHS"], 3, "small", "middle"))
    body.append(readout(730, 92, ["SYSTEM NOMINAL", "SYNC 77%", "SYNC 81%", "SYSTEM NOMINAL"], 1.2, "tiny", "middle"))
    return svg(W, H, "\n".join(body))


def main():
    import hashlib, re
    s = load_stats()
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for name, data in (("hud-footer.svg", footer(s)), ("hud-strip.svg", strip(s))):
        (ROOT / "assets" / name).write_text(data, encoding="utf-8")
        ver = hashlib.sha1(data.encode()).hexdigest()[:8]     # new query string so GitHub drops its cached copy
        text = re.sub(rf"{re.escape(name)}\?v=[0-9a-f]+", f"{name}?v={ver}", text)
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
