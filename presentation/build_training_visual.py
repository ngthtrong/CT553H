#!/usr/bin/env python3
"""Projection-sized redraw of the training-pipeline diagrams (overview and zones A, B, C).

Skill: diagram-design (github.com/cathrynlavery/diagram-design), presentation type ramp. Same flow
and the same real-data illustrations as build_training_illustrated.py, but each block carries an icon
or a small chart instead of a paragraph: nothing below 18 px, one sans family, near-black text on
white. The wordy versions stay where they are; these are written to new *-visual files.

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_visual.py
    node presentation/render_diagram.js training-a-visual     # PNG + text-collision check

Numbers come from the thesis macros (report/assets/ch4/*.tex) through build_deck.py and from
assets/slides/training-figure-data.json (build_training_figdata.py); none are typed by hand.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

_kit = importlib.util.spec_from_file_location("diagram_kit", HERE / "diagram_kit.py")
K = importlib.util.module_from_spec(_kit)
_kit.loader.exec_module(K)
from_kit = (K.Canvas, K.shade, K.residue_fill)
Canvas, shade, residue_fill = from_kit
PAPER, SOFT, INK, INK2, RULE = K.PAPER, K.SOFT, K.INK, K.INK2, K.RULE
DATA_HI, DATA_MID, DATA_LO = K.DATA_HI, K.DATA_MID, K.DATA_LO
ACCENT, INFO, INFO_T, DANGER = K.ACCENT, K.INFO, K.INFO_T, K.DANGER
BORDER, HELD = K.BORDER, K.HELD

_deck = importlib.util.spec_from_file_location("deck", HERE / "build_deck.py")
deck = importlib.util.module_from_spec(_deck)
_deck.loader.exec_module(deck)
deck.load_numbers()
N = deck.N

DATA = json.loads((K.OUT / "training-figure-data.json").read_text(encoding="utf-8"))
EX, CELL = DATA["example"], DATA["example"]["cell"]
AA = EX["aa_order"]
MUT = f"{CELL['wt']}{CELL['position']}{CELL['mut']}"


def mutant_tile() -> tuple[str, str]:
    wt = EX["sequence"]
    p = CELL["position"] - 1
    return wt, wt[:p] + CELL["mut"] + wt[p + 1:]


def heat_map(c: Canvas, x: float, y: float, cw: float, ch: float, ring: float, ring_sw: float) -> None:
    """The delta PSI matrix of the example peptide, 28 sites by 20 residues, example cell ringed."""
    for r in range(28):
        for col in range(20):
            v = EX["matrix"][r][col]
            c.rect(x + col * cw, y + r * ch, cw + 0.2, ch + 0.2, "#b9bec9" if v is None else shade(v))
    c.circle(x + AA.index(CELL["mut"]) * cw + cw / 2, y + (CELL["position"] - 1) * ch + ch / 2,
             ring, "none", INK, ring_sw)


def colour_bar(c: Canvas, x: float, y: float, w: float, h: float, label_y: float) -> None:
    steps = 30
    for i in range(steps):
        c.rect(x + i * w / steps, y, w / steps + 0.2, h, shade(-2 + 4 * i / (steps - 1)))
    c.text(x, label_y, "−2", 18, 600)
    c.text(x + w / 2, label_y, "0", 18, 600, INK, "middle")
    c.text(x + w, label_y, "+2", 18, 600, INK, "end")


# ==================================================================== A. data collection
def diagram_a() -> Canvas:
    c = Canvas("training-a-visual", "A. Data collection and processing",
               "Four steps: the public GPS assay, read counts turned into PSI, the delta PSI label per "
               "mutation cell, and the protein-group split, feeding the held-out source T and the "
               "development set W.", 1280, 648)
    xs, CW, Y, CH = [8, 252, 496, 740], 218, 8, 584
    pad = 16

    def card(i, icon, title, sub):
        x = xs[i]
        c.card(x, Y, CW, CH, "data")
        c.icon_tile(x + pad, Y + pad, icon)
        c.badge(x + CW - 34, Y + 34, i + 1)
        c.text(x + pad, Y + 106, title, 26, 700)
        c.text(x + pad, Y + 132, sub, 18, 500, INK2)
        c.line(x + pad, Y + 488, x + CW - pad, Y + 488, RULE, 1.5)
        return x

    def facts(x, strong, plain):
        c.text(x + pad, Y + 518, strong, 19, 700)
        c.text(x + pad, Y + 550, plain, 19, 500, INK2)

    # 1 - the assay: read counts of one cell across the six sorting bins
    x = card(0, "flask", "GPS assay", "Zhang et al. 2023")
    c.text(x + pad, Y + 172, "Reads per bin", 18, 600)
    for k, (lab, col) in enumerate([("half a", DATA_HI), ("half b", DATA_MID)]):
        c.rect(x + pad + k * 94, Y + 186, 15, 15, col, None, 1, 3)
        c.text(x + pad + 21 + k * 94, Y + 199, lab, 18, 500, INK2)
    base, hgt, bw = Y + 424, 188, (CW - 2 * pad) / 6
    for i in range(6):
        for k, half in enumerate(("sat_a", "sat_b")):
            v = CELL["bins"][half][i]
            c.rect(x + pad + i * bw + 3 + k * 14, base - v / 62 * hgt, 13, v / 62 * hgt,
                   DATA_HI if k == 0 else DATA_MID)
        c.text(x + pad + i * bw + bw / 2, base + 24, str(i + 1), 18, 600, INK, "middle")
    c.line(x + pad, base, x + CW - pad, base, INK, 2)
    c.text(x + pad, Y + 470, "unstable", 18, 500, INK2)
    c.text(x + CW - pad, Y + 470, "stable", 18, 500, INK2, "end")
    facts(x, "Saturation → W", "Scanning → T")

    # 2 - reads to PSI, with the QC line where cells are dropped
    x = card(1, "funnel", "Reads → PSI", "one score per cell")
    c.text(x + pad, Y + 172, "Reads per cell", 18, 600)
    h = DATA["reads_hist"]
    lo, hi = h["edges"][0], h["edges"][-1]
    span = CW - 2 * pad
    sx = lambda v: x + pad + (v - lo) / (hi - lo) * span
    base, hgt, mx = Y + 364, 130, max(h["counts"])
    for i, n in enumerate(h["counts"]):
        c.rect(sx(h["edges"][i]) + 0.6, base - n / mx * hgt,
               sx(h["edges"][i + 1]) - sx(h["edges"][i]) - 1.2, n / mx * hgt, DATA_HI)
    c.line(x + pad, base, x + CW - pad, base, INK, 2)
    for v, lab in [(1, "10"), (2, "100"), (3, "1,000")]:
        c.line(sx(v), base, sx(v), base + 6, INK, 2)
        c.text(sx(v), base + 26, lab, 18, 500, INK2, "middle")
    c.line(sx(1), Y + 218, sx(1), base, DANGER, 3.5)
    c.text(x + pad, Y + 212, "QC: ≥ 10 reads", 18, 700, DANGER)
    c.rect(x + 10, Y + 404, CW - 20, 76, PAPER, RULE, 1.5, 8)
    c.text(x + CW / 2, Y + 434, "PSI = mean bin,", 20, 700, INK, "middle")
    c.text(x + CW / 2, Y + 462, "weighted by reads", 20, 700, INK, "middle")
    facts(x, f"Median {h['median']:.0f} reads", "No PSI threshold")

    # 3 - the label: one delta PSI per mutation cell
    x = card(2, "grid", "Label: ΔPSI", "per mutation cell")
    c.text(x + pad, Y + 172, "28 × 20 cells", 18, 600)
    cw_, ch_ = span / 20, 7.9
    heat_map(c, x + pad, Y + 184, cw_, ch_, 9, 2.8)
    colour_bar(c, x + pad, Y + 416, span, 13, Y + 456)
    facts(x, "ΔPSI = mut − WT", f"{MUT} cell: +{CELL['dpsi_mean']:.2f}")

    # 4 - protein groups and the five outer folds
    x = card(3, "groups", "Group split", f"{N('nVthreeNGroups')} protein groups")
    c.text(x + pad, Y + 172, "PSI of WT peptide", 18, 600)
    h = DATA["psi_wt_hist"]
    lo, hi = h["edges"][0], h["edges"][-1]
    sx = lambda v: x + pad + (v - lo) / (hi - lo) * span
    base, hgt, mx = Y + 336, 112, max(h["counts"])
    for i, n in enumerate(h["counts"]):
        mid = (h["edges"][i] + h["edges"][i + 1]) / 2
        c.rect(sx(h["edges"][i]) + 0.6, base - n / mx * hgt,
               sx(h["edges"][i + 1]) - sx(h["edges"][i]) - 1.2, n / mx * hgt, DATA_MID if mid < 4 else DATA_HI)
    c.line(x + pad, base, x + CW - pad, base, INK, 2)
    for v in (2, 3, 4, 5, 6):
        c.text(sx(v), base + 24, str(v), 18, 500, INK2, "middle")
    c.line(sx(4), Y + 206, sx(4), base, INK, 2.5, "5,4")
    c.rect(x + pad, Y + 376, 15, 15, DATA_MID, None, 1, 3)
    c.text(x + pad + 21, Y + 389, "arm B: ≤ 4", 18, 600)
    c.text(x + CW - pad, Y + 389, "D: all", 18, 600, INK, "end")
    c.text(x + pad, Y + 424, "5 outer folds", 18, 600)
    fw = (span - 4 * 6) / 5
    for i, fold in enumerate(DATA["folds"]):
        fx = x + pad + i * (fw + 6)
        c.rect(fx, Y + 436, fw, 34, DATA_HI if i == 0 else PAPER, DATA_HI, 2, 5)
        c.text(fx + fw / 2, Y + 459, str(fold["peptides"]), 18, 700, PAPER if i == 0 else INK, "middle")
    facts(x, "Group → one fold", "Shared by all")

    # the two sets
    rx, rw = 998, 274

    def set_card(y, kind, icon, icon_col, title, peptides, cells, note, slabs, step):
        c.card(rx, y, rw, 272, kind)
        c.icon_tile(rx + pad, y + pad, icon, icon_col)
        c.slab_stack(rx + 214, y + 82, slabs, kind == "held", 56, 34, step)
        c.text(rx + pad, y + 118, title, 28, 700)
        c.text(rx + pad, y + 172, peptides, 36, 700)
        c.text(rx + pad, y + 200, "peptides", 19, 500, INK2)
        c.text(rx + pad, y + 232, cells, 19, 600)
        c.text(rx + pad, y + 262, note, 18, 500, INK2)

    set_card(Y, "held", "lock", HELD, "Held-out T", N("nTPeptides"),
             f"{N('nTCells')} cells", "scored once, at the end", 4, 6)
    set_card(320, "dev", "code", INFO, "Development W", N("nVthreeNPeptides"),
             f"{N('nVthreeNCells')} cells", "no group shared with T", 10, 5)

    for i in range(3):
        c.arrow([(xs[i] + CW, 318), (xs[i + 1], 318)])
    c.arrow([(xs[3] + CW, 144), (rx, 144)])
    c.arrow([(xs[3] + CW, 456), (rx, 456)])
    c.legend(8, 630, ["data", "dev", "held"])
    return c.write()


# ==================================================================== B. nested development
def diagram_b() -> Canvas:
    c = Canvas("training-b-visual", "B. Nested development on W",
               "Three panels: the nested split of seeds and outer folds, the forward pass of ESM-2 35M "
               "with LoRA adapters, and the recipe families with their validation curves, all feeding "
               "one out-of-fold prediction per cell of W.", 1280, 672)
    sp, par, logs = DATA["inner_split_seed17_fold0"], DATA["params"], DATA["logs"]
    ZY, ZH = 8, 520

    def panel(x, w, n, title, icon):
        c.card(x, ZY, w, ZH, "plain")
        c.badge(x + 34, ZY + 32, n)
        c.text(x + 62, ZY + 41, title, 25, 700)
        c.icon(icon, x + w - 50, ZY + 16, 30, INK2)

    # ---------------------------------------------------------------- 1 splits
    panel(8, 364, 1, "Nested splits", "grid")
    x, span = 28, 324
    c.text(x, 86, "3 seeds × 5 outer folds", 20, 700)
    for j in range(5):
        c.text(78 + j * 54 + 24, 108, f"k{j + 1}", 18, 600, INK2, "middle")
    for i, seed in enumerate((17, 29, 43)):
        c.text(x, 137 + i * 34, f"s{seed}", 18, 600, INK2)
        for j in range(5):
            first = i == 0 and j == 0
            c.rect(78 + j * 54, 116 + i * 34, 48, 28, INFO if first else INFO_T, INFO, 2 if first else 1, 5)

    c.text(x, 246, "Inside one run", 20, 700)
    total, bx = sum(sp["cells"].values()), x
    for name, key, fill, ink in [("train", "train", DATA_HI, PAPER), ("val", "validation", DATA_MID, INK),
                                 ("test", "test", PAPER, INK)]:
        w = span * sp["cells"][key] / total
        c.rect(bx, 258, w - 2, 36, fill, INK if key == "test" else DATA_HI, 3 if key == "test" else 1.5, 4)
        c.text(bx + (w - 2) / 2, 282, name, 19, 700, ink, "middle")
        bx += w
    cells = sp["cells"]
    c.text(x, 320, f"{cells['train']:,} · {cells['validation']:,} · {cells['test']:,} cells", 18, 500, INK2)

    c.text(x, 354, "Training cells by arm", 20, 700)
    wide = span * cells["train"] / total
    for yy, w, lab, n, fill in [(366, wide, "D: all", sp["train_cells_arm_D"], DATA_HI),
                                (402, wide * sp["train_cells_arm_B"] / sp["train_cells_arm_D"],
                                 "B: PSI ≤ 4", sp["train_cells_arm_B"], DATA_MID)]:
        c.rect(x, yy, w, 28, fill, None, 1, 4)
        c.text(x + 10, yy + 20, lab, 18, 700, PAPER if fill == DATA_HI else INK)
        c.text(x + w + 10, yy + 20, f"{n:,}", 18, 600)
    c.text(x, 456, "val and test keep the full range", 18, 500, INK2)
    c.line(x, 474, x + span, 474, RULE, 1.5)
    c.icon("refresh", x, 486, 26, INFO)
    c.text(x + 36, 506, "Refit, then score fold k", 20, 700)
    for j in range(5):
        c.rect(x + j * 66, 518, 60, 26, DATA_HI, None, 1, 5)
        c.text(x + j * 66 + 30, 537, str(j + 1), 18, 700, PAPER, "middle")

    # ---------------------------------------------------------------- 2 forward pass
    panel(396, 484, 2, "One cell through LoRA", "layers")
    x = 416
    wt, mut = mutant_tile()
    p = CELL["position"] - 1
    step = 388 / 28
    c.text(x + 56 + p * step + 6, 76, f"{CELL['wt']}{CELL['position']} → {CELL['mut']}", 19, 700, ACCENT, "middle")
    for row, (lab, seq) in enumerate([("WT", wt), ("mut", mut)]):
        top = 84 + row * 30
        c.text(x, top + 18, lab, 18, 700)
        for i, ch in enumerate(seq):
            hit = i == p
            c.rect(x + 56 + i * step, top, 12, 24, ACCENT if (hit and row) else residue_fill(ch),
                   ACCENT if hit else None, 2.5, 2)
    c.text(x, 164, "Sequence only, never the measured PSI", 18, 500, INK2)
    ox, bottom = 480, 408
    for k in range(12):
        oy = bottom - k * 14
        c.iso(ox, oy, 110, 60, 10, "#f6f7f9", "#dde1e9", "#c9cfda", INK, 1)
        for frac in (0.3, 0.7):
            c.circle(ox + 0.866 * 110 * frac, oy - 0.5 * 110 * frac - 5, 3.6, ACCENT)
    tx = 600
    c.text(tx, 248, "ESM-2 35M", 28, 700)
    c.text(tx, 278, "12 layers, frozen", 19, 500, INK2)
    c.circle(tx + 7, 311, 7, ACCENT)
    c.text(tx + 24, 318, "LoRA on query, value", 21, 700, ACCENT)
    c.text(tx, 346, f"rank {N('nTAdapterRank')}, alpha {N('nTAdapterAlpha')}", 19, 500, INK2)
    c.text(tx, 374, f"{par['trainable']:,} weights trained", 19, 500, INK2)
    c.text(tx, 402, f"{par['trainable_pct_of_encoder']}% of the encoder", 19, 700, ACCENT)
    for bx_, bw_, head, sub, kind in [(416, 150, "mut − WT", "site + mean", "dev"),
                                      (582, 160, "Small head", "1020→64→1", "weights"),
                                      (758, 102, "ΔPSI", "score", "dev")]:
        c.card(bx_, 440, bw_, 68, kind)
        c.text(bx_ + bw_ / 2, 470, head, 20, 700, INK, "middle")
        c.text(bx_ + bw_ / 2, 496, sub, 18, 500, INK2, "middle")
    c.arrow([(480, 410), (480, 440)])
    c.arrow([(566, 474), (582, 474)])
    c.arrow([(742, 474), (758, 474)])

    # ---------------------------------------------------------------- 3 recipes
    panel(904, 368, 3, "Recipes compared", "curve")
    x, span = 924, 328
    c.icon("snow", x, 70, 26, INFO)
    c.text(x + 36, 90, "9 frozen pLMs + ridge", 20, 700)
    for k, row in enumerate(["ESM-2 8M · 35M · 150M · 650M", "ESM-1b · ESM-1v · ESM C 300M",
                             "ProtT5 encoder · Ankh base"]):
        c.rect(x, 104 + k * 36, span, 30, INFO_T, INFO, 1, 5)
        c.text(x + span / 2, 125 + k * 36, row, 18, 600, INK, "middle")
    c.line(x, 230, x + span, 230, RULE, 1.5)
    c.text(x, 262, "Frozen vs LoRA, same head", 20, 700)
    c.text(x, 288, "Validation error by epoch", 18, 500, INK2)
    px, py, pw, ph = x + 52, 300, span - 52, 140
    lo, hi = 0.230, 0.285
    sx = lambda e: px + 8 + (e - 1) / 5 * (pw - 20)
    sy = lambda v: py + ph - (v - lo) / (hi - lo) * ph
    for v in (0.24, 0.26, 0.28):
        c.line(px, sy(v), px + pw, sy(v), "#dde1e9", 1.5)
        c.text(px - 10, sy(v) + 6, f"{v:.2f}", 18, 500, INK2, "end")
    c.line(px, py + ph, px + pw, py + ph, INK, 2)
    for e in range(1, 7):
        c.text(sx(e), py + ph + 26, str(e), 18, 500, INK2, "middle")
    for key, col, name, dy in [("frozen_D_17_0", INFO, "frozen", -16), ("lora_D_17_0", ACCENT, "LoRA", 30)]:
        series = [e["validation_mse"] for e in logs[key]["epochs"] if e["validation_mse"] > 0]
        pts = [(sx(i + 1), sy(v)) for i, v in enumerate(series)]
        c.pline(pts, col, 3.5)
        best = min(range(len(series)), key=series.__getitem__)
        for i, (a, b) in enumerate(pts):
            c.circle(a, b, 7 if i == best else 3.5, col if i == best else PAPER, col, 2)
        c.text(pts[3][0], pts[3][1] + dy, name, 20, 700, col, "middle")
    c.text(x, 492, "Epochs 1 to 6; big dot = chosen", 18, 500, INK2)
    c.text(x, 518, "One of the 15 runs per recipe", 18, 500, INK2)

    # ---------------------------------------------------------------- out-of-fold strip
    c.card(8, 556, 1264, 108, "dev")
    c.icon_tile(28, 578, "bars", INFO)
    c.text(100, 600, f"{N('nVthreeNCells')} out-of-fold predictions", 26, 700)
    c.text(100, 634, "mean of 3 seeds · peptide-macro MAE · AUROC · protein-group bootstrap",
           19, 500, INK2)
    c.arrow([(372, 268), (396, 268)])
    c.arrow([(880, 268), (904, 268)])
    c.arrow([(640, 528), (640, 556)])
    return c.write()


# ==================================================================== C. final training
def diagram_c() -> Canvas:
    c = Canvas("training-c-visual", "C. Final training, once, on all of W",
               "Six steps in order: lock the protocol, refit on all of W, average the three seeds, "
               "calibrate three classes, freeze the final model, and score the held-out source T once.",
               1280, 648)
    mc, mix, logs = DATA["model_card"], DATA["class_mix"], DATA["logs"]
    CW, CHH, pad = 408, 300, 20
    cols, rows = [8, 436, 864], [8, 340]

    def card(col, row, n, title, icon, kind, strong, plain):
        x, y = cols[col], rows[row]
        c.card(x, y, CW, CHH, kind)
        c.badge(x + 34, y + 32, n, ACCENT if kind == "focal" else INK)
        c.text(x + 62, y + 41, title, 25, 700)
        c.icon(icon, x + CW - 50, y + 16, 30, ACCENT if kind == "focal" else INK2)
        c.text(x + pad, y + 252, strong, 19, 700)
        c.text(x + pad, y + 280, plain, 19, 500, INK2)
        return x, y

    # 1 - the protocol is written down and hashed before anything is scored on T
    x, y = card(0, 0, 1, "Lock the protocol", "lock", "focal",
                "Fixed before any LoRA score on T", "arm D chosen before any T result")
    c.doc(x + 28, y + 78, 90, 122, ACCENT, 4)
    c.rect(x + 76, y + 152, 56, 48, ACCENT, PAPER, 3, 8)
    c.icon("lock", x + 84, y + 158, 40, PAPER, 2.8)
    for k, lab in enumerate(["recipes", "endpoint", "2 contrasts", "intervals"]):
        bx, by = x + 148 + (k % 2) * 124, y + 82 + (k // 2) * 52
        c.rect(bx, by, 112, 40, PAPER, ACCENT, 2, 6)
        c.text(bx + 56, by + 27, lab, 18, 700, INK, "middle")

    # 2 - the refit itself, drawn from the three refit logs
    x, y = card(1, 0, 2, "Refit on all of W", "refresh", "weights",
                "LoRA-D and frozen-D, 3 seeds each", "epochs fixed in advance, no validation")
    px, py, pw, ph = x + 56, y + 94, 320, 86
    c.text(x + pad, y + 84, "LoRA-D loss per batch, 2 epochs", 18, 500, INK2)
    for seed, col in [(43, BORDER), (29, INFO), (17, ACCENT)]:
        seen = {(t["epoch"], t["batch"]): t for t in logs[f"refit_lora_D_{seed}"]["trace"] if t["phase"] == "refit"}
        pts = [(px + ((ep - 1) + t["batch"] / t["batches"]) / 2 * pw, py + ph - min(t["loss"], 0.6) / 0.6 * ph)
               for (ep, _), t in sorted(seen.items())]
        if pts:
            c.pline(pts, col, 1.8)
    c.line(px, py, px, py + ph, INK, 2)
    c.line(px, py + ph, px + pw, py + ph, INK, 2)
    c.line(px + pw / 2, py, px + pw / 2, py + ph, BORDER, 1.5, "4,4")
    for k, lab in enumerate(["0", "1", "2"]):
        c.text(px + k * pw / 2, py + ph + 22, lab, 18, 500, INK2, "middle")
    for k, (seed, col) in enumerate([(17, ACCENT), (29, INFO), (43, BORDER)]):
        c.rect(x + pad + k * 110, y + 214, 15, 15, col, None, 1, 3)
        c.text(x + pad + 21 + k * 110, y + 227, f"seed {seed}", 18, 600, INK2)

    # 3 - three checkpoints averaged into one score
    x, y = card(2, 0, 3, "Average the seeds", "merge", "weights",
                "Mean of the 3 raw ΔPSI scores",
                f"{mc['models'][0]['bytes'] / 1048576:.2f} MiB per checkpoint")
    for k, model in enumerate(mc["models"]):
        dx = x + 28 + k * 82
        c.doc(dx, y + 86, 58, 78, INK, 3)
        c.text(dx + 29, y + 190, str(model["seed"]), 19, 700, INK, "middle")
    c.text(x + 28, y + 216, "seeds, trained apart", 18, 500, INK2)
    c.arrow([(x + 256, y + 124), (x + 284, y + 124)])
    c.circle(x + 330, y + 124, 42, INFO_T, INFO, 2.5)
    c.text(x + 330, y + 131, "mean", 20, 700, INK, "middle")

    # 4 - the calibrator, with the class mix it is fitted on
    x, y = card(2, 1, 4, "Calibrate 3 classes", "sliders", "dev",
                "Multinomial logistic regression", "fit on W out-of-fold scores only")
    c.text(x + pad, y + 92, f"The {mix['n']:,} W cells by class", 19, 600)
    bx = x + pad
    for key, col in [("neg", shade(-2)), ("neutral", RULE), ("pos", shade(2))]:
        w = max(7.0, 368 * mix[key] / mix["n"])
        c.rect(bx, y + 106, w, 40, col, INK, 1, 3)
        bx += w
    for lab, key, col, anchor, tx in [("ΔPSI ≤ −1", "neg", shade(-2), "start", x + pad),
                                      ("between", "neutral", INK, "middle", x + CW / 2),
                                      ("≥ +1", "pos", shade(2), "end", x + CW - pad)]:
        c.text(tx, y + 176, lab, 20, 700, col, anchor)
        c.text(tx, y + 204, f"{mix[key]:,}", 19, 500, INK2, anchor)

    # 5 - what the final model is
    x, y = card(1, 1, 5, "Final model", "shield", "focal",
                f"{N('nTModelCount')} LoRA-D checkpoints + calibrator", "model card: IDs, hashes, revision")
    c.doc(x + 30, y + 80, 96, 124, ACCENT, 5)
    c.circle(x + 126, y + 190, 26, ACCENT, PAPER, 3)
    c.icon("check", x + 110, y + 174, 32, PAPER, 3.6)
    for k, lab in enumerate(["ΔPSI estimate", "3 class probabilities", "reload parity: pass"]):
        c.rect(x + 180, y + 84 + k * 48, 200, 40, PAPER, ACCENT if k < 2 else INFO, 2, 6)
        c.text(x + 280, y + 111 + k * 48, lab, 18, 700, INK, "middle")

    # 6 - T is scored once, against two contrasts written down in step 1
    x, y = card(0, 1, 6, "Score T once", "target", "held",
                f"{N('nTPeptides')} peptides, evaluation only", "T was examined in earlier work")
    c.slab_stack(x + 132, y + 208, 7, True, 76, 46, 7)
    c.rect(x + 28, y + 84, 52, 52, PAPER, HELD, 2, 8)
    c.icon("lock", x + 38, y + 94, 32, INK, 2.4)
    for k, lab in enumerate(["vs frozen-D", "vs ridge W5-D"]):
        c.rect(x + 200, y + 92 + k * 54, 188, 42, PAPER, INK, 2, 6)
        c.text(x + 294, y + 120 + k * 54, lab, 18, 700, INK, "middle")

    c.arrow([(cols[0] + CW, 158), (cols[1], 158)])
    c.arrow([(cols[1] + CW, 158), (cols[2], 158)])
    c.arrow([(cols[2] + CW / 2, rows[0] + CHH), (cols[2] + CW / 2, rows[1])])
    c.arrow([(cols[2], 490), (cols[1] + CW, 490)])
    c.arrow([(cols[1], 490), (cols[0] + CW, 490)], dashed=True)
    return c.write()


# ==================================================================== overview
def diagram_overview() -> Canvas:
    c = Canvas("training-overview-visual", "Training pipeline, a to c",
               "Part a turns the public assay into the development set W and the held-out source T; "
               "part b is the nested development on W; part c trains once on all of W and then scores "
               "T a single time.", 1280, 700)
    sp = DATA["inner_split_seed17_fold0"]

    def section(x, letter, title):
        c.circle(x + 16, 26, 16, INK)
        c.text(x + 16, 32.5, letter, 19, 700, PAPER, "middle")
        c.text(x + 42, 34, title, 23, 700)

    def row(x, y, w, h, kind, title, sub, art):
        c.card(x, y, w, h, kind)
        art(x + 12, y + (h - 64) / 2)
        c.text(x + 84, y + h / 2 - 4, title, 21, 700)
        c.text(x + 84, y + h / 2 + 22, sub, 18, 500, INK2)

    def tile(name, colour=INK, fill=PAPER):
        def art(ax, ay):
            c.rect(ax, ay + 4, 56, 56, fill, RULE, 1.5, 10)
            c.icon(name, ax + 10, ay + 14, 36, colour, 2.4)
        return art

    # ------------------------------------------------------------------ a
    section(8, "a", "Data")

    def art_bins(ax, ay):
        c.rect(ax, ay + 4, 56, 56, PAPER, RULE, 1.5, 10)
        for i, v in enumerate(CELL["bins"]["sat_a"]):
            height = max(2.5, v / 62 * 40)
            c.rect(ax + 7 + i * 7.5, ay + 50 - height, 6, height, DATA_HI)
        c.line(ax + 6, ay + 50.5, ax + 50, ay + 50.5, INK, 1.5)

    def art_reads(ax, ay):
        counts = DATA["reads_hist"]["counts"]
        c.rect(ax, ay + 4, 56, 56, PAPER, RULE, 1.5, 10)
        for i, n in enumerate(counts[:-1]):
            c.rect(ax + 9 + i * 2.3, ay + 50 - n / max(counts) * 38, 2, n / max(counts) * 38, DATA_HI)
        c.line(ax + 7.5, ay + 12, ax + 7.5, ay + 50, DANGER, 2.5)
        c.line(ax + 6, ay + 50.5, ax + 50, ay + 50.5, INK, 1.5)

    def art_heat(ax, ay):
        heat_map(c, ax + 2, ay + 6, 2.6, 1.93, 4, 1.6)

    def art_groups(ax, ay):
        c.rect(ax, ay + 4, 56, 56, PAPER, RULE, 1.5, 10)
        for cx, cy, col, dots in [(18, 21, INFO, [(-5, -3), (4, -4), (0, 5)]), (40, 22, ACCENT, [(-4, 3), (4, -2)]),
                                  (27, 44, BORDER, [(-7, 0), (1, -4), (7, 4), (-1, 5)])]:
            c.circle(ax + cx, ay + cy + 4, 11, "none", col, 1.5)
            for dx, dy in dots:
                c.circle(ax + cx + dx, ay + cy + dy + 4, 2.8, col)

    steps_a = [("GPS assay", "Zhang et al. 2023", art_bins), ("Reads → PSI", "QC: ≥ 10 reads", art_reads),
               ("Label: ΔPSI", "mutant − WT", art_heat),
               ("Group split", f"{N('nVthreeNGroups')} groups, 5 folds", art_groups)]
    for i, (title, sub, art) in enumerate(steps_a):
        row(8, 56 + i * 96, 344, 76, "data", title, sub, art)
    for i in range(3):
        c.arrow([(180, 132 + i * 96), (180, 152 + i * 96)])

    def set_card(x, letter, label, kind, icon, colour, peptides, cells):
        c.card(x, 452, 168, 150, kind)
        c.rect(x + 110, 462, 44, 44, PAPER, RULE, 1.5, 8)
        c.icon(icon, x + 118, 470, 28, colour, 2.2)
        c.text(x + 16, 506, letter, 40, 700)
        c.text(x + 16, 538, label, 19, 600)
        c.text(x + 16, 566, f"{peptides} peptides", 18, 500, INK2)
        c.text(x + 16, 592, f"{cells} cells", 18, 500, INK2)

    set_card(8, "T", "held out", "held", "lock", HELD, N("nTPeptides"), N("nTCells"))
    set_card(184, "W", "development", "dev", "layers", INFO, N("nVthreeNPeptides"), N("nVthreeNCells"))
    c.arrow([(120, 420), (120, 436), (92, 436), (92, 452)])
    c.arrow([(240, 420), (240, 436), (268, 436), (268, 452)])

    # ------------------------------------------------------------------ b
    section(376, "b", "Nested development on W")
    bx, bw, inner = 376, 500, 460
    c.card(bx, 56, bw, 80, "plain")
    wt, mut = mutant_tile()
    p = CELL["position"] - 1
    for r, seq in enumerate((wt, mut)):
        for i, ch in enumerate(seq):
            c.rect(bx + 16 + i * 8.6, 74 + r * 24, 7.2, 19,
                   ACCENT if (i == p and r) else residue_fill(ch), ACCENT if i == p else None, 1.8, 1)
    c.text(bx + 272, 90, "One mutation cell", 21, 700)
    c.text(bx + 272, 116, "sequence → ΔPSI", 18, 500, INK2)

    c.rect(bx, 160, bw, 348, "#fafbfd", INK2, 1.5, 12, "7,6", back=True)
    x = bx + 20
    c.text(x, 190, "Repeat for 3 seeds × 5 outer folds", 20, 700)
    for j in range(5):
        last = j == 4
        c.rect(x + j * 93, 202, 88, 30, PAPER if last else INFO_T, ACCENT if last else INFO, 2.5 if last else 1.2, 5)
        c.text(x + j * 93 + 44, 223, "test" if last else "train", 18, 700, INK, "middle")
    cells = sp["cells"]
    train_w = 367 * cells["train"] / (cells["train"] + cells["validation"])
    c.rect(x, 244, train_w, 30, INFO, None, 1, 5)
    c.text(x + train_w / 2, 265, "inner train", 18, 700, PAPER, "middle")
    c.rect(x + train_w + 3, 244, 367 - train_w - 3, 30, DATA_MID, None, 1, 5)
    c.text(x + train_w + 3 + (367 - train_w) / 2, 265, "val", 18, 700, INK, "middle")
    c.text(x, 302, "Arm B: WT PSI ≤ 4   ·   Arm D: all of W", 19, 600, INK2)
    for rx_, title, sub, art in [(x, "Ridge", "9 frozen pLMs", tile("snow", INFO)), (x + 238, "ESM-2 35M", "frozen vs LoRA", None)]:
        c.card(rx_, 316, 222, 104, "dev" if art else "weights")
        c.text(rx_ + 84, 362, title, 21, 700)
        c.text(rx_ + 84, 388, sub, 18, 500, INK2)
        if art:
            art(rx_ + 12, 336)
        else:
            for k in range(7):
                oy = 398 - k * 8
                c.iso(rx_ + 40, oy, 46, 28, 5.5, "#f6f7f9", "#dde1e9", "#c9cfda", INK, 1)
                c.circle(rx_ + 40 + 0.866 * 23, oy - 0.5 * 23 - 2.8, 2.6, ACCENT)
    c.card(x, 440, inner, 52, "plain")
    c.icon("refresh", x + 78, 452, 28, INFO)
    c.text(x + 118, 473, "Refit, then score the held-out fold", 20, 700)
    c.arrow([(bx + bw / 2, 136), (bx + bw / 2, 160)])
    c.arrow([(x + 111, 420), (x + 111, 440)])
    c.arrow([(x + 349, 420), (x + 349, 440)])

    row(bx, 532, bw, 80, "dev", f"{N('nVthreeNCells')} predictions", "out of fold, mean of 3 seeds", tile("bars", INFO))
    c.arrow([(bx + bw / 2, 508), (bx + bw / 2, 532)])

    # ------------------------------------------------------------------ c
    section(900, "c", "Final training, once")
    steps_c = [("focal", "Protocol locked", "before any T score", tile("lock", ACCENT)),
               ("weights", "Refit on all of W", "LoRA-D, 3 seeds", tile("refresh")),
               ("weights", "Seed ensemble", "mean ΔPSI score", tile("merge")),
               ("dev", "Calibrate 3 classes", "W out-of-fold only", tile("sliders", INFO)),
               ("focal", "Final model", "ΔPSI + probabilities", tile("shield", ACCENT)),
               ("held", "Score T once", "evaluation only", tile("target", HELD))]
    for i, (kind, title, sub, art) in enumerate(steps_c):
        row(900, 56 + i * 92, 368, 76, kind, title, sub, art)
    for i in range(5):
        c.arrow([(1084, 132 + i * 92), (1084, 148 + i * 92)])

    # ------------------------------------------------------------------ across the parts
    c.arrow([(352, 527), (364, 527), (364, 96), (376, 96)])
    c.arrow([(876, 334), (888, 334), (888, 186), (900, 186)])
    c.arrow([(876, 572), (888, 572), (888, 370), (900, 370)])
    c.arrow([(92, 602), (92, 644), (1084, 644), (1084, 592)], dashed=True)
    c.legend(376, 678, ["data", "dev", "weights", "focal", "held"])
    return c.write()


BUILDERS = {"overview": diagram_overview, "a": diagram_a, "b": diagram_b, "c": diagram_c}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("which", nargs="*", default=sorted(BUILDERS), help="which diagrams to build")
    ap.add_argument("--png", action="store_true", help="also rasterise and check with Node Playwright")
    args = ap.parse_args()
    made = [BUILDERS[w]() for w in args.which]
    print("wrote", ", ".join(d.slug for d in made))
    if args.png:
        subprocess.run(["node", str(HERE / "render_diagram.js"), *(d.slug for d in made)],
                       cwd=ROOT, check=True)
