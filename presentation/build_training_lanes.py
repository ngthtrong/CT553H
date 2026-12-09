#!/usr/bin/env python3
"""Four training-pipeline figures on two lanes, W (development) and T (held out).

Content follows presentation/figure-spec.md, cut down to few words; what was taken off the figures
is listed in presentation/figure-moved-text.md. Measured numbers are read, never typed, from
training-figure-data.json, the refit model card and the thesis number macros; thresholds and
hyperparameters are protocol constants. Three drawings in assets/illustrations were generated with
Figma AI (see the README there). Reads only, loads no model.

    .venv/bin/python -I presentation/build_training_lanes.py
    node presentation/render_diagram.js training-{overview,a,b,c}-lanes

Writes presentation/assets/slides/training-{overview,a,b,c}-lanes.{svg,html}.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "assets" / "slides"

_spec = importlib.util.spec_from_file_location("lane_kit", HERE / "lane_kit.py")
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
Fig, badge, arrow = K.Fig, K.badge, K.arrow
INK, MUTED, GRAY, LINE, FILL, FILL2, DARK, WHITE = K.INK, K.MUTED, K.GRAY, K.LINE, K.FILL, K.FILL2, K.DARK, K.WHITE
ACCENT, ACCENT_FILL, HELD, HELD_DARK = K.ACCENT, K.ACCENT_FILL, K.HELD, K.HELD_DARK
LIGHT, WT_GREY = "#aab0ba", "#8a919c"

# ------------------------------------------------------------------------------------ sources

D = json.loads((OUT / "training-figure-data.json").read_text(encoding="utf-8"))
CARD = json.loads((ROOT / "research/lora-refit-transfer-2026-11-16/model-card.json").read_text(encoding="utf-8"))

MACROS: dict[str, str] = {}
for tex in sorted((ROOT / "report/assets").rglob("*.tex")):
    for name, value in re.findall(r"\\(?:newcommand|providecommand)\{\\(n[A-Za-z]+)\}\{((?:[^{}\n]|\{[^{}\n]*\})*)\}",
                                  tex.read_text(encoding="utf-8")):
        MACROS.setdefault(name, value)


def m(name: str) -> str:
    return MACROS[name].replace("\\,", ",")


def c(v: int) -> str:
    return f"{v:,}"


T_PEP, T_CELLS, T_GROUPS = m("nTPeptides"), m("nTCells"), m("nTGroups")
W_PEP, W_CELLS, W_GROUPS = m("nVthreeNPeptides"), m("nVthreeNCells"), m("nVthreeNGroups")

EX, CELL, PARAMS, MIX = D["example"], D["example"]["cell"], D["params"], D["class_mix"]
SPLIT = D["inner_split_seed17_fold0"]
L5D = f"{CELL['wt']}{CELL['position']}{CELL['mut']}"
DPSI = f"+{CELL['dpsi_mean']:.2f}"
CAMPAIGN = CARD["campaign"][:8]
HASHES = [x["sha256"][:6] for x in CARD["models"]]
SEEDS = [x["seed"] for x in CARD["models"]]
EPOCHS = [x["epochs"] for x in CARD["models"]]
PLMS = ["ESM-2 8M", "ESM-2 35M", "ESM-2 150M", "ESM-2 650M", "ESM-1b 650M", "ESM-1v 650M",
        "ESM C 300M", "ProtT5 encoder", "Ankh base"]
assert CARD["parity"]["status"] == "pass"
assert CARD["campaign"] == D["model_card"]["campaign"]
assert c(sum(SPLIT["cells"].values())) == W_CELLS and c(MIX["n"]) == W_CELLS
assert EX["sequence"][CELL["position"] - 1] == CELL["wt"]


def heat_cell(pos: int, aa: int):
    v = EX["matrix"][pos][aa]
    return WT_GREY if v is None else K.diverge(v)


def ring(f, cx, cy, r):
    """The one marker of the example mutation, the same in every figure."""
    f.circle(cx, cy, r, None, WHITE, 7)
    f.circle(cx, cy, r, None, INK, 4)


def hbars(f, x, y, w, h, counts, fill, gap=1):
    top, bw = max(counts), w / len(counts)
    for i, n in enumerate(counts):
        if n:
            hh = max(1.5, n / top * h)
            f.rect(x + i * bw, y + h - hh, bw - gap, hh, fill)


def reporter(f, x, y):
    """DsRed - IRES - GFP - peptide, 400 px wide and 52 high."""
    for bx, w, label, fill, ink in ((0, 116, "DsRed", FILL2, INK), (186, 104, "GFP", FILL2, INK),
                                    (290, 118, "peptide", ACCENT, WHITE)):
        f.rect(x + bx, y, w, 52, fill, DARK if fill != ACCENT else None, 2.4, 8)
        f.text(x + bx + w / 2, y + 36, label, 28, True, ink, "middle")
    f.line(x + 116, y + 26, x + 186, y + 26, DARK, 4)
    f.text(x + 151, y + 16, "IRES", 24, False, MUTED, "middle")


# ----------------------------------------------------------------------------------- overview

def overview() -> Fig:
    f = Fig("training-overview-lanes", "Training pipeline overview: two lanes, W and T")
    with f.group("headers"):
        for x, letter, title in ((0, "a", "Data"), (660, "b", "Development on W"), (1480, "c", "Final training")):
            badge(f, x + 28, 34, letter, r=28)
            f.text(x + 70, 48, title, 40, True)

    ys = [94, 261, 428, 595]
    with f.group("a-steps"):
        rows = [("GPS assay", "Zhang et al. 2023"), ("Reads → PSI", "≥ 10 reads per cell"),
                ("ΔPSI label", "mutant − WT"), (f"{W_GROUPS} groups", "5 outer folds")]
        for i, (y, (title, sub)) in enumerate(zip(ys, rows)):
            f.text(312, y + 64, title, 34, True)
            f.text(312, y + 108, sub, 28, False, MUTED)
            if i < 3:
                arrow(f, [(165, y + 138), (165, y + 163)], sw=4, head=13)
        y = ys[0]
        K.embed(f, "cell", 28, y + 14, 148)
        K.embed(f, "sorter", 158, y + 2, 150)
        y = ys[1]
        K.embed(f, "sequencer", 28, y + 6, 172)
        hbars(f, 206, y + 30, 90, 84, D["reads_hist"]["counts"], DARK, 0.8)
        f.line(200, y + 22, 200, y + 118, ACCENT, 5)
        y = ys[2]
        for i in range(12):
            for j in range(7):
                f.rect(58 + i * 18, y + 6 + j * 18, 18, 18, heat_cell(i, j))
        ring(f, 58 + 4 * 18 + 9, y + 6 + 2 * 18 + 9, 13)
        y = ys[3]
        for k, (cx, cy) in enumerate(((82, 38), (164, 38), (123, 100))):
            K.cluster(f, cx, y + cy, 36, k * 1.3)
        for k in range(5):
            f.rect(228, y + 8 + k * 25, 62, 19, WHITE, DARK, 2.4, 5)

    with f.group("a-set-W"):
        arrow(f, [(165, 733), (165, 760)], DARK)
        K.layers(f, 70, 794, 130, 5, 15)
        f.text(232, 806, "W · development", 34, True)
        f.text(232, 848, f"{W_PEP} peptides · {W_CELLS} cells")

    with f.group("b-input"):
        K.peptide(f, 690, 128, 13, 17, 6, CELL["position"] - 1)
        arrow(f, [(1220, 128), (1272, 128)], DARK)
        f.text(1290, 141, "ΔPSI", 36, True)
        arrow(f, [(1040, 158), (1040, 186)])

    with f.group("b-loop"):
        f.rect(660, 190, 760, 584, None, "#9aa1ab", 3, 30, "13 10")
        K.loop_icon(f, 708, 232, 18, DARK, 4.4)
        f.text(742, 245, "3 seeds × 5 outer folds", 34, True)
        for i in range(5):
            x, test = 680 + i * 148, i == 4
            f.rect(x, 266, 136, 54, WHITE if test else FILL2, INK if test else None, 4, 11)
            f.text(x + 68, 303, "test" if test else "train", 28, test, INK, "middle")
        f.rect(680, 330, 438, 54, DARK, rx=11)
        f.text(899, 367, "inner train", 28, True, WHITE, "middle")
        f.rect(1128, 330, 132, 54, LINE, rx=11)
        f.text(1194, 367, "val", 28, True, INK, "middle")
        f.text(1040, 426, "train on: B, WT PSI ≤ 4 · D, all", 28, False, INK, "middle")
        for i in range(9):
            K.layers(f, 690 + (i % 3) * 88, 470 + (i // 3) * 56, 66, 3, 9, d=11)
        K.snowflake(f, 986, 536, 34, DARK, 4)
        f.line(1040, 452, 1040, 712, LINE, 2.4, "7 7")
        K.layers(f, 1138, 478, 176, 10, 14, dots=True, d=26)
        f.text(848, 672, "Ridge", 34, True, INK, "middle")
        f.text(848, 710, "9 frozen pLMs", 28, False, INK, "middle")
        f.text(1226, 672, "ESM-2 35M", 34, True, INK, "middle")
        f.text(1226, 710, "frozen / LoRA", 28, False, ACCENT, "middle")
        f.text(1040, 754, "pick by inner-val MSE → refit → score test", 28, False, INK, "middle")

    with f.group("b-output"):
        arrow(f, [(1040, 776), (1040, 800)])
        hbars(f, 770, 806, 80, 64, [3, 6, 9, 7, 4], DARK, 5)
        f.text(876, 834, f"{W_CELLS} predictions", 34, True)
        f.text(876, 872, "out of fold, 3-seed mean", 28, False, MUTED)

    steps = [("Lock protocol", "before any LoRA score on T", INK), ("Refit on all of W", "LoRA-D, 3 seeds", ACCENT),
             ("Average 3 seeds", "raw ΔPSI scores", ACCENT), ("Calibrate 3 classes", "W out-of-fold only", DARK),
             ("Final model", "ΔPSI + probabilities", INK)]
    with f.group("c-steps"):
        for i, (title, sub, tone) in enumerate(steps):
            y = 94 + i * 162
            badge(f, 1612, y + 40, i + 1, tone, 23)
            f.text(1648, y + 52, title, 34, True)
            f.text(1590, y + 100, sub, 28, False, MUTED)
            if i < 4:
                arrow(f, [(1525, y + 118), (1525, y + 156)], sw=4, head=13)
        K.padlock(f, 1494, 118, 62, INK)
        K.layers(f, 1478, 288, 94, 6, 13, dots=True, d=15)
        for k in range(3):
            K.doc(f, 1478 + k * 18, 428 + k * 9, 48, 66, ACCENT, 3, 2.6)
        f.line(1480, 674, 1576, 674, DARK, 3)
        for k, share in enumerate((MIX["neg"], MIX["neutral"], MIX["pos"])):
            hh = max(5, share / MIX["neutral"] * 84)
            f.rect(1489 + k * 29, 674 - hh, 22, hh, DARK)
        K.shield(f, 1525, 797, 46)

    with f.group("t-lane"):
        K.padlock(f, 34, 920, 50, HELD)
        f.text(104, 944, "T · held out", 34, True, HELD_DARK)
        f.text(104, 988, f"{T_PEP} peptides · {T_CELLS} cells")
        arrow(f, [(540, 954), (1478, 954)], HELD, 5, "13 10", 18)
        f.text(1010, 938, "never fits, selects or calibrates", 28, True, HELD_DARK, "middle")
        f.text(1010, 991, "examined before: post-hoc transfer", 28, True, HELD_DARK, "middle")
        K.target(f, 1525, 954, 38, HELD)
        badge(f, 1612, 936, 6, HELD, 23)
        f.text(1648, 948, "Score T once", 34, True)
        f.text(1590, 989, "evaluation only", 28, False, MUTED)

    with f.group("links"):
        arrow(f, [(40, 663), (12, 663), (12, 955), (32, 955)], HELD, 5, "13 10")
        arrow(f, [(616, 828), (640, 828), (640, 128), (672, 128)], DARK)
        arrow(f, [(1420, 296), (1478, 296)], DARK)
        arrow(f, [(1280, 840), (1450, 840), (1450, 625), (1478, 625)], DARK)
        arrow(f, [(1525, 862), (1525, 912)], HELD, 5, "8 7")

    with f.group("legend"):
        items = [(ACCENT, "trained weights"), (INK, "locked / final"), (HELD, "held-out T")]
        for row, (color, label) in enumerate(items):
            y = 22 + row * 30
            f.circle(1180, y, 10, color)
            f.text(1200, y + 8, label, 24, False, MUTED)
    return f


# ----------------------------------------------------------------------------------------- A

def figure_a() -> Fig:
    f = Fig("training-a-lanes", "Training pipeline A: data collection and processing")
    xs = [0, 505, 1010, 1515]
    for i, (x, title) in enumerate(zip(xs, ("GPS assay", "Reads → PSI", "ΔPSI label", "Group split"))):
        with f.group(f"step{i + 1}-title"):
            badge(f, x + 28, 34, i + 1)
            f.text(x + 68, 47, title, 38, True)
            if i < 3:
                arrow(f, [(x + 400, 34), (x + 480, 34)], DARK)

    with f.group("step1"):
        x = xs[0]
        reporter(f, x + 42, 82)
        arrow(f, [(x + 242, 142), (x + 242, 170)], sw=4)
        K.embed(f, "cell", x + 112, 164, 262)
        arrow(f, [(x + 242, 356), (x + 242, 372)], sw=4, head=11)
        f.text(x + 384, 200, "Zhang et al.", 24, False, MUTED)
        f.text(x + 384, 230, "2023", 24, False, MUTED)
        K.embed(f, "sorter", x + 112, 358, 296)
        reads = (CELL["bins"]["sat_a"], CELL["bins"]["sat_b"])
        top = max(max(r) for r in reads)
        stream = x + 112 + 280 / 640 * 296
        for b in range(6):
            x0 = x + 52 + b * 66
            f.line(stream, 600, x0 + 26, 636, LINE, 2.4)
        for b in range(6):
            x0 = x + 52 + b * 66
            for h, col in enumerate((DARK, LIGHT)):
                K.tube(f, x0 + h * 28, 642, 24, 118, reads[h][b] / top, col)
            f.text(x0 + 26, 794, str(b + 1), 28, False, INK, "middle")
        f.text(x + 46, 830, "unstable", 28, True)
        f.text(x + 446, 830, "stable", 28, True, INK, "end")
        arrow(f, [(x + 200, 820), (x + 318, 820)], sw=4)
        f.text(x + 46, 864, f"reads of {L5D}", 24, False, MUTED)
        for h, (col, label) in enumerate(((DARK, "half a"), (LIGHT, "half b"))):
            f.rect(x + 244 + h * 114, 846, 20, 20, col, rx=4)
            f.text(x + 270 + h * 114, 864, label, 24, False, MUTED)

    with f.group("step2"):
        x = xs[1]
        K.embed(f, "sequencer", x + 92, 52, 300)
        f.text(x + 46, 340, "PSI =", 34, True)
        f.text(x + 292, 318, "Σ bin × reads", 28, False, INK, "middle")
        f.line(x + 170, 330, x + 416, 330, INK, 3)
        f.text(x + 292, 366, "Σ reads", 28, False, INK, "middle")
        lo, hi = 0.6, D["reads_hist"]["edges"][-1]
        left, right, base, height = x + 96, x + 464, 762, 300
        px = lambda v: left + (v - lo) / (hi - lo) * (right - left)
        py = lambda n: base - n / 20000 * height
        f.rect(px(lo), py(20000), px(1.0) - px(lo), height, FILL2)
        for n, label in ((0, "0"), (10000, "10k"), (20000, "20k")):
            f.line(left, py(n), right, py(n), LINE, 1.6)
            f.text(left - 12, py(n) + 9, label, 24, False, MUTED, "end")
        f.text(x + 30, 424, "cells", 24, False, MUTED)
        edges, counts = D["reads_hist"]["edges"], D["reads_hist"]["counts"]
        for i, n in enumerate(counts):
            if n:
                f.rect(px(edges[i]), py(n), px(edges[i + 1]) - px(edges[i]) - 1.5, base - py(n), GRAY)
        med = px(math.log10(D["reads_median"]))
        f.line(med, 440, med, base, INK, 3, "8 6")
        f.text(med + 8, 430, f"median {D['reads_median']:.0f}", 24, True)
        f.line(px(1.0), 438, px(1.0), base + 4, ACCENT, 7)
        f.text(px(1.0) + 11, 500, "QC ≥ 10", 28, True, ACCENT)
        f.line(left, base, right, base, INK, 3)
        for v, label in ((1, "10"), (2, "100"), (3, "1,000")):
            f.line(px(v), base, px(v), base + 10, INK, 3)
            f.text(px(v), 802, label, 24, False, INK, "middle")
        f.text((left + right) / 2, 842, "reads per cell (log scale)", 24, False, MUTED, "middle")

    with f.group("step3"):
        x = xs[2]
        f.text(x + 262, 100, "mutant − WT, one peptide", 28, False, INK, "middle")
        ox, oy, cw, ch = x + 62, 170, 14, 28
        for a, letter in enumerate(EX["aa_order"]):
            f.text(x + 44, oy + a * ch + 23, letter, 24, False, INK, "middle")
            for p in range(28):
                f.rect(ox + p * cw, oy + a * ch, cw, ch, heat_cell(p, a))
        cx = ox + (CELL["position"] - 1) * cw + cw / 2
        cy = oy + EX["aa_order"].index(CELL["mut"]) * ch + ch / 2
        ring(f, cx, cy, 18)
        f.line(cx + 8, cy - 19, cx + 30, 154, INK, 3)
        f.text(cx + 36, 152, f"{L5D}: {DPSI}", 28, True)
        for pos in (1, 5, 10, 15, 20, 25):
            tx = ox + (pos - 1) * cw + cw / 2
            f.line(tx, oy + 20 * ch, tx, oy + 20 * ch + 7, INK, 2.4)
            f.text(tx, 762, str(pos), 24, False, INK, "middle")
        f.text(ox + 196, 792, "position in the 28-aa peptide", 24, False, MUTED, "middle")
        for i in range(56):
            f.rect(ox + i * 5, 810, 5.5, 22, K.diverge(-2 + 4 * i / 55))
        f.text(ox, 862, "−2", 24)
        f.text(ox + 140, 862, "0", 24, False, INK, "middle")
        f.text(ox + 280, 862, "+2", 24, False, INK, "end")
        f.rect(ox + 316, 810, 22, 22, WT_GREY)
        f.text(ox + 346, 830, "WT", 24)

    with f.group("step4"):
        x = xs[3]
        for k, (cx, cy) in enumerate(((80, 146), (242, 146), (404, 146), (161, 252), (323, 252))):
            K.cluster(f, x + cx, cy, 54, k * 1.7)
        arrow(f, [(x + 242, 312), (x + 242, 346)], sw=4)
        for i, fold in enumerate(D["folds"]):
            bx = x + 24 + i * 89
            f.rect(bx, 354, 80, 68, WHITE, DARK, 3, 11)
            f.text(bx + 40, 400, str(fold["peptides"]), 34, True, INK, "middle")
        f.text(x + 242, 460, "peptides per fold", 24, False, MUTED, "middle")
        edges, counts = D["psi_wt_hist"]["edges"], D["psi_wt_hist"]["counts"]
        left, right, base, height = x + 70, x + 460, 762, 200
        px = lambda v: left + (v - edges[0]) / (edges[-1] - edges[0]) * (right - left)
        py = lambda n: base - n / 40 * height
        f.rect(left, 500, px(4) - left, base - 500, ACCENT_FILL)
        for n in (0, 20, 40):
            f.line(left, py(n), right, py(n), LINE, 1.6)
            f.text(left - 12, py(n) + 9, str(n), 24, False, MUTED, "end")
        f.text(x + 4, 492, "peptides", 24, False, MUTED)
        for i, n in enumerate(counts):
            if n:
                f.rect(px(edges[i]), py(n), px(edges[i + 1]) - px(edges[i]) - 1.5, base - py(n),
                       GRAY if edges[i] < 4 else LIGHT)
        for v in (3, 5):
            f.line(px(v), 500, px(v), base, DARK, 2.4, "7 6")
        f.line(px(4), 478, px(4), base, ACCENT, 5, "11 7")
        s = D["psi_wt_hist"]["strata"]
        for lo_v, hi_v, key in ((1.5, 3, "le3"), (3, 4, "gt3_le4"), (4, 5, "gt4_le5"), (5, 6, "gt5")):
            f.text((px(lo_v) + px(hi_v)) / 2, 533, str(s[key]), 28, True, INK, "middle")
        f.text(px(4) - 12, 492, "arm B ≤ 4", 24, True, ACCENT, "end")
        f.line(left, base, right, base, INK, 3)
        for v in (2, 3, 4, 5, 6):
            f.text(px(v), 802, str(v), 24, False, INK, "middle")
        f.text((left + right) / 2, 842, "PSI of the wild type", 24, False, MUTED, "middle")

    with f.group("lanes"):
        f.line(0, 886, 2000, 886, LINE, 2)
        arrow(f, [(4, 920), (62, 920)], DARK, 6, None, 18)
        f.text(80, 932, "W · development", 34, True)
        f.text(400, 930, f"saturation, full PSI · all 19 substitutions · {W_PEP} peptides · {W_CELLS} cells · "
                         f"{W_GROUPS} groups, none shared with T")
        arrow(f, [(4, 975), (62, 975)], HELD, 6, "11 8", 18)
        f.text(80, 987, "T · held out", 34, True, HELD_DARK)
        w = f.text(400, 985, f"scanning rep1, R/A/S · {T_PEP} peptides · {T_CELLS} cells · {T_GROUPS} groups · ")
        f.text(400 + w + 6, 985, "examined before: post-hoc", 28, True, HELD_DARK)
    return f


# ----------------------------------------------------------------------------------------- B

def figure_b() -> Fig:
    f = Fig("training-b-lanes", "Training pipeline B: nested development on W")
    with f.group("inputs"):
        f.text(20, 46, "LoRA-D forward pass", 38, True)
        seq, pos = EX["sequence"], CELL["position"] - 1
        mutant = seq[:pos] + CELL["mut"] + seq[pos + 1:]
        for row, (label, s) in enumerate((("WT", seq), ("mut", mutant))):
            y = 78 + row * 60
            f.text(24, y + 37, label, 30, True)
            for i, ch in enumerate(s):
                hit = i == pos
                f.rect(116 + i * 36, y, 34, 52, ACCENT if hit else FILL, rx=7)
                f.text(116 + i * 36 + 17, y + 37, ch, 30, hit, WHITE if hit else INK, "middle")
        f.text(1148, 175, f"{CELL['wt']}{CELL['position']} → {CELL['mut']}", 36, True, ACCENT)
        f.circle(1416, 134, 30, None, INK, 6)
        f.line(1395, 155, 1437, 113, INK, 6)
        f.text(1468, 126, "never inputs: PSI, reads,", 30, True)
        f.text(1468, 168, "group ID, fold ID", 30, True)
        arrow(f, [(148, 196), (148, 232)], sw=4)

    with f.group("encoder"):
        K.layers(f, 36, 270, 224, 12, 20, dots=True, d=30, t=13)
        f.text(292, 296, "ESM-2 35M", 38, True)
        f.text(292, 340, "frozen, 12 layers", 30)
        f.circle(304, 396, 12, ACCENT)
        f.text(328, 406, "LoRA adapters", 30, True, ACCENT)
        f.text(292, 450, "query + value", 30)
        f.text(292, 492, f"rank {CARD['adapter']['rank']}, α {CARD['adapter']['alpha']}", 30)
        arrow(f, [(576, 374), (646, 374)], DARK, 5, None, 17)

    with f.group("tensors"):
        for y, label in ((300, "WT 28×480"), (442, "mut 28×480")):
            K.slab(f, 662, y, 180, 36, 20, sw=2.4)
            f.text(752, y + 90, label, 28, False, INK, "middle")
        arrow(f, [(848, 300), (924, 300), (924, 334)], sw=4)
        arrow(f, [(848, 442), (924, 442), (924, 414)], sw=4)
        f.circle(924, 374, 38, WHITE, INK, 4)
        f.text(924, 388, "Δ", 38, True, INK, "middle")
        f.text(926, 262, "mut − WT", 30, True, INK, "middle")
        arrow(f, [(964, 374), (1010, 374)], DARK, 5, None, 17)

    with f.group("pooled"):
        f.text(1218, 300, "1,020 values", 30, True, INK, "middle")
        for x, w, value, label, fill in ((1018, 170, "480", "site", LIGHT), (1192, 170, "480", "mean", FILL2),
                                         (1366, 62, "60", "seq", FILL)):
            f.rect(x, 324, w, 100, fill, DARK, 2.4, 11)
            f.text(x + w / 2, 385, value, 30, True, INK, "middle")
            f.text(x + w / 2, 466, label, 28, False, INK, "middle")
        arrow(f, [(1436, 374), (1482, 374)], DARK, 5, None, 17)

    with f.group("head"):
        f.text(1598, 240, "head", 30, True, ACCENT, "middle")
        K.mlp(f, [1508, 1598, 1688], 374, [7, 4, 1], 36, 12)
        for x, s in ((1508, "1,020"), (1598, "64"), (1688, "1")):
            f.text(x, 526, s, 28, False, INK, "middle")
        arrow(f, [(1708, 374), (1790, 374)], DARK, 5, None, 17)
        f.circle(1886, 374, 86, WHITE, INK, 5)
        f.text(1886, 389, "ΔPSI", 40, True, INK, "middle")

    with f.group("parameters"):
        share = PARAMS["trainable"] / PARAMS["encoder"]
        f.rect(36, 552, 520, 22, FILL2, rx=5)
        f.rect(36, 552, max(4.0, 520 * share), 22, ACCENT)
        f.text(584, 574, f"{c(PARAMS['trainable'])} trainable weights = "
                         f"{PARAMS['trainable_pct_of_encoder']:.2f}% of the encoder", 30, True, ACCENT)
        f.line(0, 606, 2000, 606, LINE, 2)

    with f.group("nested-split"):
        f.text(20, 656, "Nested split by protein group", 36, True)
        for r, seed in enumerate(SEEDS):
            f.text(20, 724 + r * 56, f"s{seed}", 28)
            for k in range(5):
                on = r == 0 and k == 0
                f.rect(88 + k * 52, 690 + r * 56, 46, 46, ACCENT if on else WHITE, None if on else DARK, 2.4, 9)
        f.text(216, 890, "15 runs", 28, False, MUTED, "middle")
        arrow(f, [(360, 713), (400, 713)], ACCENT, 5)
        x0, span = 414, 500
        cells, total = SPLIT["cells"], sum(SPLIT["cells"].values())
        x = x0
        for key, label, fill, ink in (("train", "train", DARK, WHITE), ("validation", "val", LINE, INK),
                                      ("test", "test", WHITE, INK)):
            w = span * cells[key] / total
            f.rect(x, 686, w - 4, 56, fill, INK if key == "test" else None, 4, 10)
            f.text(x + w / 2 - 2, 725, label, 30, True, ink, "middle")
            x += w
        f.text(x0, 782, f"{c(cells['train'])} / {c(cells['validation'])} / {c(cells['test'])} cells")
        for i, (arm, n, note) in enumerate((("D", SPLIT["train_cells_arm_D"], "D: all of W"),
                                            ("B", SPLIT["train_cells_arm_B"], "B: WT PSI ≤ 4"))):
            y = 800 + i * 42
            f.rect(x0, y, 250 * n / SPLIT["train_cells_arm_D"], 32, DARK if arm == "D" else LIGHT, rx=7)
            f.text(x0 + 264, y + 26, note)
        f.text(x0, 908, "pick on val → refit → score test", 30, True)
        f.text(20, 950, "arms change training only; seeds share the folds")
        f.text(20, 992, f"out-of-fold ΔPSI for all {W_CELLS} cells", 30, True)

    with f.group("recipes"):
        f.line(962, 630, 962, 1000, LINE, 2)
        K.snowflake(f, 1010, 644, 22, DARK, 3.4)
        f.text(1046, 656, "9 frozen pLMs + ridge", 36, True)
        for i, name in enumerate(PLMS):
            x, y = 988 + (i % 3) * 224, 686 + (i // 3) * 68
            f.rect(x, y, 218, 58, FILL, DARK, 1.8, 10)
            f.text(x + 109, y + 39, name, 28, False, INK, "middle")
        f.text(990, 920, "540 outer fits", 30, True)
        f.text(990, 962, "frozen vs LoRA: same data, folds, head")

    with f.group("curves"):
        f.text(1700, 656, "ESM-2 35M", 36, True)
        curves = {name: [e["validation_mse"] for e in D["logs"][key]["epochs"] if e["validation_mse"] > 0]
                  for name, key in (("LoRA-D", "lora_D_17_0"), ("frozen-D", "frozen_D_17_0"))}
        lo, hi = 0.236, 0.280
        px = lambda i: 1780 + i * 40
        py = lambda v: 866 - (v - lo) / (hi - lo) * 180
        for v in (0.24, 0.26):
            f.line(1766, py(v), 1992, py(v), LINE, 1.8)
            f.text(1752, py(v) + 9, f"{v:.2f}", 24, False, MUTED, "end")
        for name, col in (("LoRA-D", ACCENT), ("frozen-D", GRAY)):
            vals = curves[name]
            f.poly([(px(i), py(v)) for i, v in enumerate(vals)], None, col, 5, closed=False)
            best = min(range(len(vals)), key=vals.__getitem__)
            for i, v in enumerate(vals):
                f.circle(px(i), py(v), 12 if i == best else 5, col if i == best else WHITE, col, 3)
        for i in range(max(map(len, curves.values()))):
            f.text(px(i), 900, str(i + 1), 24, False, MUTED, "middle")
        f.circle(1710, 922, 10, ACCENT)
        f.text(1728, 931, "LoRA-D", 24, True, ACCENT)
        f.circle(1856, 922, 10, GRAY)
        f.text(1874, 931, "frozen-D", 24, True, MUTED)
        f.text(1700, 960, "big dot: chosen epoch", 24)
        f.text(1700, 990, "val MSE, 1 of 15 runs", 24, True)
    return f


# ----------------------------------------------------------------------------------------- C

def figure_c() -> Fig:
    f = Fig("training-c-lanes", "Training pipeline C: final training and the locked test")
    xs = [0, 408, 816, 1224, 1632]
    titles = (("Lock protocol", INK), ("Refit on W", ACCENT), ("Seed mean", ACCENT), ("Calibrate", DARK),
              ("Final model", INK))
    for i, (x, (title, tone)) in enumerate(zip(xs, titles)):
        with f.group(f"step{i + 1}-title"):
            badge(f, x + 28, 34, i + 1, tone)
            f.text(x + 68, 47, title, 38, True)
            if i < 4:
                arrow(f, [(x + 368, 400), (x + 404, 400)], DARK, 6, None, 18)

    def caption(x, first, second):
        f.text(x + 180, 722, first, 30, True, INK, "middle")
        f.text(x + 180, 764, second, 28, False, INK, "middle")

    with f.group("step1"):
        x = xs[0]
        f.rect(x + 46, 130, 268, 420, WHITE, INK, 5, 18)
        f.rect(x + 122, 108, 116, 48, DARK, rx=12)
        f.circle(x + 180, 108, 14, WHITE, DARK, 6)
        for k, item in enumerate(("recipes", "endpoint", "2 contrasts", "intervals")):
            y = 196 + k * 74
            f.rect(x + 70, y, 40, 40, WHITE, DARK, 3, 7)
            f.path(f"M{x + 78} {y + 21} L{x + 87} {y + 31} L{x + 103} {y + 10}", None, INK, 5)
            f.text(x + 126, y + 31, item, 30)
        f.circle(x + 284, 534, 66, WHITE)
        K.padlock(f, x + 244, 482, 80, INK)
        f.text(x + 180, 628, f"campaign {CAMPAIGN}", 28, False, MUTED, "middle")
        caption(x, "locked before any", "LoRA score on T")

    with f.group("step2"):
        x = xs[1]
        K.layers(f, x + 120, 128, 120, 4, 15)
        f.text(x + 264, 164, "W", 38, True)
        for k, (seed, epochs) in enumerate(zip(SEEDS, EPOCHS)):
            cx = x + 62 + k * 118
            arrow(f, [(x + 180, 206), (cx, 276)], sw=4)
            K.layers(f, cx - 48, 308, 96, 9, 15, dots=True, d=18)
            f.text(cx, 504, f"s{seed}", 30, True, INK, "middle")
            for e in range(epochs):
                f.rect(cx - 34 + e * 36, 524, 32, 32, ACCENT, rx=6)
        f.text(x + 180, 598, "■ = 1 LoRA epoch, fixed", 24, False, MUTED, "middle")
        f.text(x + 180, 634, "no validation set", 24, False, MUTED, "middle")
        caption(x, "all of W, 3 seeds", "LoRA-D + frozen-D")

    with f.group("step3"):
        x = xs[2]
        dots = (x + 74, x + 140, x + 296)
        mean = sum(dots) / 3
        for k, (seed, sha, dx) in enumerate(zip(SEEDS, HASHES, dots)):
            cx = x + 62 + k * 118
            f.text(cx, 128, f"s{seed}", 30, True, INK, "middle")
            K.doc(f, cx - 38, 146, 76, 100, ACCENT, 4, 3.4)
            f.text(cx, 284, sha, 24, False, MUTED, "middle")
            arrow(f, [(cx, 306), (dx, 424)], sw=4)
        f.line(x + 20, 442, x + 346, 442, INK, 4)
        for dx in dots:
            f.circle(dx, 442, 15, WHITE, ACCENT, 5)
        arrow(f, [(mean, 466), (mean, 524)], ACCENT, 5, None, 17)
        f.circle(mean, 552, 24, ACCENT)
        f.text(mean + 40, 562, "mean", 30, True, ACCENT)
        f.text(x + 346, 484, "ΔPSI", 28, False, INK, "end")
        f.text(x + 180, 628, "schematic", 24, False, MUTED, "middle")
        caption(x, "mean of the 3 raw", "ΔPSI scores")

    with f.group("step4"):
        x = xs[3]
        left, right, base, top = x + 48, x + 336, 400, 150
        f.line(left, base, right, base, INK, 4)
        f.line(left, base, left, top - 20, INK, 4)
        f.text(left + 12, 124, "probability", 24, False, MUTED)
        span, height = right - left, base - top
        curves = []
        for k in range(61):
            s = -3 + 6 * k / 60
            low, high = math.exp(-2.4 * (s + 1.2)), math.exp(2.4 * (s - 1.2))
            total = 1 + low + high
            curves.append((left + span * k / 60, low / total, 1 / total, high / total))
        for idx, col, dash in ((1, DARK, None), (2, GRAY, "10 7"), (3, ACCENT, None)):
            f.poly([(p[0], base - p[idx] * height) for p in curves], None, col, 5, dash, closed=False)
        f.text(left + 12, 268, "≤ −1", 24, True, DARK)
        f.text(right - 2, 268, "≥ +1", 24, True, ACCENT, "end")
        f.text((left + right) / 2, 158, "between", 24, False, MUTED, "middle")
        f.text((left + right) / 2, 434, "score (schematic)", 24, False, MUTED, "middle")
        n, bx, bw = MIX["n"], x + 36, 296
        w_neg, w_pos = max(6, bw * MIX["neg"] / n), bw * MIX["pos"] / n
        f.rect(bx, 478, w_neg, 54, DARK)
        f.rect(bx + w_neg, 478, bw - w_neg - w_pos, 54, FILL2)
        f.rect(bx + bw - w_pos, 478, w_pos, 54, ACCENT)
        f.text(bx, 566, f"{MIX['neg'] / n:.1%}", 28, True)
        f.text(bx + bw / 2, 566, f"{MIX['neutral'] / n:.1%}", 28, True, INK, "middle")
        f.text(bx + bw, 566, f"{MIX['pos'] / n:.1%}", 28, True, ACCENT, "end")
        f.text(x + 180, 628, "true labels in W", 24, False, MUTED, "middle")
        caption(x, "W out-of-fold only", "3 classes, no T cell")

    with f.group("step5"):
        x = xs[4]
        for k in range(3):
            K.doc(f, x + 66 + k * 80, 130 + (k % 2) * 14, 68, 150, ACCENT, 4, 3.4)
        f.poly([(x + 36, 250), (x + 324, 250), (x + 324, 470), (x + 36, 470)], FILL, INK, 5)
        f.poly([(x + 36, 250), (x + 10, 216), (x + 118, 216), (x + 144, 250)], WHITE, INK, 4)
        f.poly([(x + 324, 250), (x + 350, 216), (x + 242, 216), (x + 216, 250)], WHITE, INK, 4)
        f.rect(x + 66, 286, 228, 120, WHITE, DARK, 3, 12)
        f.path(f"M{x + 88} 386 C{x + 180} 386 {x + 176} 306 {x + 272} 306", None, INK, 6)
        f.text(x + 180, 448, "+ calibrator", 28, False, INK, "middle")
        K.shield(f, x + 84, 536, 42)
        f.text(x + 140, 546, "parity: pass", 30, True)
        f.text(x + 180, 628, "W is now in-sample", 24, False, MUTED, "middle")
        caption(x, "ΔPSI + class", "probabilities")

    with f.group("t-lane"):
        f.line(0, 812, 1560, 812, LINE, 2)
        K.padlock(f, 12, 868, 66, HELD)
        f.text(108, 884, "T · held out", 38, True, HELD_DARK)
        f.text(108, 930, f"{T_PEP} peptides · {T_CELLS} cells")
        f.text(108, 970, f"{T_GROUPS} groups")
        arrow(f, [(640, 908), (1240, 908)], HELD, 6, "15 11", 20)
        f.text(940, 884, "never fits or tunes anything", 30, True, HELD_DARK, "middle")
        f.text(940, 958, "locked through steps 1–5", 28, False, HELD_DARK, "middle")
        badge(f, 1300, 880, 6, HELD)
        f.text(1344, 893, "Score T once", 38, True)
        f.text(1612, 892, "evaluation only", 28, False, MUTED)
        f.text(1344, 940, "LoRA-D vs frozen-D and ridge W5-D")
        f.text(1274, 986, "examined before: post-hoc transfer", 32, True, HELD_DARK)
        K.target(f, 1934, 884, 38, HELD)
        arrow(f, [(1812, 786), (1812, 826), (1520, 826), (1520, 860)], HELD, 6, "10 8", 20)
    return f


def main() -> int:
    bad = 0
    for build in (overview, figure_a, figure_b, figure_c):
        fig = build()
        fig.save(OUT)
        issues = fig.problems()
        bad += len(issues)
        size = (OUT / f"{fig.name}.svg").stat().st_size
        words = sum(len(t[4].split()) for t in fig.texts)
        print(f"{fig.name}: {len(fig.texts)} labels, {words} words, {size / 1024:.0f} KiB, {len(issues)} text problems")
        for line in issues:
            print("   ", line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
