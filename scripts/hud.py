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
import sys as _sys; _sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from theme import paint

ROOT = pathlib.Path(__file__).resolve().parent.parent
RED, BG, EDGE, DARK = "#e0262e", "#0d1117", "#3f050a", "#0d1117"   # BG = GitHub dark page colour
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
T0 = 10 * 3600 + 31 * 60 + 18          # the clock starts at 10:31:18 and runs from there


def load_stats():
    """Numbers shown in the readouts; the stats script leaves them in assets/stats.json."""
    base = {"commits": 0, "total": 0, "current": 0, "longest": 0, "prs": 0, "stars": 0,
            "updated": "", "top_lang": "", "top_pct": 0}
    try:
        base.update(json.loads((ROOT / "assets" / "stats.json").read_text()))
    except Exception:
        pass
    return base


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


def donut(cx, cy, r, frac, value, label, dur):
    """Spinning ring gauge with its reading inside, so the honeycomb can pack all around it."""
    c = 2 * math.pi * r
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-opacity=".18" stroke-width="8"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-width="8" '
            f'stroke-dasharray="{c * frac:.1f} {c:.1f}">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></circle>'
            f'<text x="{cx}" y="{cy + 3}" class="mid" style="font-size:18px" text-anchor="middle">{value}</text>'
            f'<text x="{cx}" y="{cy + 13}" class="tiny" style="font-size:6.5px;letter-spacing:.3px" text-anchor="middle">{label}</text>')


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
    k = r / 42                       # artwork was drawn for r = 42; scale with the cell
    return (f'<polygon points="{hexagon(cx, cy, r)}" fill="{RED}"/>'
            f'<polygon points="{cx - 7 * k:.1f},{cy - 16 * k:.1f} {cx + 7 * k:.1f},{cy - 16 * k:.1f} {cx:.1f},{cy - 27 * k:.1f}" fill="{DARK}"/>'
            f'<text x="{cx:.1f}" y="{cy + 4 * k:.1f}" class="em" text-anchor="middle" style="font-size:{10.5 * k:.1f}px">EMERGENCY</text>'
            f'<polygon points="{cx - 7 * k:.1f},{cy + 16 * k:.1f} {cx + 7 * k:.1f},{cy + 16 * k:.1f} {cx:.1f},{cy + 27 * k:.1f}" fill="{DARK}"/>')


# ---------------------------------------------------------------- panels

def honeycomb(W, H, r, keep_out, rule, rnd, x_lo=8, m=6, trim_odd=False):
    """Flat-top grid of whole hexagons only (nothing is cut by the frame).
    r is adjusted so a whole number of staggered rows fills the height exactly, and the columns are
    centred in [x_lo, W - m]. `rule(cx, cy)` picks 'fill', 'emergency', 'outline' or None per cell."""
    out, gap, s3 = [], 4, math.sqrt(3)
    avail = H - 2 * m
    span = (lambda k: k * s3) if trim_odd else (lambda k: (k + .5) * s3)    # trim_odd: odd columns one cell shorter
    n = min(range(1, 12), key=lambda k: abs(avail / span(k) - r))          # rows closest to the wanted size
    r = avail / span(n)
    hh = s3 / 2 * r
    k = int((W - m - x_lo - 2 * r) // (1.5 * r)) + 1
    x = x_lo + (W - m - x_lo - (2 * r + 1.5 * r * (k - 1))) / 2 + r
    for col in range(k):
        for j in range(n - (1 if trim_odd and col % 2 else 0)):
            y = m + hh + (hh if col % 2 else 0) + 2 * hh * j
            if any(k(x, y, r) if callable(k) else
                   (k[0] - r * .8 < x < k[2] + r * .8 and k[1] - r * .8 < y < k[3] + r * .8) for k in keep_out):
                continue
            kind = rule(x, y)
            if kind == "fill":
                blink = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rnd.uniform(2.5, 6):.1f}s" '
                         f'begin="-{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/>') if rnd.random() < .12 else ""
                out.append(f'<polygon points="{hexagon(x, y, r - gap)}" fill="{RED}">{blink}</polygon>')
            elif kind == "emergency":
                out.append(emergency(x, y, r - gap))
            elif kind == "outline":
                out.append(f'<polygon points="{hexagon(x, y, r - gap)}" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>')
        x += 1.5 * r
    return "".join(out)


def pointy(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * k - 30)):.1f},{cy + r * math.sin(math.radians(60 * k - 30)):.1f}"
                    for k in range(6))


def hexband(W, H, rows_at, rule, rnd, x_lo=8, x_hi=None, m=6, gap=4):
    """Three rows of pointy-top hexagons, whole cells only.
    rows_at(t) gets the cell's horizontal position t in [0, 1] and returns which rows (0 top .. 2 bottom)
    may hold a cell there, which is how the band tapers."""
    x_hi = W - m if x_hi is None else x_hi
    R = (H - 2 * m) / 5                     # 3 rows of pointy-top cells: 2R + 2 * 1.5R
    w = math.sqrt(3) * R
    k = int((x_hi - x_lo - w / 2) // w)     # cells per row (the offset row needs half a cell more)
    x0 = x_lo + (x_hi - x_lo - (k + .5) * w) / 2 + w / 2
    out = []
    for row in range(3):
        for c in range(k):
            x = x0 + c * w + (w / 2 if row == 1 else 0)
            y = m + R + row * 1.5 * R
            t = (x - x0) / ((k - .5) * w)
            if row not in rows_at(t):
                continue
            kind = rule(x, y)
            if kind == "fill":
                blink = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rnd.uniform(2.5, 6):.1f}s" '
                         f'begin="-{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/>') if rnd.random() < .12 else ""
                out.append(f'<polygon points="{pointy(x, y, R - gap)}" fill="{RED}">{blink}</polygon>')
            elif kind == "outline":
                out.append(f'<polygon points="{pointy(x, y, R - gap)}" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>')
    return "".join(out)


def taper(t, keep_bottom):
    """3 rows at the ends, down to 1 in the middle, in even steps."""
    d = abs(t - .5) * 2                      # 0 in the middle, 1 at the ends
    n = 1 + min(2, int(d * 3))
    if keep_bottom:
        return {2, 1, 0}.difference(range(0, 3 - n))      # bottom row always, rows added upward
    return {1} | ({0, 2} if n == 3 else set()) | ({2} if n == 2 else set())


def svg(W, H, body, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<!-- Generated by scripts/hud.py -->
<style>
  text {{ font-family: {FONT}; fill: {RED}; }}
  .tiny {{ font-size: 12px; font-weight: 600; letter-spacing: .5px; }}
  .small {{ font-size: 15px; font-weight: 600; }}
  .em {{ font-size: 11px; font-weight: 800; fill: {DARK}; letter-spacing: .3px; }}
  .word {{ font-size: 64px; font-weight: 800; letter-spacing: 4px; }}
  .mid {{ font-size: 22px; font-weight: 700; }}
  {extra_css}
</style>
<clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="6"/></clipPath>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{BG}"/>
{body}
</g>
</svg>
'''


def footer(s):
    W, H, r = 1300, 250, 46
    rnd = random.Random(12)
    clock = (480, 50, 880, 200)            # x1, y1, x2, y2 area kept clear of hexes
    # gauges take the place of two honeycomb cells, so the cells pack right around them
    cells = []
    honeycomb(W, H, r, [clock], lambda x, y: cells.append((x, y)), random.Random(0), x_lo=62)
    pick = lambda tx, ty: min(cells, key=lambda c: math.hypot(c[0] - tx, c[1] - ty))
    g1, g2 = pick(1100, 90), pick(1215, 160)
    def rule(x, y):
        if (x, y) in (g1, g2):
            return None
        if x < 64:
            return None
        if 380 < x < 1000 and y < 230:
            return "emergency" if rnd.random() < .78 else "outline"
        if x > 980:
            return "fill" if rnd.random() < .72 else "outline"
        return "fill" if rnd.random() < .7 else ("outline" if rnd.random() < .3 else None)
    body = [honeycomb(W, H, r, [clock], rule, rnd, x_lo=62), stripes(0, 0, 56, H)]
    # clock
    cx0, cy0 = clock[0] + 14, clock[1] + 22
    body.append(f'<rect x="{clock[0]}" y="{clock[1]}" width="{clock[2] - clock[0]}" height="{clock[3] - clock[1]}" fill="{BG}" stroke="{RED}" stroke-width="2"/>')
    # The clock idles at 10:31: seconds count 18 -> 27, then the display glitches for a moment
    # (seconds and the rest of the clock flicker) and it starts again from 18.
    COUNT = list(range(18, 28))
    # flicker speeds up: each flash is shorter than the last (0.24 s down to 0.03 s)
    GLITCH = ["27", None, "27", None, "88", None, "27", None, "21", None, "27", None, "84", None,
              "27", None, "27", None, "88", None, "27", None, "27", None]
    STEP = 1.0
    FLASH = [0.24 * (0.03 / 0.24) ** (i / (len(GLITCH) - 1)) for i in range(len(GLITCH))]
    frames, t = [], 0.0
    for n in COUNT:
        frames.append((t, STEP, f"{n:02d}")); t += STEP
    for g, d in zip(GLITCH, FLASH):
        frames.append((t, d, g)); t += d
    total = t

    def window(start, dur):
        """Discrete opacity animation: visible from start to start + dur in every loop of `total` seconds."""
        a, b = start / total, (start + dur) / total
        if a == 0:
            vals, keys = "1;0", f"0;{b:.4f}"
        elif b >= 1 - 1e-6:
            vals, keys = "0;1", f"0;{a:.4f}"
        else:
            vals, keys = "0;1;0", f"0;{a:.4f};{b:.4f}"
        return (f'<animate attributeName="opacity" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
                f'dur="{total:.1f}s" repeatCount="indefinite"/>')

    ghost = "".join(f'<polygon points="{v}" fill="{RED}"/>' for dx in (0, 54, 138, 192, 276, 330)
                    for v in seg_paths(cx0 + dx, cy0, w=42).values())
    body.append(f'<g opacity=".07">{ghost}</g>')
    # hours, minutes and colons: steady while counting, flicker during the glitch
    flick = [1] * len(COUNT) + [1 if g else 0.15 for g in GLITCH]
    keys = ";".join(f"{fs / total:.4f}" for fs, _, _ in frames)
    steady = (digit_static(cx0, cy0, "1", w=42) + digit_static(cx0 + 54, cy0, "0", w=42)
              + digit_static(cx0 + 138, cy0, "3", w=42) + digit_static(cx0 + 192, cy0, "1", w=42)
              + "".join(f'<rect x="{cx0 + dx}" y="{cy0 + yy}" width="9" height="9" fill="{RED}"/>' for dx in (113, 251) for yy in (22, 56)))
    body.append(f'<g>{steady}<animate attributeName="opacity" values="{";".join(str(f) for f in flick)}" keyTimes="{keys}" '
                f'calcMode="discrete" dur="{total:.1f}s" repeatCount="indefinite"/></g>')
    # seconds: one group per frame
    for i, (start, dur, txt) in enumerate(frames):
        if not txt:
            continue
        digits = digit_static(cx0 + 276, cy0, txt[0], w=42) + digit_static(cx0 + 330, cy0, txt[1], w=42)
        body.append(f'<g opacity="{1 if i == 0 else 0}">{digits}{window(start, dur)}</g>')
    body.append(f'<text x="{cx0}" y="{clock[3] - 14}" class="tiny">STATS UPDATED {s['updated']}</text>')
    body.append(readout(clock[2] - 16, clock[3] - 14, [f"COMMITS (12 MO) {s['commits']}", f"PULL REQUESTS {s['prs']}",
                                                       f"TOP LANGUAGE {s['top_lang'].upper()} {s['top_pct']}%"], 2.5, "tiny", "end"))
    # gauges
    body.append(donut(round(g1[0], 1), round(g1[1], 1), 26, .62, f"{s['current']:02d}", "STREAK", 7))
    body.append(donut(round(g2[0], 1), round(g2[1], 1), 26, .38, f"{s['longest']:02d}", "BEST", 11))
    return svg(W, H, "\n".join(body))


def strip(s):
    W, H = 1300, 200                     # same cell size as the About me band
    rnd = random.Random(9)
    def rule(x, y):
        return "fill" if rnd.random() < .7 else "outline"
    # lower two rows run full length; only the top row stops short of the text
    left = hexband(W, H, lambda t: {1, 2} | ({0} if t < .5 else set()), rule, rnd, x_lo=62, x_hi=560)
    right = hexband(W, H, lambda t: {1, 2} | ({0} if t > .5 else set()), rule, rnd, x_lo=900)
    body = [left, right, stripes(0, 0, 56, H)]
    body.append(f'<text x="730" y="{H / 2 - 22}" class="small" text-anchor="middle">ACTIVITY MONITOR</text>')
    body.append(readout(730, H / 2 + 6, [f"{s['total']} CONTRIBUTIONS / {s['prs']} PULL REQUESTS",
                                         f"STREAK {s['current']:02d} / BEST {s['longest']:02d}",
                                         f"{s['commits']} COMMITS IN 12 MONTHS"], 3, "small", "middle"))
    body.append(readout(730, H / 2 + 30, [f"TOP LANGUAGE {s['top_lang'].upper()} {s['top_pct']}%", f"{s['stars']} STARS EARNED",
                                          f"UPDATED {s['updated']}"], 3, "tiny", "middle"))
    return svg(W, H, "\n".join(body))


def tile(s):
    """Band under About me: 3 rows at both ends tapering to 1 in the middle, bottom row kept whole
    so the band's lower edge reads as one line level with the bottom of the EVA artwork."""
    W, H = 650, 200                      # shown at 50% of the 1300 grid, so cells match the full-width bands
    rnd = random.Random(21)
    def rule(x, y):
        return "fill" if rnd.random() < .7 else "outline"
    # a staircase: 3 rows on the left third, 2 in the middle, 1 on the right; bottom row runs the full width
    steps = lambda t: {2} | ({1} if t < 2 / 3 else set()) | ({0} if t < 1 / 3 else set())
    return svg(W, H, hexband(W, H, steps, rule, rnd))


def main():
    import hashlib, re
    s = load_stats()
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for name, data in (("hud-footer.svg", footer(s)), ("hud-strip.svg", strip(s)), ("hud-tile.svg", tile(s))):
        data = paint(data)
        (ROOT / "assets" / name).write_text(data, encoding="utf-8")
        ver = hashlib.sha1(data.encode()).hexdigest()[:8]     # new query string so GitHub drops its cached copy
        text = re.sub(rf"{re.escape(name)}\?v=[0-9a-f]+", f"{name}?v={ver}", text)
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
