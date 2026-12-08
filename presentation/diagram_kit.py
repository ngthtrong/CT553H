#!/usr/bin/env python3
"""Drawing kit for the projection-sized training diagrams (skill: diagram-design).

Imported by build_training_visual.py. Nothing here reads the thesis data; it only provides the skin,
a small stroke-icon set, and an SVG canvas with the primitives the diagrams need.

Type ramp: the canvas is 1280 px wide and the deck places it 11.5 in wide, so 1 px is about 0.64 pt.
Nothing smaller than 18 px (about 11.6 pt) is drawn, which is the floor these diagrams are built to.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent / "assets" / "slides"

# ------------------------------------------------------------------------------- skin
# Taken from the web app, so the slides and the tool read as one thing:
# system/app/frontend/src/styles/tokens.css (light theme) and src/lib/colors.ts.
PAPER = "#ffffff"      # --surface
SOFT = "#f0f3f1"       # --soft, the app's quiet panel
INK = "#1f2a24"        # --text,   15.0:1 on white
INK2 = "#44524b"       # --muted,   8.1:1
BORDER = "#7d8b85"     # --border,  3.6:1, every outline that carries meaning
RULE = "#dce3e0"       # --line, hairlines inside a card only
ACCENT, ACCENT_T = "#12634f", "#eaf4ee"   # --accent / --accent-soft (green-600 / green-50)
INFO, INFO_T = "#2f5686", "#edf2fa"       # --info-text / --info-bg (blue-800 / blue-50)
DANGER = "#b42318"     # --danger-border, used only where data is excluded
HELD = "#5a6a62"       # --muted, for the dashed held-out frame
ARROW = "#5a6a62"
# The app's seed-spread ramp (colors.ts SPREAD_LOW -> SPREAD_HIGH): a magnitude that is neither a
# probability nor a signed score, which is what every count and histogram here is. DATA_MID is that
# ramp at t = 0.55, the lightest stop that still clears 3:1 on white.
DATA_HI, DATA_MID, DATA_LO = INFO, "#8097b4", "#eef2f7"
SANS = "'Roboto', system-ui, sans-serif"   # the app's --font-sans
FONT_URL = "https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap"

KIND = {  # fill, stroke, stroke width, dash
    "data": (SOFT, BORDER, 1.5, None),
    "dev": (INFO_T, INFO, 2, None),
    "weights": (PAPER, INK, 2.5, None),
    "focal": (ACCENT_T, ACCENT, 2.5, None),
    "held": (PAPER, HELD, 2, "8,6"),
    "plain": (PAPER, BORDER, 1.5, None),
}
KIND_LABEL = {"data": "data", "dev": "development", "weights": "trained weights",
              "focal": "locked / final", "held": "held-out T", "plain": "step"}

# 24 x 24 stroke icons, in the manner of the skill's Tabler set
ICONS = {
    "flask": "M9 3h6M10 3v6.2L4.8 18a2 2 0 0 0 1.7 3h11a2 2 0 0 0 1.7-3L14 9.2V3M7.6 15h8.8",
    "funnel": "M4 4h16l-6.2 7.4V19l-3.6 2v-9.6z",
    "grid": "M4 4h16v16H4zM4 9.3h16M4 14.7h16M9.3 4v16M14.7 4v16",
    "groups": ("M4 7a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M14 7a3 3 0 1 0 6 0a3 3 0 1 0 -6 0"
               "M9 17a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M10 7h4M8.4 9.6l2.2 4.8M15.6 9.6l-2.2 4.8"),
    "lock": "M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4M12 15v2.5",
    "code": "M8 8l-4 4 4 4M16 8l4 4-4 4M14 4.5l-4 15",
    "layers": "M12 3l9 4.5-9 4.5-9-4.5zM3 12l9 4.5 9-4.5M3 16.5L12 21l9-4.5",
    "snow": "M12 2.5v19M3.8 7.2l16.4 9.6M3.8 16.8l16.4-9.6M9.3 4.2L12 6.6l2.7-2.4M9.3 19.8L12 17.4l2.7 2.4",
    "refresh": "M20 12a8 8 0 1 1-2.3-5.6M20 3.5v5h-5",
    "bars": "M3 20.5h18M6.5 20v-7M12 20V5M17.5 20v-10",
    "curve": "M4 4v16h16M7 15c3 0 3-8 6-8s3 5 6 5",
    "merge": "M4 5c6 0 5 7 11 7M4 12h11M4 19c6 0 5-7 11-7M15.5 8l4 4-4 4",
    "sliders": ("M4 7h8M18 7h2M14 7a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"
                "M4 17h2M10 17h10M6 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"),
    "shield": "M12 3l8 3v6c0 4.8-3.4 7.8-8 9-4.6-1.2-8-4.2-8-9V6zM8.5 12l2.5 2.5 4.5-5",
    "target": ("M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0 -18M12 7.5a4.5 4.5 0 1 0 0 9a4.5 4.5 0 1 0 0 -9"
               "M12 11.2a0.8 0.8 0 1 0 0 1.6a0.8 0.8 0 1 0 0 -1.6"),
    "check": "M5 12.5l4.5 4.5L19 7.5",
}


def shade(v: float, lim: float = 2.0) -> str:
    """Signed delta PSI: the palette blue below zero, a warm brown above, near-white at zero.
    The same ramp as build_training_illustrated.diverge, so all four figures agree."""
    t = max(-1.0, min(1.0, v / lim))
    end = (0xb0, 0x60, 0x1a) if t >= 0 else (0x2f, 0x56, 0x86)
    mid = (0xf4, 0xf4, 0xf3)
    return "#%02x%02x%02x" % tuple(round(mid[i] + (end[i] - mid[i]) * abs(t)) for i in range(3))


def residue_fill(ch: str) -> str:
    """Side-chain class tints, the grouping the app uses in its cell details (src/lib/aminoacids.ts)."""
    for chars, col in [("AVILMC", "#d3dae1"), ("FWY", "#b9c4cf"), ("STNQ", "#e6e9eb"),
                       ("KRH", "#a2b1c0"), ("DE", "#dfd6ca"), ("GP", "#dcdfe0")]:
        if ch in chars:
            return col
    return "#e6e9eb"


class Canvas:
    """One diagram. Arrows are drawn on their own layer, under every box."""

    def __init__(self, slug: str, title: str, desc: str, w: int = 1280, h: int = 640):
        self.slug, self.title, self.desc, self.w, self.h = slug, title, desc, w, h
        self.back: list[str] = []
        self.wires: list[str] = []
        self.front: list[str] = []

    # --------------------------------------------------------------- primitives
    @staticmethod
    def _paint(fill="none", stroke=None, sw=1, dash=None) -> str:
        s = f' fill="{fill}"'
        if stroke:
            s += f' stroke="{stroke}" stroke-width="{sw}"'
        if dash:
            s += f' stroke-dasharray="{dash}"'
        return s

    def rect(self, x, y, w, h, fill="none", stroke=None, sw=1, rx=0, dash=None, back=False):
        el = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"'
              f'{self._paint(fill, stroke, sw, dash)}/>')
        (self.back if back else self.front).append(el)

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.front.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                          f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, fill, stroke=None, sw=1, dash=None):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.front.append(f'<polygon points="{p}" stroke-linejoin="round"{self._paint(fill, stroke, sw, dash)}/>')

    def pline(self, pts, stroke, sw=2):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.front.append(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
                          f'stroke-linejoin="round" stroke-linecap="round"/>')

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=1):
        self.front.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"{self._paint(fill, stroke, sw)}/>')

    def text(self, x, y, s, size=19, weight=500, fill=INK, anchor="start"):
        self.front.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SANS}" font-size="{size}" '
                          f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')

    def icon(self, name, x, y, size=32, color=INK, sw=2.2):
        k = size / 24
        self.front.append(f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.4f})" fill="none" '
                          f'stroke="{color}" stroke-width="{sw / k:.3f}" stroke-linecap="round" '
                          f'stroke-linejoin="round"><path d="{ICONS[name]}"/></g>')

    # --------------------------------------------------------------- composites
    def card(self, x, y, w, h, kind="plain", rx=8):
        fill, stroke, sw, dash = KIND[kind]
        self.rect(x, y, w, h, PAPER, None, 1, rx)
        self.rect(x, y, w, h, fill, stroke, sw, rx, dash)

    def icon_tile(self, x, y, name, color=INK, size=52):
        self.rect(x, y, size, size, PAPER, RULE, 1.5, 8)
        self.icon(name, x + size * 0.19, y + size * 0.19, size * 0.62, color)

    def badge(self, cx, cy, n, fill=INK):
        self.circle(cx, cy, 17, fill)
        self.text(cx, cy + 6.5, str(n), 18, 700, PAPER, "middle")

    def arrow(self, pts, dashed=False, color=ARROW, sw=2.5):
        """Orthogonal connector with rounded elbows; every segment is horizontal or vertical."""
        r = 8
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            a = ((x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0))
            b = ((x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1))
            sweep = 1 if a[0] * b[1] - a[1] * b[0] > 0 else 0
            rr = min(r, abs(x1 - x0) + abs(y1 - y0), abs(x2 - x1) + abs(y2 - y1))
            d += (f" L{x1 - a[0] * rr:.1f},{y1 - a[1] * rr:.1f}"
                  f" A{rr},{rr} 0 0 {sweep} {x1 + b[0] * rr:.1f},{y1 + b[1] * rr:.1f}")
        d += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
        dash = ' stroke-dasharray="7,5"' if dashed else ""
        self.wires.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{dash} '
                          f'marker-end="url(#{self.slug}-arrow)"/>')

    def iso(self, ox, oy, a, b, h, top, left, right, stroke=INK, sw=1, dash=None):
        """Isometric box; (ox, oy) is the front-bottom corner, a runs right-up and b left-up."""
        ca, sa = 0.866, 0.5
        p0, p1, p2 = (ox, oy), (ox + ca * a, oy - sa * a), (ox - ca * b, oy - sa * b)
        p3 = (p1[0] - ca * b, p1[1] - sa * b)
        up = lambda p: (p[0], p[1] - h)
        self.poly([p0, p2, up(p2), up(p0)], left, stroke, sw, dash)
        self.poly([p0, p1, up(p1), up(p0)], right, stroke, sw, dash)
        self.poly([up(p0), up(p1), up(p3), up(p2)], top, stroke, sw, dash)

    def slab_stack(self, ox, oy, n, held=False, a=62, b=38, step=5):
        for i in range(n):
            if held:
                self.iso(ox, oy - i * step, a, b, step - 1, PAPER, "#f1f3f2", "#e3e7e5", HELD, 1, "4,3")
            else:
                self.iso(ox, oy - i * step, a, b, step - 1, INFO_T, "#cbd8e9", "#a9bdd6", INFO, 1)

    def doc(self, x, y, w, h, stroke=INK, lines=4):
        f = w * 0.26
        self.poly([(x, y), (x + w - f, y), (x + w, y + f), (x + w, y + h), (x, y + h)], PAPER, stroke, 2)
        self.poly([(x + w - f, y), (x + w - f, y + f), (x + w, y + f)], "#e4e7ee", stroke, 1.5)
        gap = (h - f - 16) / max(lines, 1)
        for i in range(lines):
            self.line(x + 9, y + f + 10 + i * gap, x + w - 9, y + f + 10 + i * gap, BORDER, 2)

    def legend(self, x, y, kinds):
        for kind in kinds:
            fill, stroke, sw, dash = KIND[kind]
            self.rect(x, y - 12, 26, 15, fill, stroke, min(sw, 2), 3, dash)
            label = KIND_LABEL[kind]
            self.text(x + 34, y, label, 18, 500, INK2)
            x += 34 + len(label) * 9.2 + 30

    # --------------------------------------------------------------- page
    def svg(self, standalone=False) -> str:
        font = f"<style>@import url('{FONT_URL.replace('&', '&amp;')}');</style>\n" if standalone else ""
        return f"""<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{self.slug}-title {self.slug}-desc">
<title id="{self.slug}-title">{escape(self.title)}</title>
<desc id="{self.slug}-desc">{escape(self.desc)}</desc>
<defs>
<marker id="{self.slug}-arrow" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="11" refX="11" refY="5.5" orient="auto"><polygon points="0 0, 11 5.5, 0 11" fill="{ARROW}"/></marker>
</defs>
{font}<rect width="100%" height="100%" fill="{PAPER}"/>
{chr(10).join(self.back)}
{chr(10).join(self.wires)}
{chr(10).join(self.front)}
</svg>"""

    def write(self) -> "Canvas":
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(self.title)}</title>
  <link href="{FONT_URL.replace('&', '&amp;')}" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: {SANS}; background: {PAPER}; color: {INK}; min-height: 100vh;
      display: flex; align-items: center; justify-content: center; padding: 2rem; }}
    .frame {{ max-width: {self.w}px; width: 100%; min-width: 0; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    svg {{ width: 100%; min-width: {self.w}px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <main class="frame">
    <div class="diagram-container">
{self.svg()}
    </div>
  </main>
</body>
</html>
"""
        (OUT / f"{self.slug}.html").write_text(page, encoding="utf-8")
        (OUT / f"{self.slug}.svg").write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + self.svg(True) + "\n",
                                              encoding="utf-8")
        return self
