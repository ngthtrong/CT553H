"""Bốn hình sơ đồ pipeline huấn luyện cho slide/luận văn: overview, panel a (dữ liệu), b (nested), c (huấn luyện cuối).

Chạy từ gốc repo:  .venv/bin/python report/assets/figures/ml-pipeline/draw_ml_pipeline_figures.py [thư-mục-ra]
Mặc định ghi PDF vector + PNG (3200x1800) cạnh script. Không đụng .tex, không build luận văn.

Nguồn số liệu (không gõ số mới):
  - số đếm W và T: report/assets/ch4/numbers.tex (nVthreeN*) và transfer-numbers.tex (nT*), đọc bằng regex;
  - nhãn khái niệm (không phải kết quả): 540 / 30 / 15 fit, seed 17-29-43, 2 epoch LoRA, QC reads>=10, cov80
    -> xem README.md cùng thư mục để biết từng nhãn lấy từ tệp nào.
Hoạ tiết giả lập: bản đồ nhiệt ΔPSI ở overview và các cột/histogram minh hoạ KHÔNG phải dữ liệu.
Font K2D (OFL) đọc từ presentation/templateCTU/ctu-slides/assets/fonts/k2d (chỉ đọc); thiếu thì dùng DejaVu Sans.
"""
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "CLAUDE.md").exists())

# ----------------------------------------------------------------------------- font
FONT_DIR = REPO / "presentation/templateCTU/ctu-slides/assets/fonts/k2d"
families = ["DejaVu Sans"]
if (FONT_DIR / "K2D-Regular.ttf").exists():
    for f in ("K2D-Regular.ttf", "K2D-Bold.ttf"):
        fm.fontManager.addfont(str(FONT_DIR / f))
    families = ["K2D", "DejaVu Sans"]
matplotlib.rcParams["font.family"] = families
matplotlib.rcParams["pdf.fonttype"] = 42

# ----------------------------------------------------------------------------- số liệu từ macro
_MACRO = re.compile(r"\\(?:providecommand|newcommand)\{\\(\w+)\}\{([^}]*)\}")


def load_macros():
    out = {}
    for name in ("numbers.tex", "transfer-numbers.tex"):
        txt = (REPO / "report/assets/ch4" / name).read_text(encoding="utf-8")
        for k, v in _MACRO.findall(txt):
            out[k] = v.replace("\\,", " ").strip()
    return out


M = load_macros()
W_PEP, W_CELLS, W_GROUPS = M["nVthreeNPeptides"], M["nVthreeNCells"], M["nVthreeNGroups"]
T_PEP, T_CELLS, T_GROUPS = M["nTPeptides"], M["nTCells"], M["nTGroups"]

INK, GREY, ST = "#1F2933", "#6B7280", "#374151"
OI = dict(grey="#B8BDC6", sky="#56B4E9", orange="#E69F00", yellow="#F0E442",
          green="#009E73", blue="#0072B2", verm="#D55E00")
PX = 0.72  # một pixel canvas = 0,72 pt ở 100 dpi


def mix(a, b, t):
    A, B = np.array(to_rgb(a)), np.array(to_rgb(b))
    return tuple(A * (1 - t) + B * t)


class Canvas:
    """Canvas 1600x900 px, trục y hướng xuống (đồng bộ với bản Figma đã chốt)."""

    def __init__(self):
        self.fig = plt.figure(figsize=(16, 9), dpi=100, facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, 1600)
        self.ax.set_ylim(900, 0)
        self.ax.axis("off")
        self.z = 1

    def _z(self):
        self.z += 1
        return self.z

    @staticmethod
    def _dash(d):
        return (0, tuple(v * PX for v in d)) if d else "solid"

    def poly(self, pts, fc, ec=ST, lw=2, dash=None):
        self.ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw * PX, joinstyle="round",
                                  ls=self._dash(dash), zorder=self._z()))

    def rrect(self, x, y, w, h, r, fc, ec=ST, lw=2, dash=None):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc,
                                         ec=ec if lw else "none", lw=lw * PX, ls=self._dash(dash), zorder=self._z()))

    def circ(self, cx, cy, r, fc, ec=ST, lw=2):
        self.ax.add_patch(Circle((cx, cy), r, fc=fc, ec=ec, lw=lw * PX, zorder=self._z()))

    def line(self, pts, color=ST, lw=4, dash=None, cap="butt"):
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=color, lw=lw * PX, ls=self._dash(dash), solid_capstyle=cap,
                     solid_joinstyle="round", zorder=self._z())

    def arrow(self, pts, color=ST, lw=4, hl=18, hw=8, dash=None):
        q = [list(p) for p in pts]
        (ax_, ay_), (bx, by) = q[-2], q[-1]
        L = math.hypot(bx - ax_, by - ay_)
        ux, uy = (bx - ax_) / L, (by - ay_) / L
        ex, ey = bx - ux * hl, by - uy * hl
        q[-1] = [ex + ux * 2, ey + uy * 2]
        self.line(q, color, lw, dash)
        self.poly([(bx, by), (ex - uy * hw, ey + ux * hw), (ex + uy * hw, ey - ux * hw)], color, color, 0.1)

    def text(self, s, x, y, size=28, bold=False, color=INK, ha="center"):
        """y là đỉnh dòng chữ (quy ước Figma); đường cơ sở = y + 0,92 * size."""
        self.ax.text(x, y + 0.92 * size, s, fontsize=size * PX, fontweight="bold" if bold else "normal",
                     color=color, ha=ha, va="baseline", zorder=self._z() + 1000)

    def cube(self, ox, oy, x, y, z, w, d, h, base, ec=None, lw=2):
        top, right = mix(base, "#FFFFFF", 0.4), mix(base, "#000000", 0.18)
        ec = ec or mix(base, "#000000", 0.5)

        def P(a, b, c):
            X, Y, Z = x + a, y + b, z + c
            return (ox + (X - Y) * 0.866, oy + (X + Y) * 0.5 - Z)
        self.poly([P(0, 0, h), P(w, 0, h), P(w, d, h), P(0, d, h)], top, ec, lw)
        self.poly([P(0, d, 0), P(w, d, 0), P(w, d, h), P(0, d, h)], base, ec, lw)
        self.poly([P(w, 0, 0), P(w, d, 0), P(w, d, h), P(w, 0, h)], right, ec, lw)

    def lock(self, cx, top, stroke=7, r=18):
        t = np.linspace(0, math.pi, 24)
        arc = [(cx - r * math.cos(a), top - 18 - r * math.sin(a)) for a in t]
        self.line([(cx - r, top), (cx - r, top - 18)] + arc[1:-1] + [(cx + r, top - 18), (cx + r, top)],
                  INK, stroke, cap="round")
        self.rrect(cx - 34, top - 2, 68, 52, 8, OI["yellow"], INK, 3)
        self.circ(cx, top + 20, 6, INK, INK, 1)

    def save(self, outdir, name):
        self.fig.savefig(outdir / f"{name}.png", dpi=200, facecolor="white")
        self.fig.savefig(outdir / f"{name}.pdf", facecolor="white")
        plt.close(self.fig)


def hashf(i, j):
    v = math.sin(i * 12.9898 + j * 78.233) * 43758.5453
    return v - math.floor(v)


def heat(c, x0, y0):
    """Bản đồ nhiệt GIẢ LẬP (công thức sin/cos + nhiễu xác định), không phải dữ liệu ΔPSI."""
    img = np.zeros((19, 28, 3))
    for j in range(19):
        for i in range(28):
            v = math.sin(i * 0.45 + 1) * 0.45 + math.cos(j * 0.8) * 0.35 + (hashf(i, j) - 0.5) * 0.7
            v = max(-1, min(1, v))
            img[j, i] = mix("#FFFFFF", OI["blue"], -v) if v < 0 else mix("#FFFFFF", OI["orange"], v)
    c.ax.imshow(img, extent=(x0, x0 + 224, y0 + 152, y0), interpolation="nearest", aspect="auto", zorder=c._z())
    c.ax.set_xlim(0, 1600)
    c.ax.set_ylim(900, 0)
    c.poly([(x0, y0), (x0 + 224, y0), (x0 + 224, y0 + 152), (x0, y0 + 152)], "none", GREY, 2)


# ----------------------------------------------------------------------------- overview
def overview(out):
    c = Canvas()
    c.text("1  Data", 270, 50, 42, True)
    c.text("2  Nested development", 800, 50, 42, True)
    c.text("3  Final training", 1330, 50, 42, True)
    # vùng 1: GFP + tile -> tế bào -> bin -> bản đồ nhiệt (minh hoạ)
    for r, hi in enumerate([3, 8, 11]):
        y = 232 + r * 34
        c.rrect(60, y - 1, 22, 26, 6, "#C8EBDD", OI["green"], 2)
        for i in range(14):
            c.rrect(88 + i * 8.6, y, 7.8, 24, 2, OI["verm"] if i == hi else "#D5D9E0", "#8A93A1", 1.2)
    c.arrow([(214, 275), (240, 275)], lw=3, hl=12, hw=6)
    for x, y in [(268, 255), (302, 270), (274, 302)]:
        c.circ(x, y, 22, "#C8EBDD", OI["green"], 3)
        c.circ(x, y, 7, OI["green"], OI["green"], 1)
    c.arrow([(330, 275), (362, 275)], lw=3, hl=12, hw=6)
    for i, h in enumerate([22, 46, 72, 58, 36, 18]):
        c.rrect(372 + i * 20, 322 - h, 15, h, 2, OI["blue"] if i == 2 else "#9DB7CC", "#5B7186", 1.5)
    c.line([(368, 323), (496, 323)], "#5B7186", 2)
    c.arrow([(270, 342), (270, 378)], lw=3, hl=12, hw=6)
    heat(c, 158, 384)
    c.text("illustrative pattern, not data", 270, 546, 24, False, GREY)
    # vùng 2: lưới 3 seed x 5 fold
    o2 = (748, 282)
    cells = sorted([(i, j) for j in range(3) for i in range(5)], key=lambda t: t[0] + t[1])
    for i, j in cells:
        hi = (i == 4 and j == 2)
        c.cube(*o2, i * 60, j * 60, 0, 46, 46, 40 if hi else 24, OI["orange"] if hi else OI["sky"])
    # vùng 3: chồng model + khoá
    for k, (z, col) in enumerate([(0, OI["grey"]), (34, OI["grey"]), (68, OI["grey"]), (102, OI["orange"]), (138, OI["blue"])]):
        c.cube(1330, 450, 0, 0, z, 150, 150, 16 if k == 4 else 26, col)
    c.lock(1330, 202)
    c.text("locked first", 1384, 208, 26, False, GREY, "left")
    c.arrow([(520, 400), (592, 400)], lw=5, hl=20, hw=10)
    c.arrow([(1010, 400), (1150, 400)], lw=5, hl=20, hw=10)
    c.rrect(60, 778, 440, 70, 14, "#F6F7F9", "#6B7280", 3, (10, 8))
    c.rrect(1100, 778, 440, 70, 14, "#F6F7F9", "#6B7280", 3, (10, 8))
    c.arrow([(500, 813), (1100, 813)], "#6B7280", 4, 18, 8, (12, 9))
    c.text("GPS assay → ΔPSI map", 270, 618, 32)
    c.text(f"W: {W_PEP} peptides · {W_CELLS} cells", 270, 664, 26, False, GREY)
    c.text("3 seeds × 5 outer folds", 800, 618, 32)
    c.text("frozen ridge vs LoRA → out-of-fold", 800, 664, 26, False, GREY)
    c.text("Refit once, then calibrate", 1330, 618, 32)
    c.text("ΔPSI + class probabilities", 1330, 664, 26, False, GREY)
    c.text(f"T: {T_PEP} peptides, kept apart", 280, 796, 28)
    c.text("Scored once, after the lock", 1320, 796, 28)
    c.text("never used to fit or select", 800, 760, 26, False, GREY)
    c.save(out, "slide-0-overview")


# ----------------------------------------------------------------------------- panel a
def panel_a(out):
    c = Canvas()
    cxs = [200, 600, 1000, 1400]
    # GPS: peptide 28-mer nằm ở đầu C của GFP -> GFP (trái), tile 28 aa (phải)
    for r, hi in enumerate([4, 9, 13]):
        y = 180 + r * 42
        c.rrect(100, y - 1, 44, 30, 8, "#C8EBDD", OI["green"], 2.5)
        for i in range(18):
            c.rrect(152 + i * 10.5, y, 9.5, 28, 2, OI["verm"] if i == hi else "#D5D9E0", "#8A93A1", 1.2)
    for x, y in [(572, 176), (614, 168), (594, 212)]:
        c.circ(x, y, 24, "#C8EBDD", OI["green"], 3)
        c.circ(x, y, 8, OI["green"], OI["green"], 1)
    c.arrow([(600, 244), (600, 280)], lw=3, hl=12, hw=6)
    for i, lv in enumerate([22, 52, 92, 72, 42, 22]):  # mức tô minh hoạ, không phải số đo
        x = 467 + i * 46
        c.rrect(x, 290, 36, 110, 8, "#FFFFFF", "#6B7280", 2.5)
        c.rrect(x + 2.5, 400 - 2.5 - lv, 31, lv, 5, OI["sky"], None, 0)
    for i, h in enumerate([30, 62, 112, 90, 50, 24]):  # histogram minh hoạ
        c.rrect(878 + i * 42, 392 - h, 34, h, 3, "#9DB7CC", "#5B7186", 1.5)
    c.line([(870, 393), (1130, 393)], "#5B7186", 2.5)
    c.line([(1004, 262), (1004, 393)], OI["verm"], 4, (8, 6))
    c.poly([(1004, 244), (1020, 262), (1004, 280), (988, 262)], OI["verm"], "#8A3B00", 2)
    c.rrect(1310, 270, 56, 123, 4, "#D5D9E0", "#8A93A1", 2)
    c.rrect(1410, 320, 56, 73, 4, OI["orange"], "#9A6A00", 2)
    c.line([(1366, 270), (1500, 270)], "#8A93A1", 2.5, (6, 5))
    c.arrow([(1494, 272), (1494, 316)], OI["verm"], 4, 14, 7)
    c.line([(1290, 394), (1520, 394)], "#5B7186", 2.5)
    for i in range(3):
        c.arrow([(cxs[i] + 160, 290), (cxs[i + 1] - 160, 290)], lw=5, hl=20, hw=10)
    c.line([(1400, 540), (1400, 562), (260, 562)], ST, 4)
    c.arrow([(260, 562), (260, 598)], lw=4, hl=18, hw=8)
    c.rrect(60, 600, 400, 210, 16, "#F3F4F6", "#6B7280", 3)
    c.rrect(520, 600, 400, 210, 16, "#F3F4F6", "#6B7280", 3)
    c.arrow([(460, 705), (520, 705)], lw=5, hl=20, hw=10)
    c.rrect(1000, 580, 540, 128, 16, "#DCEFFB", OI["blue"], 3)
    c.rrect(1000, 722, 540, 128, 16, "#F6F7F9", "#6B7280", 3, (10, 8))
    c.arrow([(920, 644), (1000, 644)], lw=5, hl=20, hw=10)
    c.arrow([(920, 786), (1000, 786)], lw=5, hl=20, hw=10)
    for cx, title, sub in [(200, "GFP + 28-aa tile", ["every position ×", "every substitution"]),
                           (600, "6 sorting bins", ["by GFP/DsRed ratio"]),
                           (1000, "PSI per variant", ["from the bin read counts"]),
                           (1400, "ΔPSI per cell", ["PSI(mut) − PSI(WT)"])]:
        c.text(title, cx, 420, 32, True)
        for k, s in enumerate(sub):
            c.text(s, cx, 466 + 34 * k, 26, False, GREY)
    c.text("PSI", 1034, 224, 26, True, OI["verm"], "left")
    c.text("Δ", 1512, 276, 32, True, OI["verm"], "left")
    c.text("QC filters", 260, 616, 32, True)
    for k, s in enumerate(["reads ≥ 10 per cell", "≥ 10 synonymous cells per half", "WT = median of synonymous"]):
        c.text(s, 260, 672 + 38 * k, 26, False, GREY)
    c.text("Protein groups", 720, 616, 32, True)
    c.text("MMseqs2 clusters (cov80)", 720, 672, 26, False, GREY)
    c.text("no group shared by W and T", 720, 710, 26, False, GREY)
    c.text("W · development", 1030, 590, 30, True, INK, "left")
    c.text(f"{W_PEP} peptides · {W_CELLS} cells", 1030, 632, 26, False, GREY, "left")
    c.text(f"{W_GROUPS} groups", 1030, 666, 26, False, GREY, "left")
    c.text("T · held-out", 1030, 732, 30, True, INK, "left")
    c.text(f"{T_PEP} peptides · {T_CELLS} cells", 1030, 774, 26, False, GREY, "left")
    c.text(f"{T_GROUPS} groups", 1030, 808, 26, False, GREY, "left")
    c.save(out, "slide-a-data")


# ----------------------------------------------------------------------------- panel b
def panel_b(out):
    c = Canvas()
    o1, pitch, cs = (360, 242), 84, 64
    cells = sorted([(i, j) for j in range(3) for i in range(5)], key=lambda t: t[0] + t[1])
    for i, j in cells:
        hi = (i == 4 and j == 0)
        c.cube(*o1, i * pitch, j * pitch, 0, cs, cs, 64 if hi else 34, OI["orange"] if hi else OI["sky"])
    c.text("outer folds 1 → 5", 520, 150, 28)
    c.arrow([(480, 190), (640, 282)], "#6B7280", 3, 14, 7)
    c.arrow([(748, 468), (624, 542)], "#6B7280", 3, 14, 7)
    c.text("seeds 17 · 29 · 43", 600, 560, 28)
    c.text("3 seeds × 5 folds = 15 fits per setting", 400, 612, 30)
    c.arrow([(712, 436), (768, 436)], OI["orange"], 5, 20, 10)
    o2 = (900, 470)
    c.cube(*o2, 0, 0, 0, 140, 140, 26, OI["verm"])
    c.cube(*o2, 0, 0, 70, 140, 140, 26, OI["yellow"])
    c.cube(*o2, 0, 0, 140, 140, 140, 50, OI["sky"])
    c.text("one fit, zoomed", 900, 214, 26, False, GREY)
    for zc, title, sub in [(165, "inner train", "fits the model"), (83, "inner validation", "picks λ, epochs"),
                           (13, "outer test", "predicted once → OOF")]:
        y = o2[1] + 105 - zc
        c.text(title, 1068, y - 32, 30, False, INK, "left")
        c.text(sub, 1068, y + 2, 26, False, GREY, "left")
    c.line([(1352, 392), (1368, 392), (1368, 524), (1352, 524)], "#6B7280", 3)
    c.text("outer train", 1384, 440, 28, False, INK, "left")
    c.arrow([(900, 618), (900, 662)], lw=5, hl=20, hw=10)
    c.rrect(330, 668, 800, 150, 18, "#F3F4F6", "#6B7280", 3)
    c.line([(730, 688), (730, 720)], "#9CA3AF", 2.5, (6, 5))
    c.line([(730, 764), (730, 798)], "#9CA3AF", 2.5, (6, 5))
    c.arrow([(1130, 743), (1196, 743)], lw=5, hl=20, hw=10)
    c.rrect(1196, 668, 360, 150, 18, "#DCEFFB", OI["blue"], 3)
    c.text("Ridge on frozen pLMs", 530, 690, 30)
    c.text("9 pLMs · 540 fits", 530, 738, 26, False, GREY)
    c.text("or", 730, 728, 26, False, GREY)
    c.text("Frozen vs LoRA (ESM-2)", 930, 690, 30)
    c.text("30 fits per branch", 930, 738, 26, False, GREY)
    c.text("OOF predictions", 1376, 686, 30, True)
    c.text("every W cell", 1376, 728, 26, False, GREY)
    c.text("mean of 3 seeds", 1376, 760, 26, False, GREY)
    c.save(out, "slide-b-nested")


# ----------------------------------------------------------------------------- panel c
def panel_c(out):
    c = Canvas()
    c.lock(150, 390, 8, 22)
    c.text("Locked first", 150, 478, 30)
    c.text("before any T score", 150, 518, 26, False, GREY)
    c.text("LoRA-D, refit on all of W", 470, 40, 30, True)
    ys, oxm = [207, 457, 707], 470
    for oy in ys:
        for zz, col, h in [(0, OI["grey"], 14), (20, OI["grey"], 14), (40, OI["grey"], 14), (60, OI["orange"], 14), (80, OI["blue"], 12)]:
            c.cube(oxm, oy, 0, 0, zz, 90, 90, h, col)
    for sd, oy in zip([17, 29, 43], ys):
        c.text(f"seed {sd} · 2 epochs", oxm, oy + 100, 26)
    cy = [v - 7 for v in ys]
    c.line([(216, 424), (270, 424)])
    c.line([(270, cy[0]), (270, cy[2])])
    for y in cy:
        c.arrow([(270, y), (388, y)], lw=4, hl=16, hw=8)
        c.line([(552, y), (640, y)])
    c.line([(640, cy[0]), (640, cy[2])])
    c.arrow([(640, cy[1]), (722, cy[1])], lw=5, hl=20, hw=10)
    c.cube(820, 430, 0, 0, 0, 90, 90, 44, OI["orange"])
    c.text("mean of 3 seeds", 820, 548, 28)
    c.arrow([(912, 452), (966, 452)], lw=5, hl=20, hw=10)
    c.cube(1090, 405, 0, 0, 0, 130, 130, 16, OI["sky"])
    c.text("3-class calibrator", 1090, 548, 28)
    c.text("classes ≤ −1 · (−1, 1) · ≥ 1", 1090, 586, 26, False, GREY)
    c.rrect(980, 150, 220, 90, 14, "#DCEFFB", OI["blue"], 3)
    c.text("OOF of W", 1090, 160, 28, True)
    c.text("from panel b", 1090, 198, 24, False, GREY)
    c.arrow([(1090, 244), (1090, 360)], lw=4, hl=16, hw=8)
    c.arrow([(1216, 452), (1266, 452)], lw=5, hl=20, hw=10)
    c.rrect(1270, 330, 290, 290, 18, "#D8F0E8", OI["green"], 3.5)
    c.text("Final model", 1415, 346, 32, True)
    c.text("ΔPSI estimate", 1415, 396, 26, False, GREY)
    for i, (v, col) in enumerate([(0.55, OI["blue"]), (0.3, OI["sky"]), (0.15, OI["orange"])]):  # thanh minh hoạ
        c.rrect(1306, 450 + i * 34, 218 * v / 0.55, 22, 4, col, "#4B5563", 1.5)
    c.text("class probabilities", 1415, 558, 26, False, GREY)
    c.arrow([(1415, 624), (1415, 770)], "#6B7280", 4, 18, 8, (12, 9))
    c.rrect(1110, 774, 450, 76, 14, "#F6F7F9", "#6B7280", 3, (10, 8))
    c.text("T scored once, after the lock", 1335, 796, 28)
    for i, (col, t) in enumerate([(OI["grey"], "ESM-2 35M, frozen"), (OI["orange"], "LoRA adapters (q, v)"), (OI["blue"], "regression head")]):
        c.rrect(1296, 52 + i * 46, 30, 26, 5, col, "#4B5563", 2)
        c.text(t, 1340, 48 + i * 46, 26, False, INK, "left")
    c.save(out, "slide-c-final")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    out.mkdir(parents=True, exist_ok=True)
    for fn in (overview, panel_a, panel_b, panel_c):
        fn(out)
    print("macros:", dict(W=(W_PEP, W_CELLS, W_GROUPS), T=(T_PEP, T_CELLS, T_GROUPS)))
    print("written to", out)
