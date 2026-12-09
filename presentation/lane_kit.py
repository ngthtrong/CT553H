"""Drawing kit for the two-lane (W / T) training figures: neutral line illustrations, few words.

Colour is reserved for emphasis. ACCENT marks what is learned and the example mutation, HELD marks
the held-out source T; everything else is grey. The heat map is the one data-coloured graphic.

Every figure is one SVG on a 2000 x 1000 canvas, set in Inter. Text is always written with a start
anchor computed from the real font metrics, so the same file renders alike in Chromium and in
Figma's SVG import. The canvas is deliberately larger than the slide needs, to give the drawings
room: on the 11.5 in wide slide area one canvas pixel is 0.414 pt, so the 24 px floor is 9.9 pt on
the slide and 8.1 pt on the rotated report page, and the 28 px body text 11.6 pt and 9.4 pt.
"""
from __future__ import annotations

import html
import math
import re
import urllib.request
from contextlib import contextmanager
from pathlib import Path

from PIL import ImageFont

W, H = 2000, 1000
MIN_SIZE = 24
BODY = 28
FONT_DIR = Path.home() / ".cache" / "ct553h-fonts"
FONT_CSS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
WEIGHTS = (400, 500, 600, 700)

WHITE = "#ffffff"
INK, MUTED, GRAY = "#171a1f", "#525963", "#8a919c"
LINE, FILL, FILL2, DARK = "#c6cbd3", "#f3f4f6", "#dfe2e7", "#4a505a"
ARROW = "#8a919c"
ACCENT, ACCENT_FILL = "#1b62c9", "#e6effc"
HELD, HELD_DARK, HELD_FILL = "#c25410", "#8f3d08", "#fdf2ea"

# category: (card fill, edge, edge width)
KIND = {
    "data": (FILL, None, 0),
    "dev": (WHITE, "#9aa1ab", 2),
    "weights": (WHITE, ACCENT, 3.5),
    "final": (WHITE, INK, 3.5),
    "held": (HELD_FILL, HELD, 3),
}


# ------------------------------------------------------------------------------------- fonts

def _ensure_fonts() -> None:
    if all((FONT_DIR / f"inter-{w}.ttf").exists() for w in WEIGHTS):
        return
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    css = urllib.request.urlopen(FONT_CSS, timeout=30).read().decode()
    for block in css.split("@font-face")[1:]:
        weight = int(re.search(r"font-weight:\s*(\d+)", block).group(1))
        url = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.ttf)\)", block).group(1)
        (FONT_DIR / f"inter-{weight}.ttf").write_bytes(urllib.request.urlopen(url, timeout=60).read())


_FONTS: dict = {}


def width(s: str, size: float = BODY, weight: int = 400) -> float:
    key = (size, weight)
    if key not in _FONTS:
        _ensure_fonts()
        _FONTS[key] = ImageFont.truetype(str(FONT_DIR / f"inter-{weight}.ttf"), size=int(size))
    return _FONTS[key].getlength(s)


def _n(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------------------------ canvas

class Fig:
    def __init__(self, name: str, title: str):
        self.name, self.title = name, title
        self.parts: list[str] = []
        self.texts: list[tuple] = []

    @contextmanager
    def group(self, gid: str):
        self.parts.append(f'<g id="{gid}">')
        yield
        self.parts.append("</g>")

    def _style(self, fill, stroke, sw, dash) -> str:
        s = f' fill="{fill or "none"}"'
        if stroke and sw:
            s += f' stroke="{stroke}" stroke-width="{_n(sw)}"'
        if dash:
            s += f' stroke-dasharray="{dash}"'
        return s

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=2, rx=0, dash=None):
        self.parts.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{_n(rx)}"'
                          f'{self._style(fill, stroke, sw, dash)}/>')

    def circle(self, cx, cy, r, fill=None, stroke=None, sw=2, dash=None):
        self.parts.append(f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}"{self._style(fill, stroke, sw, dash)}/>')

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=2, dash=None):
        self.parts.append(f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" stroke="{stroke}"'
                          f' stroke-width="{_n(sw)}" stroke-linecap="round"'
                          + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def path(self, d, fill=None, stroke=None, sw=2, dash=None):
        self.parts.append(f'<path d="{d}"{self._style(fill, stroke, sw, dash)}'
                          ' stroke-linejoin="round" stroke-linecap="round"/>')

    def poly(self, pts, fill=None, stroke=None, sw=2, dash=None, closed=True):
        d = "M" + " L".join(f"{_n(x)} {_n(y)}" for x, y in pts) + (" Z" if closed else "")
        self.path(d, fill, stroke, sw, dash)

    def text(self, x, y, s, size=BODY, bold=False, fill=INK, anchor="start"):
        if size < MIN_SIZE:
            raise ValueError(f"{self.name}: text below {MIN_SIZE}px: {s!r}")
        weight = 700 if bold else 400  # the two weights Figma's SVG import keeps
        w = width(s, size, weight)
        left = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        self.texts.append((left, y, w, size, s))
        self.parts.append(f'<text x="{_n(left)}" y="{_n(y)}" font-family="Inter" font-size="{_n(size)}"'
                          f' font-weight="{weight}" fill="{fill}">{html.escape(s)}</text>')
        return w

    # -------------------------------------------------------------------------------- output
    def problems(self) -> list[str]:
        found = []
        for i, (x, y, w, size, s) in enumerate(self.texts):
            if x < 0 or x + w > W or y - size * 0.76 < 0 or y + size * 0.22 > H:
                found.append(f"off canvas: {s!r} ({x:.0f}..{x + w:.0f}, {y:.0f})")
            for x2, y2, w2, size2, s2 in self.texts[i + 1:]:
                ox = min(x + w, x2 + w2) - max(x, x2)
                oy = min(y + size * 0.22, y2 + size2 * 0.22) - max(y - size * 0.76, y2 - size2 * 0.76)
                if ox > 1 and oy > 1:
                    found.append(f"overlap: {s!r} / {s2!r}")
        return found

    def save(self, out: Path) -> None:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="-8 -4 {W + 16} {H + 8}">\n'
               f'<rect x="-8" y="-4" width="{W + 16}" height="{H + 8}" fill="{WHITE}"/>\n'
               + "\n".join(self.parts) + "\n</svg>\n")
        (out / f"{self.name}.svg").write_text(svg, encoding="utf-8")
        page = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="UTF-8">'
                f"<title>{html.escape(self.title)}</title>"
                f'<link href="{FONT_CSS}&display=swap" rel="stylesheet">'
                "<style>html,body{margin:0;padding:0;background:#fff}svg{display:block;width:100%;height:auto}</style>"
                f"</head><body>\n{svg}</body></html>\n")
        (out / f"{self.name}.html").write_text(page, encoding="utf-8")


# -------------------------------------------------------------------------------- components

def card(f: Fig, x, y, w, h, kind, rx=18):
    fill, edge, sw = KIND[kind]
    f.rect(x, y, w, h, fill, edge, sw, rx, "11 8" if kind == "held" else None)


def badge(f: Fig, cx, cy, label, fill=INK, r=26):
    f.circle(cx, cy, r, fill)
    f.text(cx, cy + r * 0.45, str(label), max(MIN_SIZE, round(r * 1.2)), True, WHITE, "middle")


ART = Path(__file__).resolve().parent / "assets" / "illustrations"


def embed(f: Fig, name, x, y, w):
    """Place one of the generated illustrations with its top left at (x, y) and the given width."""
    svg = (ART / f"{name}.svg").read_text(encoding="utf-8")
    vw, vh = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    inner = re.sub(r' id="[^"]*"', "", svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")])
    f.parts.append(f'<g transform="translate({_n(x)} {_n(y)}) scale({w / vw:.4f})" fill="none">{inner.strip()}</g>')
    return w * vh / vw


def arrow(f: Fig, pts, color=ARROW, sw=4, dash=None, head=14):
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    ca, sa = math.cos(a), math.sin(a)
    end = (x2 - ca * head * 0.8, y2 - sa * head * 0.8)
    f.poly(list(pts[:-1]) + [end], None, color, sw, dash, closed=False)
    bx, by = x2 - ca * head, y2 - sa * head
    f.poly([(x2, y2), (bx - sa * head * 0.65, by + ca * head * 0.65), (bx + sa * head * 0.65, by - ca * head * 0.65)],
           color)


# ----------------------------------------------------------------------------- illustrations

def padlock(f: Fig, x, y, s, color):
    """s is the body width; (x, y) is the top left of the whole icon, 1.26 s tall."""
    top = s * 0.52
    f.path(f"M{_n(x + s * .2)} {_n(y + top)} V{_n(y + s * .32)} C{_n(x + s * .2)} {_n(y - s * .08)} "
           f"{_n(x + s * .8)} {_n(y - s * .08)} {_n(x + s * .8)} {_n(y + s * .32)} V{_n(y + top)}",
           None, color, max(3, s * 0.12))
    f.rect(x, y + top, s, s * 0.74, color, rx=s * 0.14)
    f.circle(x + s / 2, y + top + s * 0.3, s * 0.1, WHITE)
    f.rect(x + s / 2 - s * 0.04, y + top + s * 0.32, s * 0.08, s * 0.22, WHITE)


def tube(f: Fig, x, y, w, h, level, color, edge=DARK):
    r = w / 2
    f.path(f"M{_n(x)} {_n(y)} V{_n(y + h - r)} A{_n(r)} {_n(r)} 0 0 0 {_n(x + w)} {_n(y + h - r)} V{_n(y)}",
           WHITE, edge, 1.8)
    if level > 0:
        top = y + h - max(r + 1, level * h)
        f.path(f"M{_n(x + 2)} {_n(top)} V{_n(y + h - r)} A{_n(r - 2)} {_n(r - 2)} 0 0 0 {_n(x + w - 2)} "
               f"{_n(y + h - r)} V{_n(top)} Z", color)
    f.line(x - 2, y, x + w + 2, y, edge, 2.6)


def doc(f: Fig, x, y, w, h, color=DARK, rows=3, sw=2.4):
    c = w * 0.28
    f.path(f"M{_n(x)} {_n(y)} H{_n(x + w - c)} L{_n(x + w)} {_n(y + c)} V{_n(y + h)} H{_n(x)} Z", WHITE, color, sw)
    f.path(f"M{_n(x + w - c)} {_n(y)} V{_n(y + c)} H{_n(x + w)}", None, color, sw)
    for i in range(rows):
        yy = y + c + 10 + i * (h - c - 20) / max(rows - 1, 1)
        f.line(x + w * 0.18, yy, x + w * 0.82, yy, color, sw)


def slab(f: Fig, x, y, w, d, t, top=WHITE, left=FILL2, right=FILL, edge=DARK, sw=1.4):
    """Isometric plate; (x, y) is the left corner of the top face, w its width, d its half depth."""
    mid = x + w / 2
    f.poly([(x, y), (mid, y - d), (x + w, y), (mid, y + d)], top, edge, sw)
    f.poly([(x, y), (mid, y + d), (mid, y + d + t), (x, y + t)], left, edge, sw)
    f.poly([(mid, y + d), (x + w, y), (x + w, y + t), (mid, y + d + t)], right, edge, sw)


def layers(f: Fig, x, y, w, n, step, dots=False, d=None, t=None, edge=DARK):
    """A stack of encoder layers; accent dots are the adapters."""
    d = d or w * 0.16
    t = t or step * 0.62
    for i in range(n - 1, -1, -1):
        yy = y + i * step
        slab(f, x, yy, w, d, t, edge=edge, sw=1.1)
        if dots:
            for k in (0.66, 0.84):
                f.circle(x + w * k, yy + d * (1 - (k - 0.5) * 2) + t / 2, max(2.6, t * 0.42), ACCENT)


def snowflake(f: Fig, cx, cy, r, color=DARK, sw=3):
    for k in range(3):
        a = math.pi / 2 + k * math.pi / 3
        dx, dy = math.cos(a) * r, math.sin(a) * r
        f.line(cx - dx, cy - dy, cx + dx, cy + dy, color, sw)
        for sign in (1, -1):
            px, py = cx + sign * dx * 0.62, cy + sign * dy * 0.62
            for turn in (0.75, -0.75):
                b = a + turn + (0 if sign > 0 else math.pi)
                f.line(px, py, px + math.cos(b) * r * 0.32, py + math.sin(b) * r * 0.32, color, sw * 0.8)


def loop_icon(f: Fig, cx, cy, r, color=DARK, sw=3.6):
    f.path(f"M{_n(cx + r)} {_n(cy)} A{_n(r)} {_n(r)} 0 1 1 {_n(cx + r * .55)} {_n(cy - r * .83)}", None, color, sw)
    ex, ey = cx + r * .55, cy - r * .83
    f.poly([(ex + 8, ey + 4), (ex - 5, ey - 7), (ex - 3, ey + 8)], color)


def target(f: Fig, cx, cy, r, color):
    f.circle(cx, cy, r, WHITE, color, 3.6)
    f.circle(cx, cy, r * 0.6, None, color, 3.6)
    f.circle(cx, cy, r * 0.2, color)


def shield(f: Fig, cx, cy, s, color=INK):
    f.path(f"M{_n(cx)} {_n(cy - s)} L{_n(cx + s * .85)} {_n(cy - s * .66)} V{_n(cy + s * .05)} "
           f"C{_n(cx + s * .85)} {_n(cy + s * .6)} {_n(cx + s * .4)} {_n(cy + s * .9)} {_n(cx)} {_n(cy + s)} "
           f"C{_n(cx - s * .4)} {_n(cy + s * .9)} {_n(cx - s * .85)} {_n(cy + s * .6)} {_n(cx - s * .85)} "
           f"{_n(cy + s * .05)} V{_n(cy - s * .66)} Z", color)
    f.path(f"M{_n(cx - s * .38)} {_n(cy)} L{_n(cx - s * .08)} {_n(cy + s * .3)} L{_n(cx + s * .42)} "
           f"{_n(cy - s * .28)}", None, WHITE, max(3, s * 0.16))


def peptide(f: Fig, x, y, n, r, gap, hi=None, wave=0.0):
    """A residue chain; the mutated residue is the accent bead."""
    pts = [(x + r + i * (2 * r + gap), y + wave * math.sin(i * 0.9)) for i in range(n)]
    f.poly(pts, None, GRAY, max(2, r * 0.3), closed=False)
    for i, (cx, cy) in enumerate(pts):
        if i == hi:
            f.circle(cx, cy, r * 1.2, ACCENT, WHITE, 2.5)
        else:
            f.circle(cx, cy, r, FILL2, DARK, 1.8)


def cell(f: Fig, cx, cy, r, shade=FILL2):
    """A reporter cell: membrane, nucleus and a few fluorescent granules."""
    f.circle(cx, cy, r, shade, DARK, 2.4)
    f.circle(cx - r * 0.22, cy + r * 0.12, r * 0.38, WHITE, DARK, 1.8)
    for dx, dy in ((0.45, -0.35), (0.35, 0.42), (-0.2, -0.55)):
        f.circle(cx + dx * r, cy + dy * r, r * 0.11, DARK)


def cluster(f: Fig, cx, cy, r, seed, edge=DARK):
    """A protein group: a ring holding a few short folded chains."""
    f.circle(cx, cy, r, WHITE, edge, 2.2)
    for k in range(3):
        a = seed + k * 2.1
        ox, oy = cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42
        s = r * 0.3
        f.path(f"M{_n(ox - s)} {_n(oy)} C{_n(ox - s * .5)} {_n(oy - s)} {_n(ox)} {_n(oy + s)} {_n(ox + s * .4)} {_n(oy)} "
               f"S{_n(ox + s * .9)} {_n(oy - s * .6)} {_n(ox + s)} {_n(oy - s * .2)}", None, edge, max(2, r * 0.09))


def mlp(f: Fig, xs, cy, counts, gap, r=9):
    cols = [[(x, cy + (i - (n - 1) / 2) * gap) for i in range(n)] for x, n in zip(xs, counts)]
    for a, b in zip(cols, cols[1:]):
        for p in a:
            for q in b:
                f.line(*p, *q, ACCENT, 1.1)
    for col in cols:
        for p in col:
            f.circle(*p, r, WHITE, ACCENT, 2.6)


def diverge(v: float, lim: float = 2.0) -> str:
    """Muted blue - white - red, symmetric around zero: the heat map only."""
    t = max(-1.0, min(1.0, v / lim))
    a, b = (247, 247, 247), (172, 52, 44) if t > 0 else (44, 94, 156)
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * abs(t)):02x}" for i in range(3))
