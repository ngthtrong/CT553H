#!/usr/bin/env python3
"""New overview of the training pipeline: one rail read left to right, with T on a second rail.

An alternative to the three-column overview in build_training_lanes.py. Same kit, same colours,
same scientific limits; the difference is the reading order. The W pipeline is a single horizontal
rail with seven numbered stops, and the held-out source T branches off it once and runs underneath,
touching the rail again only at the final stop.

Numbers are read, never typed: build_training_lanes.py already loads training-figure-data.json,
the refit model card and the thesis macros, so this module imports them from it. Reads only.

    .venv/bin/python -I presentation/build_training_overview_rail.py
    node presentation/render_diagram.js training-overview-rail

Writes presentation/assets/slides/training-overview-rail.{svg,html}.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


K = _load("lane_kit")
L = _load("build_training_lanes")

# Stops 5-7 (nested CV, lock-and-refit, final model) and their shared band headers sit this far
# further right than the original 2000 px canvas, so the "nested CV" box clears the protein-group
# clusters of stop 4: at SHIFT=0 the box's left edge (960) cut into the clusters (reaching 974) and
# the five-fold rects (reaching 965). K.W is widened to match, kept on this module's own lane_kit
# instance only (build_training_lanes.py loads a separate instance), so no other figure is affected.
SHIFT = 120
K.W = 2000 + SHIFT + 40

Fig, badge, arrow = K.Fig, K.badge, K.arrow
INK, MUTED, LINE, FILL2, DARK, WHITE = K.INK, K.MUTED, K.LINE, K.FILL2, K.DARK, K.WHITE
ACCENT, HELD, HELD_DARK, EDGE = K.ACCENT, K.HELD, K.HELD_DARK, "#9aa1ab"
OUT = HERE / "assets" / "slides"

# -------------------------------------------------------------------------------------- geometry
RAIL_Y = 698            # the W rail
TITLE_Y, SUB_Y = 606, 648
T_RAIL_Y = 850
BRANCH_X = 890          # where T leaves the W rail
STOPS = (140, 400, 660, 890, 1180 + SHIFT, 1570 + SHIFT, 1860 + SHIFT)
BANDS = ((40, 920, "a", "Data"), (940 + SHIFT, 1420 + SHIFT, "b", "Development on W"),
         (1440 + SHIFT, 1960 + SHIFT, "c", "Final training"))


def stop_label(f, cx, title, sub, sub_color=MUTED):
    f.text(cx, TITLE_Y, title, 34, True, INK, "middle")
    f.text(cx, SUB_Y, sub, 28, False, sub_color, "middle")


def build() -> Fig:
    f = Fig("training-overview-rail", "Training pipeline: one rail for W, a second for held-out T")

    # ----------------------------------------------------------------------------- stage headers
    with f.group("stages"):
        for x0, x1, letter, title in BANDS:
            badge(f, x0 + 26, 62, letter, INK, 26)
            f.text(x0 + 66, 76, title, 40, True)
            f.line(x0, 116, x1, 116, LINE, 3)

    # ------------------------------------------------------------------------------ 1 · GPS assay
    with f.group("stop-1"):
        K.embed(f, "cell", 45, 170, 190)
        K.embed(f, "sorter", 40, 330, 200)
        stop_label(f, STOPS[0], "GPS assay", "Zhang et al. 2023")

    # --------------------------------------------------------------------------- 2 · reads to PSI
    with f.group("stop-2"):
        K.embed(f, "sequencer", 290, 190, 220)
        L.hbars(f, 312, 380, 176, 108, L.D["reads_hist"]["counts"], DARK, 1.2)
        f.line(306, 372, 306, 496, INK, 6)
        stop_label(f, STOPS[1], "Reads → PSI", "six sorted bins")

    # ----------------------------------------------------------------------------- 3 · ΔPSI label
    with f.group("stop-3"):
        for i in range(12):
            for j in range(10):
                f.rect(528 + i * 22, 260 + j * 22, 22, 22, L.heat_cell(i, j))
        L.ring(f, 528 + 4 * 22 + 11, 260 + 3 * 22 + 11, 15)
        stop_label(f, STOPS[2], "ΔPSI label", "mutant − WT")

    # -------------------------------------------------------------------------- 4 · protein groups
    with f.group("stop-4"):
        for k, (cx, cy) in enumerate(((848, 300), (932, 300), (890, 382))):
            K.cluster(f, cx, cy, 42, k * 1.3)
        for k in range(5):
            f.rect(815, 432 + k * 24, 150, 18, WHITE, DARK, 2.4, 5)
        stop_label(f, STOPS[3], "Protein groups", "MMseqs2 · 5 folds")

    # ------------------------------------------------------------------------------ 5 · nested CV
    with f.group("stop-5"):
        f.rect(960 + SHIFT, 150, 440, 420, None, EDGE, 3, 30, "13 10")
        K.loop_icon(f, 996 + SHIFT, 196, 16, DARK, 4.4)
        f.text(1026 + SHIFT, 208, "3 seeds × 5 outer folds", 30, True)
        for i in range(5):
            x, test = 985 + SHIFT + i * 84, i == 4
            f.rect(x, 236, 74, 42, WHITE if test else FILL2, INK if test else None, 4, 11)
            f.text(x + 37, 266, "test" if test else "train", 24, test, INK, "middle")
        f.rect(985 + SHIFT, 292, 280, 42, DARK, rx=11)
        f.text(1125 + SHIFT, 322, "inner train", 24, True, WHITE, "middle")
        f.rect(1273 + SHIFT, 292, 122, 42, LINE, rx=11)
        f.text(1334 + SHIFT, 322, "val", 24, True, INK, "middle")
        f.text(1180 + SHIFT, 368, "train on: B, WT PSI ≤ 4 · D, all", 26, False, INK, "middle")
        for i in range(6):
            K.layers(f, 995 + SHIFT + (i % 3) * 52, 392 + (i // 3) * 48, 44, 3, 8, d=7)
        K.snowflake(f, 1175 + SHIFT, 420, 24, DARK, 3.6)
        K.layers(f, 1225 + SHIFT, 390, 110, 8, 11, dots=True, d=17)
        f.text(1058 + SHIFT, 520, "Ridge", 28, True, INK, "middle")
        f.text(1058 + SHIFT, 552, "9 frozen pLMs", 24, False, MUTED, "middle")
        f.text(1288 + SHIFT, 520, "ESM-2 35M", 28, True, INK, "middle")
        f.text(1288 + SHIFT, 552, "frozen / LoRA", 24, True, ACCENT, "middle")
        stop_label(f, STOPS[4], "Nested CV on W", f"{L.W_CELLS} out-of-fold")

    # ------------------------------------------------------------------------- 6 · lock and refit
    with f.group("stop-6"):
        K.padlock(f, 1532 + SHIFT, 200, 76, INK)
        K.layers(f, 1500 + SHIFT, 360, 140, 6, 18, dots=True, d=22)
        stop_label(f, STOPS[5], "Lock and refit", "locked first · all of W")

    # ---------------------------------------------------------------------------- 7 · final model
    with f.group("stop-7"):
        for k in range(3):
            K.doc(f, 1816 + SHIFT + k * 20, 196 + k * 10, 56, 76, ACCENT, 3, 2.6)
        K.shield(f, 1860 + SHIFT, 420, 62, INK)
        stop_label(f, STOPS[6], "Final model", "calibrated on W OOF")

    # -------------------------------------------------------------------------------- the W rail
    with f.group("rail"):
        f.line(100, RAIL_Y, STOPS[0], RAIL_Y, INK, 6)
        for a, b in zip(STOPS, STOPS[1:]):
            arrow(f, [(a + 32, RAIL_Y), (b - 32, RAIL_Y)], INK, 6, head=18)
        for i, x in enumerate(STOPS):
            badge(f, x, RAIL_Y, i + 1, INK, 26)
        f.text(930, 752, f"W · {L.W_PEP} peptides · {L.W_CELLS} cells", 28, True)

    # -------------------------------------------------------------------------------- the T rail
    with f.group("t-rail"):
        arrow(f, [(BRANCH_X, RAIL_Y + 30), (BRANCH_X, T_RAIL_Y), (1818 + SHIFT, T_RAIL_Y)], HELD, 5, "13 10", 18)
        K.padlock(f, 902, 784, 38, HELD)
        f.text(950, 822, "T · held out", 34, True, HELD_DARK)
        f.text(902, 886, f"{L.T_PEP} peptides · {L.T_CELLS} cells", 28)
        f.text(1545 + SHIFT, 810, "never fits, selects or calibrates", 28, True, HELD_DARK, "middle")
        f.text(1545 + SHIFT, 890, "examined before: post-hoc transfer", 28, True, HELD_DARK, "middle")
        arrow(f, [(1860 + SHIFT, RAIL_Y + 30), (1860 + SHIFT, T_RAIL_Y - 38)], HELD, 5, "8 7", 16)
        K.target(f, 1860 + SHIFT, T_RAIL_Y, 34, HELD)
        f.text(1860 + SHIFT, 928, "Score T once", 34, True, HELD_DARK, "middle")
        f.text(1860 + SHIFT, 966, "evaluation only", 28, False, MUTED, "middle")

    # ----------------------------------------------------------------------------------- legend
    with f.group("legend"):
        for x, color, label in ((54, ACCENT, "trained weights"), (330, INK, "locked / final"),
                                (585, HELD, "held-out T")):
            f.circle(x, 957, 10, color)
            f.text(x + 20, 966, label, 28, False, MUTED)

    return f


def main() -> int:
    fig = build()
    fig.save(OUT)
    issues = fig.problems()
    words = sum(len(t[4].split()) for t in fig.texts)
    size = (OUT / f"{fig.name}.svg").stat().st_size
    print(f"{fig.name}: {len(fig.texts)} labels, {words} words, {size / 1024:.0f} KiB, "
          f"{len(issues)} text problems")
    for line in issues:
        print("   ", line)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
