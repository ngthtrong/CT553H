#!/usr/bin/env python3
"""Illustrated versions of the three training-pipeline diagrams (zones A, B, C) for the defence slides.

Same content as build_training_zones.py, but each stage carries an illustration drawn from the real
data and logs: read bins of an example cell, the reads-per-cell distribution, the DeltaPSI heat map of
the example peptide, the PSI(WT) histogram of W with its folds, isometric blocks for W and T, the
ESM-2 35M encoder with its LoRA adapters, the nested split of one run, validation curves and loss
traces from the training logs, checkpoints, the class mix of the calibrator and the model card.

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_figdata.py
    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_illustrated.py

Writes presentation/assets/slides/training-{a-data,b-nested,c-final}-illustrated.html
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("zones", HERE / "build_training_zones.py")
Z = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Z)
Dia, N = Z.Dia, Z.N
PAPER, PAPER2, INK, MUTED, SOFT, ACCENT, LINK = Z.PAPER, Z.PAPER2, Z.INK, Z.MUTED, Z.SOFT, Z.ACCENT, Z.LINK
SANS, MONO, SERIF, NB = Z.SANS, Z.MONO, Z.SERIF, Z.NB
OUT = HERE / "assets" / "slides"
DATA = json.loads((OUT / "training-figure-data.json").read_text(encoding="utf-8"))
AA = DATA["example"]["aa_order"]

# ----------------------------------------------------------------------- drawing helpers


def R(D, x, y, w, h, fill="none", stroke=None, sw=1, rx=0, dash=None, op=None):
    s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"'
    if op is not None:
        s += f' fill-opacity="{op}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    if dash:
        s += f' stroke-dasharray="{dash}"'
    D.boxes.append(s + "/>")


def Ln(D, x1, y1, x2, y2, stroke=MUTED, sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    D.boxes.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def Pl(D, pts, stroke, sw=1.4, fill="none", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    D.boxes.append(f'<polyline points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}/>')


def Poly(D, pts, fill, stroke=INK, sw=0.8, op=None, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    D.boxes.append(f'<polygon points="{p}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}/>')


def Ci(D, cx, cy, r, fill="none", stroke=INK, sw=1):
    D.boxes.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def Tx(D, x, y, s, size=11, fam=MONO, fill=MUTED, weight=500, anchor="start", style=""):
    """Annotation text. Sizes below are the ones this file was first written with, when the sublabel
    was 11 px; they are scaled to the figure's own ramp (Dia.ts) and floored, so nothing stays tiny."""
    size = round(max(size, 10) * D.ts / 11.0, 1)
    D.boxes.append(D.t(round(x, 1), round(y, 1), s, size, fam, fill, weight, anchor, style))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def diverge(v, lim=2.0):
    """Signed delta PSI: the palette blue below zero, a warm brown above, near-white at zero."""
    t = max(-1.0, min(1.0, v / lim))
    neg, pos, mid = (0x2f, 0x56, 0x86), (0xb0, 0x60, 0x1a), (0xf4, 0xf4, 0xf3)
    c = lerp(mid, pos, t) if t >= 0 else lerp(mid, neg, -t)
    return "#%02x%02x%02x" % c


def iso_box(D, ox, oy, a, b, h, top="#ffffff", left="#e6e6e6", right="#d0d0d0", stroke=INK, sw=0.8, dash=None, op=None):
    """Isometric box; (ox, oy) is the front-bottom corner. x axis runs right-up, y axis left-up."""
    ca, sa = 0.866, 0.5
    p0 = (ox, oy)
    p1 = (ox + ca * a, oy - sa * a)
    p2 = (ox - ca * b, oy - sa * b)
    p3 = (p1[0] - ca * b, p1[1] - sa * b)
    up = lambda p: (p[0], p[1] - h)
    Poly(D, [p0, p2, up(p2), up(p0)], left, stroke, sw, op, dash)
    Poly(D, [p0, p1, up(p1), up(p0)], right, stroke, sw, op, dash)
    Poly(D, [up(p0), up(p1), up(p3), up(p2)], top, stroke, sw, op, dash)
    return {"p0": p0, "p1": p1, "p2": p2, "p3": p3, "h": h}


def doc_icon(D, x, y, w=44, h=56, fill="#ffffff", stroke=INK, lines=4):
    fold = 12
    Poly(D, [(x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + h), (x, y + h)], fill, stroke, 1.2)
    Poly(D, [(x + w - fold, y), (x + w - fold, y + fold), (x + w, y + fold)], "#e6e6e6", stroke, 0.8)
    for i in range(lines):
        Ln(D, x + 7, y + 22 + i * 7, x + w - 7, y + 22 + i * 7, SOFT, 1)


def lock_icon(D, x, y, s=1.0, color=ACCENT):
    R(D, x, y + 10 * s, 20 * s, 14 * s, color, None, 1, 2)
    D.boxes.append(f'<path d="M{x + 4 * s:.1f},{y + 10 * s:.1f} v{-4 * s:.1f} a{6 * s:.1f},{6 * s:.1f} 0 0 1 {12 * s:.1f},0 v{4 * s:.1f}" fill="none" stroke="{color}" stroke-width="{2 * s:.1f}"/>')
    Ci(D, x + 10 * s, y + 17 * s, 2 * s, "#ffffff", "none")


# ======================================================================== A: data collection and processing
def diagram_a():
    D = Dia("training-a-illustrated", "Training pipeline, A: data collection and processing (illustrated)",
            "Illustrated stages from the public GPS assay to the development set W and the held-out source T: read bins of an example cell, reads per cell, the delta PSI heat map of an example peptide, the PSI of wild type with its folds, and blocks for W and T.", 1088, 15)
    ex = DATA["example"]
    cell = ex["cell"]
    X0, PW, GAP, Y0 = 12, 200, 18, 12
    xs = [X0 + i * (PW + GAP) for i in range(5)]

    def v_gps(D_, x, y, w):
        a, b = cell["bins"]["sat_a"], cell["bins"]["sat_b"]
        Tx(D_, x, y + 8, "Reads per bin", 10, MONO, SOFT, 600)
        base, hgt, ymax, bw = y + 118, 84, 62.0, w / 6
        for i in range(6):
            for k, (vals, col) in enumerate([(a, LINK), (b, SOFT)]):
                hh = vals[i] / ymax * hgt
                R(D_, x + i * bw + 3 + k * (bw / 2 - 1), base - hh, bw / 2 - 3, hh, col)
            Tx(D_, x + i * bw + bw / 2, base + 12, str(i + 1), 10, MONO, MUTED, 400, "middle")
        Ln(D_, x, base, x + w, base, INK, 1)
        for p, col in [(cell["psi_mut_a"], LINK), (cell["psi_mut_b"], SOFT)]:
            xx = x + (p - 0.5) * bw
            Ln(D_, xx, base - hgt - 4, xx, base, col, 1.2, "3,2")
        Tx(D_, x, base + 25, "unstable", 10, MONO, MUTED)
        Tx(D_, x + w, base + 25, "stable", 10, MONO, MUTED, 400, "end")

    def v_reads(D_, x, y, w):
        h = DATA["reads_hist"]
        Tx(D_, x, y + 8, f"Median {h['median']:.0f} reads", 10, MONO, SOFT, 600)
        base, hgt = y + 118, 84
        cnt = h["counts"]
        mx = max(cnt)
        e = h["edges"]
        lo, hi = e[0], e[-1]
        sx = lambda v: x + (v - lo) / (hi - lo) * w
        for i, c in enumerate(cnt):
            R(D_, sx(e[i]) + 0.6, base - c / mx * hgt, sx(e[i + 1]) - sx(e[i]) - 1.2, c / mx * hgt, LINK, None, 1, 0, None)
        Ln(D_, x, base, x + w, base, INK, 1)
        for v in (1, 2, 3):
            Ln(D_, sx(v), base, sx(v), base + 4, INK, 1)
            Tx(D_, sx(v), base + 14, str(10 ** v), 10, MONO, MUTED, 400, "middle")
        Ln(D_, sx(1.0), base - hgt - 4, sx(1.0), base, ACCENT, 1.4)
        med = math.log10(h["median"])
        Ln(D_, sx(med), base - hgt - 4, sx(med), base, INK, 1, "3,2")
        Tx(D_, x, base + 27, "QC: reads \u2265 10", 10, MONO, MUTED)

    def v_heat(D_, x, y, w):
        m = ex["matrix"]
        cw_, ch_ = 7.0, 4.6
        x0, y0 = x + 20, y + 12
        for i, ch in enumerate("ACDEFGHIKLMNPQRSTVWY"):
            if i % 4 == 0 or i == 19:
                Tx(D_, x0 + i * cw_ + cw_ / 2, y0 - 3, ch, 9, MONO, MUTED, 400, "middle")
        for r in range(28):
            if r + 1 in (1, 5, 10, 15, 20, 25, 28):
                Tx(D_, x0 - 3, y0 + r * ch_ + ch_ - 0.5, str(r + 1), 9, MONO, MUTED, 400, "end")
            for c in range(20):
                v = m[r][c]
                R(D_, x0 + c * cw_, y0 + r * ch_, cw_, ch_, "#c9ccd2" if v is None else diverge(v))
        pr, pc = cell["position"] - 1, AA.index(cell["mut"])
        Ci(D_, x0 + pc * cw_ + cw_ / 2, y0 + pr * ch_ + ch_ / 2, 7, "none", INK, 1.4)
        by = y0 + 28 * ch_ + 8
        for i in range(24):
            R(D_, x0 + i * 5.8, by, 5.8, 6, diverge(-2 + 4 * i / 23))
        Tx(D_, x0, by + 17, "−2", 10, MONO, MUTED)
        Tx(D_, x0 + 70, by + 17, "0", 10, MONO, MUTED, 400, "middle")
        Tx(D_, x0 + 139, by + 17, "+2", 10, MONO, MUTED, 400, "end")

    def v_psi(D_, x, y, w):
        h = DATA["psi_wt_hist"]
        e, cnt = h["edges"], h["counts"]
        lo, hi = e[0], e[-1]
        sx = lambda v: x + (v - lo) / (hi - lo) * w
        base, hgt, mx = y + 108, 62, max(cnt)
        cols = ["#b9c6de", "#8aa2cf", LINK, "#1b3a6b"]
        for i, c in enumerate(cnt):
            mid = (e[i] + e[i + 1]) / 2
            col = cols[0] if mid < 3 else cols[1] if mid < 4 else cols[2] if mid < 5 else cols[3]
            R(D_, sx(e[i]) + 0.5, base - c / mx * hgt, sx(e[i + 1]) - sx(e[i]) - 1, c / mx * hgt, col)
        Ln(D_, x, base, x + w, base, INK, 1)
        for v in (3, 4, 5):
            Ln(D_, sx(v), base - hgt + 4, sx(v), base + 3, INK, 0.8, "2,2")
            Tx(D_, sx(v), base + 13, str(v), 10, MONO, MUTED, 400, "middle")
        s = h["strata"]
        Tx(D_, x, y + 8, "PSI of WT", 10, MONO, SOFT, 600)
        Ln(D_, sx(lo), y + 18, sx(4), y + 18, INK, 1)
        Tx(D_, sx(lo), y + 30, "B: ≤ 4", 10, MONO, MUTED)
        Tx(D_, x + w, y + 30, "D: all", 10, MONO, MUTED, 500, "end")
        Tx(D_, x, base + 25, f"{s['le3']} · {s['gt3_le4']} · {s['gt4_le5']} · {s['gt5']}", 10, MONO, MUTED)
        fw = (w - 4 * 4) / 5
        for i, f in enumerate(DATA["folds"]):
            R(D_, x + i * (fw + 4), base + 36, fw, 18, "#ffffff", INK if i != 0 else INK, 1.4 if i == 0 else 0.8, 3)
            Tx(D_, x + i * (fw + 4) + fw / 2, base + 49, f"{f['peptides']}", 10, MONO, INK, 400, "middle")

    n1 = D.card(xs[0], Y0, PW, "GPS assay", [
        ("visual", 150, v_gps), "Zhang et al. 2023", "Saturation → W", "Scanning → T"], "data")
    n2 = D.card(xs[1], Y0, PW, "Reads → PSI", [
        ("visual", 150, v_reads), "PSI = read-weighted mean of bins 1–6",
        f"Reads{NB}≥{NB}10 per cell", "No PSI threshold"], "data")
    n3 = D.card(xs[2], Y0, PW, "Label: ΔPSI", [
        ("visual", 176, v_heat), "ΔPSI = mutant − WT", f"Up to 28{NB}×{NB}19 cells",
        f"{cell['wt']}{cell['position']}{cell['mut']} cell: +{cell['dpsi_mean']:.2f}"], "data")
    n4 = D.card(xs[3], Y0, PW, "Group split", [
        ("visual", 172, v_psi), "MMseqs2 groups, cov80", f"{N('nVthreeNGroups')} groups",
        "5 outer folds"], "data")

    def iso_slabs(D_, x, y, w, n, dashed):
        ox, oy = x + w / 2 - 4, y + 54
        for i in range(n):
            iso_box(D_, ox, oy - i * 3.9, 48, 30, 3.2, "#ffffff" if dashed else "#e3e9f4", "#f2f2f2" if dashed else "#c6d2e8",
                    "#e4e4e4" if dashed else "#a9bbdc", "rgba(45,49,66,0.6)" if dashed else LINK, 0.7, "3,2" if dashed else None)

    nT = D.card(xs[4], Y0, PW, "T \u00b7 held out", [
        ("visual", 54, lambda D_, x, y, w: iso_slabs(D_, x, y, w, 4, True)), "Scanning rep1",
        f"{N('nTPeptides')} peptides", f"{N('nTCells')} cells"], "held")
    nW = D.card(xs[4], nT["y"] + nT["h"] + 14, PW, "W \u00b7 development", [
        ("visual", 64, lambda D_, x, y, w: iso_slabs(D_, x, y, w, 9, False)), "Saturation, full PSI",
        f"{N('nVthreeNPeptides')} peptides", f"{N('nVthreeNCells')} cells", "Disjoint from T"], "dev")
    ay = 96
    for a, b in [(n1, n2), (n2, n3), (n3, n4)]:
        D.route([(a["x"] + a["w"], ay), (b["x"], ay)])
    D.route([(n4["x"] + n4["w"], ay), (nT["x"], ay)])
    gx = n4["x"] + n4["w"] + 10
    D.route([(n4["x"] + n4["w"], ay + 90), (gx, ay + 90), (gx, nW["y"] + 56), (nW["x"], nW["y"] + 56)])
    D.legend_xy = (xs[0], D.bottom - 20, 4 * PW + 3 * GAP - 20)  # in the free space the taller W card leaves
    D.write(["data", "dev", "held"])


# ======================================================================== B: nested development
def zone(D, x, y, w, h, tag, title):
    D.zones.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER2}" stroke="{Z.RULE}" stroke-width="1"/>')
    D.zones.append(f'<rect x="{x + 14}" y="{y + 12}" width="16" height="16" rx="2" fill="transparent" stroke="{INK}" stroke-opacity="0.4" stroke-width="0.8"/>')
    D.zones.append(D.t(x + 22, y + 25, tag, round(D.ts * 0.9), MONO, INK, 600, "middle"))
    D.zones.append(D.t(x + 42, y + 26, title, round(D.ts * 1.3), SANS, INK, 700))


def aa_color(ch):
    for chars, col in [("AVILMC", "#cfd8e8"), ("FWY", "#b4c3df"), ("STNQ", "#e3e3e3"), ("KRH", "#9fb4d6"), ("DE", "#e2b9aa"), ("GP", "#d2d2d2")]:
        if ch in chars:
            return col
    return "#e3e3e3"


def diagram_b():
    D = Dia("training-b-illustrated", "Training pipeline, B: nested development on W (illustrated)",
            "Nested development on W: the nested split of one run, the model input and forward pass of the LoRA-adapted ESM-2 35M encoder, the frozen-feature recipes, validation curves and loss traces from the training logs, and the out-of-fold output.", 1240, 16.5)
    ex, cell, P = DATA["example"], DATA["example"]["cell"], DATA["params"]
    lg = DATA["logs"]
    ZH = 520
    zone(D, 12, 12, 300, ZH, "1", "Nested splits and output")
    zone(D, 332, 12, 480, ZH, "2", "Input and forward pass (LoRA-D)")
    zone(D, 832, 12, 396, ZH, "3", "Recipes and training behaviour")

    # ------------------------------------------------------------ zone 1
    x0 = 26
    Tx(D, x0, 68, "3 seeds × 5 outer folds", 11, MONO, INK, 700)
    for j in range(5):
        Tx(D, 68 + j * 46 + 20, 98, f"k{j + 1}", 10, MONO, MUTED, 500, "middle")
    for i, s in enumerate((17, 29, 43)):
        Tx(D, x0, 106 + i * 30 + 17, f"s{s}", 10, MONO, MUTED)
        for j in range(5):
            on = i == 0 and j == 0
            R(D, 68 + j * 46, 106 + i * 30, 40, 24, "#ffffff" if on else PAPER2, INK if on else SOFT, 2 if on else 1, 3)
    sp = DATA["inner_split_seed17_fold0"]
    tot = sum(sp["cells"].values())
    Tx(D, x0, 224, "One run: seed 17, fold 1", 11, MONO, INK, 700)
    bw = 272.0
    xs_ = x0
    segs = [("inner train", sp["cells"]["train"], "rgba(47,86,134,0.22)", LINK, 1.2), ("inner validation", sp["cells"]["validation"], "#ffffff", INK, 1),
            ("outer test", sp["cells"]["test"], "#ffffff", INK, 2.4)]
    for name, c, fill, stroke, sw in segs:
        w_ = bw * c / tot
        R(D, xs_, 234, w_, 24, fill, stroke, sw, 2)
        xs_ += w_
    cl = sp["cells"]
    Tx(D, x0, 284, f"train {cl['train']:,} · val {cl['validation']:,}", 11, MONO, MUTED)
    Tx(D, x0, 308, f"outer test {cl['test']:,}", 11, MONO, MUTED)
    Tx(D, x0, 346, "Cells by arm", 11, MONO, INK, 700)
    full = bw * sp["cells"]["train"] / tot
    R(D, x0, 356, full, 16, "rgba(47,86,134,0.25)", LINK, 1)
    R(D, x0, 382, full * sp["train_cells_arm_B"] / sp["train_cells_arm_D"], 16, "rgba(47,86,134,0.55)", LINK, 1)
    Tx(D, x0 + full + 8, 369, f"D {sp['train_cells_arm_D']:,}", 11, MONO, MUTED)
    Tx(D, x0 + full * sp["train_cells_arm_B"] / sp["train_cells_arm_D"] + 8, 395, f"B {sp['train_cells_arm_B']:,}", 11, MONO, MUTED)
    Tx(D, x0, 428, "Arm B: WT PSI ≤ 4", 11, MONO, MUTED)
    Ln(D, x0, 448, 298, 448, Z.RULE, 1)
    Tx(D, x0, 466, "Refit, score fold k", 13, SANS, INK, 700)
    tot_c = sum(f["cells"] for f in DATA["folds"])
    xf = x0
    for j, f in enumerate(DATA["folds"]):
        w_ = bw * f["cells"] / tot_c
        R(D, xf, 478, w_ - 2, 24, "rgba(47,86,134,0.12)" if j % 2 else "rgba(47,86,134,0.28)", LINK, 1, 2)
        Tx(D, xf + (w_ - 2) / 2, 495, f"{j + 1}", 10, MONO, INK, 600, "middle")
        xf += w_
    Tx(D, x0, 524, "OOF: all W cells, mean of 3 seeds", 11, MONO, MUTED)

    # ------------------------------------------------------------ zone 2
    X2 = 332
    wt = ex["sequence"]
    mt = wt[: cell["position"] - 1] + cell["mut"] + wt[cell["position"]:]
    Tx(D, X2 + 16, 69, "WT", 10, MONO, MUTED)
    Tx(D, X2 + 16, 87, "mut", 10, MONO, MUTED)
    for i in range(28):
        hit = i == cell["position"] - 1
        R(D, X2 + 52 + i * 14, 58, 12, 12, aa_color(wt[i]), ACCENT if hit else None, 1.6, 2)
        R(D, X2 + 52 + i * 14, 76, 12, 12, aa_color(mt[i]), ACCENT if hit else None, 1.6, 2)
    Tx(D, X2 + 52 + (cell["position"] - 1) * 14 + 6, 52, f"{cell['wt']}{cell['position']}→{cell['mut']}", 10, MONO, ACCENT, 600, "middle")
    Tx(D, X2 + 16, 112, "Never an input: the measured PSI", 11, MONO, INK, 700)
    # encoder stack (12 layers) with LoRA dots
    ox, base = X2 + 120, 372
    for k in range(12):
        oy = base - k * 14
        iso_box(D, ox, oy, 96, 52, 9, "#f4f4f4", "#e0e0e0", "#cfcfcf", INK, 0.7)
        for fr in (0.28, 0.68):
            Ci(D, ox + 0.866 * 96 * fr, oy - 0.5 * 96 * fr - 4.5, 2.3, ACCENT, "none", 0)
    Tx(D, X2 + 216, 170, "ESM-2 35M, frozen", 13, SANS, INK, 700)
    Tx(D, X2 + 216, 196, "12 layers, hidden 480", 11, MONO, MUTED)
    Ci(D, X2 + 222, 224, 4, ACCENT, "none", 0)
    Tx(D, X2 + 236, 230, "LoRA on query, value", 11, MONO, ACCENT, 700)
    Tx(D, X2 + 216, 256, "rank 8, alpha 16", 11, MONO, MUTED)
    # tensors, delta, pooled strip, head
    for name, oy_, lab in [("wt", 306, "WT 28×480"), ("mut", 362, "mut 28×480")]:
        iso_box(D, X2 + 276, oy_, 48, 26, 5, "#ffffff", "#e6ecf6", "#cbd6ea", LINK, 0.8)
        Tx(D, X2 + 232, oy_ + 16, lab, 10, MONO, MUTED)
    Ci(D, X2 + 392, 336, 14, "#ffffff", INK, 1.2)
    Tx(D, X2 + 392, 342, "Δ", 13, SANS, INK, 700, "middle")
    Tx(D, X2 + 404, 312, "mut − WT", 10, MONO, MUTED)
    D.route([(X2 + 196, 302), (X2 + 236, 302)])
    D.route([(X2 + 196, 358), (X2 + 236, 358)])
    D.route([(X2 + 330, 292), (X2 + 392, 292), (X2 + 392, 322)])
    D.route([(X2 + 330, 352), (X2 + 354, 352), (X2 + 354, 336), (X2 + 378, 336)])
    D.route([(X2 + 392, 350), (X2 + 392, 392)])
    D.route([(X2 + 150, 120), (X2 + 150, 136)])
    sx0, sy = X2 + 236, 408
    segs2 = [("site 480", 96, LINK, "rgba(46,90,168,0.35)"), ("mean 480", 96, LINK, "rgba(46,90,168,0.15)"), ("60", 12, SOFT, "rgba(79,93,117,0.3)")]
    xx = sx0
    for lab, w_, stroke, fill in segs2:
        R(D, xx, sy, w_, 16, fill, stroke, 1, 2)
        Tx(D, xx + w_ / 2, sy + 32, lab, 10, MONO, MUTED, 500, "middle")
        xx += w_ + 3
    Tx(D, sx0, sy - 10, "pooled input: 1020 values", 10, MONO, SOFT)
    Tx(D, X2 + 16, 478, "head: 1020 → 64 → 1", 11, MONO, INK, 700)
    R(D, X2 + 16, 492, 448, 10, "rgba(31,42,36,0.10)", None, 0, 2)
    R(D, X2 + 16, 492, max(3, 448 * P["trainable"] / P["encoder"]), 10, ACCENT, None, 0, 2)
    Tx(D, X2 + 16, 526, f"{P['trainable']:,} trainable, {P['trainable_pct_of_encoder']}% of the encoder", 11, MONO, MUTED)

    # ------------------------------------------------------------ zone 3
    X3 = 832
    names = ["ESM-2 8M", "ESM-2 35M", "ESM-2 150M", "ESM-2 650M", "ESM-1b 650M", "ESM-1v 650M", "ESM C 300M", "ProtT5 encoder", "Ankh base"]
    for i, nm in enumerate(names):
        R(D, X3 + 16 + (i % 3) * 126, 58 + (i // 3) * 28, 118, 22, "rgba(46,90,168,0.10)", LINK, 1, 3)
        Tx(D, X3 + 16 + (i % 3) * 126 + 59, 58 + (i // 3) * 28 + 15, nm, 10, MONO, INK, 400, "middle")
    for i, s in enumerate(["9 frozen pLMs + ridge", "± W5 context · 540 fits"]):
        Tx(D, X3 + 16, 172 + i * 24, s, 11, MONO, INK if i == 0 else MUTED, 700 if i == 0 else 500)
    # validation curves
    lora = [e["validation_mse"] for e in lg["lora_D_17_0"]["epochs"] if e["validation_mse"] > 0]
    frz = [e["validation_mse"] for e in lg["frozen_D_17_0"]["epochs"] if e["validation_mse"] > 0]
    px, py, pw, ph = X3 + 46, 244, 300, 88
    Tx(D, X3 + 16, 236, "Validation MSE by epoch", 11, MONO, INK, 700)
    lo, hi = 0.23, 0.275
    sx = lambda e: px + (e - 1) / 5 * pw
    sy_ = lambda v: py + ph - (v - lo) / (hi - lo) * ph
    Ln(D, px, py + ph, px + pw, py + ph, INK, 1)
    Ln(D, px, py, px, py + ph, INK, 1)
    for v in (0.24, 0.26):
        Ln(D, px - 3, sy_(v), px + pw, sy_(v), "rgba(45,49,66,0.12)", 0.8)
        Tx(D, px - 6, sy_(v) + 3, f"{v:.2f}", 9, MONO, MUTED, 400, "end")
    for e in range(1, 7):
        Tx(D, sx(e), py + ph + 12, str(e), 9, MONO, MUTED, 400, "middle")
    for series, col, nm in [(lora, ACCENT, "LoRA-D"), (frz, LINK, "frozen-D")]:
        pts = [(sx(i + 1), sy_(v)) for i, v in enumerate(series)]
        Pl(D, pts, col, 1.6)
        b = int(min(range(len(series)), key=lambda k: series[k]))
        for i, (x_, y_) in enumerate(pts):
            Ci(D, x_, y_, 4 if i == b else 2.2, col if i == b else "#ffffff", col, 1.2)
        Tx(D, pts[-1][0], pts[-1][1] + 14, nm, 10, MONO, col, 400, "end")
    Tx(D, sx(2), sy_(lora[1]) + 15, "best 2", 9, MONO, ACCENT, 400, "middle")
    Tx(D, sx(1) + 2, sy_(frz[0]) - 8, "best 1", 9, MONO, LINK)
    Tx(D, X3 + 16, py + ph + 30, "big dot: the epoch chosen", 11, MONO, MUTED)
    # batch loss trace
    tr = [t for t in lg["lora_D_17_0"]["trace"] if t["phase"] == "inner"]
    lx, ly, lw, lh = X3 + 46, 392, 300, 34
    Tx(D, X3 + 16, 392, "LoRA-D loss per batch", 11, MONO, INK, 700)
    mxl = max(t["loss"] for t in tr)
    pts = [(lx + ((t["epoch"] - 1) + t["batch"] / t["batches"]) / 6 * lw, ly + lh - t["loss"] / mxl * lh) for t in tr]
    Ln(D, lx, ly + lh, lx + lw, ly + lh, INK, 1)
    for e in range(1, 7):
        Ln(D, lx + (e - 1) / 6 * lw, ly, lx + (e - 1) / 6 * lw, ly + lh, "rgba(45,49,66,0.15)", 0.8)
    Pl(D, pts, SOFT, 1)
    for i, line in enumerate(["AdamW 1e-4, batch 8", "≤ 20 epochs, patience 4"]):
        Tx(D, X3 + 16, 466 + i * 24, line, 11, MONO, MUTED)
    # connectors between zones
    D.route([(312, 250), (332, 250)])
    D.route([(812, 250), (832, 250)])
    D.bottom = 12 + ZH
    D.write(["data", "dev"])


# ======================================================================== C: final training
def diagram_c():
    D = Dia("training-c-illustrated", "Training pipeline, C: final training once on all of W (illustrated)",
            "Six steps with illustrations: the locked protocol, three loss traces of the final refit, the seed ensemble of three checkpoints, the class mix behind the three-class calibrator, the model card, and the held-out source T scored once.", 1296, 17.5)
    lg, mc, P = DATA["logs"], DATA["model_card"], DATA["params"]
    cm = DATA["class_mix"]
    WD, GX, X0, Y0 = 408, 28, 8, 12
    xs = [X0, X0 + WD + GX, X0 + 2 * (WD + GX)]

    def v_lock(D_, x, y, w):
        doc_icon(D_, x + 2, y + 2, 48, 60, "#ffffff", ACCENT, 5)
        lock_icon(D_, x + 30, y + 40, 1.2, ACCENT)
        Tx(D_, x + 62, y + 22, "plan hash", 11, MONO, MUTED)
        Tx(D_, x + 62, y + 48, mc["campaign"][:8], 11, MONO, INK, 700)
        for i, lab in enumerate(["recipes", "endpoint", "contrasts", "intervals"]):
            R(D_, x + 156 + (i % 2) * 116, y + 4 + (i // 2) * 38, 108, 30, "#ffffff", ACCENT, 1.2, 4)
            Tx(D_, x + 156 + (i % 2) * 116 + 54, y + 24 + (i // 2) * 38, lab, 10, MONO, INK, 600, "middle")

    def v_refit(D_, x, y, w):
        px, py, pw, ph = x + 28, y + 6, w - 40, 56
        Tx(D_, x, y + 6, "loss", 10, MONO, MUTED)
        Ln(D_, px, py + ph, px + pw, py + ph, INK, 1)
        Ln(D_, px, py, px, py + ph, INK, 1)
        Ln(D_, px + pw / 2, py, px + pw / 2, py + ph, "rgba(45,49,66,0.25)", 0.8, "3,2")
        cols = {17: ACCENT, 29: LINK, 43: SOFT}
        for seed in (17, 29, 43):
            tr = [t for t in lg[f"refit_lora_D_{seed}"]["trace"] if t["phase"] == "refit"]
            if not tr:
                continue
            seen = {}
            for t_ in tr:
                seen[(t_["epoch"], t_["batch"])] = t_
            tr = sorted(seen.values(), key=lambda t_: (t_["epoch"], t_["batch"]))
            pts = [(px + ((t_["epoch"] - 1) + t_["batch"] / t_["batches"]) / 2 * pw, py + ph - min(t_["loss"], 0.6) / 0.6 * ph) for t_ in tr]
            Pl(D_, pts, cols[seed], 1)
        for e in (0, 1, 2):
            Tx(D_, px + e / 2 * pw, py + ph + 20, str(e), 10, MONO, MUTED, 500, "middle")
        for i, seed in enumerate((17, 29, 43)):
            Tx(D_, px + 4 + i * 104, py + ph + 48, f"seed {seed}", 10, MONO, cols[seed], 600)

    def v_ens(D_, x, y, w):
        for i, m in enumerate(mc["models"]):
            doc_icon(D_, x + 14 + i * 92, y + 2, 42, 50, "#ffffff", INK, 3)
            Tx(D_, x + 35 + i * 92, y + 66, f"seed {m['seed']}", 10, MONO, MUTED, 400, "middle")
            Tx(D_, x + 35 + i * 92, y + 80, m["sha256"][:6], 10, MONO, INK, 400, "middle")
        Ln(D_, x + 276, y + 28, x + 308, y + 28, MUTED, 1.4)
        Ci(D_, x + 338, y + 28, 24, "#ffffff", INK, 1.4)
        Tx(D_, x + 338, y + 34, "mean", 11, MONO, INK, 700, "middle")
        Tx(D_, x + 4, y + 98, f"{mc['models'][0]['bytes'] / 1048576:.2f} MiB per checkpoint", 10, MONO, MUTED)

    def v_cal(D_, x, y, w):
        bw_ = w - 8
        xx = x + 4
        for k, col, lab in [("neg", ACCENT, "≤ −1"), ("neutral", "rgba(79,93,117,0.25)", "(−1, 1)"), ("pos", LINK, "≥ 1")]:
            w_ = max(3.0, bw_ * cm[k] / cm["n"])
            R(D_, xx, y + 24, w_, 22, col, INK, 0.8, 2)
            xx += w_
        Tx(D_, x + 4, y + 14, f"label of the {cm['n']:,} W cells by class", 10, MONO, SOFT)
        Tx(D_, x + 4, y + 62, f"≤ −1: {cm['neg']:,}", 10, MONO, ACCENT)
        Tx(D_, x + w / 2, y + 62, f"(−1, 1): {cm['neutral']:,}", 10, MONO, MUTED, 400, "middle")
        Tx(D_, x + w - 4, y + 62, f"≥ 1: {cm['pos']:,}", 10, MONO, LINK, 400, "end")
        for i, h_ in enumerate((8, 24, 12)):
            R(D_, x + 300 + i * 26, y + 98 - h_, 18, h_, "rgba(46,90,168,0.25)", LINK, 0.8, 2)
        Tx(D_, x + 4, y + 90, "raw score → 3 probabilities", 10, MONO, MUTED)

    def v_card(D_, x, y, w):
        doc_icon(D_, x + 2, y + 2, 54, 68, "#ffffff", ACCENT, 5)
        Tx(D_, x + 70, y + 26, f"campaign {mc['campaign'][:8]}", 11, MONO, MUTED)
        R(D_, x + 70, y + 40, 180, 32, "rgba(47,86,134,0.12)", LINK, 1.2, 4)
        Tx(D_, x + 160, y + 62, "parity: pass", 11, MONO, LINK, 700, "middle")

    def v_T(D_, x, y, w):
        for i in range(4):
            iso_box(D_, x + 66, y + 66 - i * 4.5, 56, 36, 3.4, "#ffffff", "#f2f2f2", "#e4e4e4", "rgba(45,49,66,0.6)", 0.7, "3,2")
        lock_icon(D_, x + 112, y + 12, 1.1, INK)
        for i, lab in enumerate(["vs frozen-D", "vs ridge W5-D"]):
            R(D_, x + 184, y + 6 + i * 42, 196, 34, "#ffffff", ACCENT, 1.2, 4)
            Tx(D_, x + 184 + 98, y + 28 + i * 42, lab, 10, MONO, INK, 600, "middle")

    n1 = D.card(xs[0], Y0, WD, "1 · Lock the protocol", [
        ("visual", 76, v_lock), "Fixed before any LoRA score on T"], "focal", line_fill=INK)
    n2 = D.card(xs[1], Y0, WD, "2 · Refit on all of W", [
        ("visual", 116, v_refit), "LoRA-D and frozen-D, 3 seeds", "Epochs fixed in advance, no validation"], "weights")
    n3 = D.card(xs[2], Y0, WD, "3 · Seed ensemble", [
        ("visual", 104, v_ens), "Mean of the 3 raw ΔPSI scores"], "weights")
    row2 = max(n1["h"], n2["h"], n3["h"]) + Y0 + 40
    n4 = D.card(xs[2], row2, WD, "4 · Calibrate 3 classes", [
        ("visual", 108, v_cal), "Logistic fit on the W out-of-fold scores"], "dev")
    n5 = D.card(xs[1], row2, WD, "5 · Final model", [
        ("visual", 84, v_card), "ΔPSI estimate + class probabilities",
        f"{N('nTModelCount')} LoRA-D checkpoints + calibrator"], "focal", line_fill=INK)
    n6 = D.card(xs[0], row2, WD, "6 · Score T once", [
        ("visual", 96, v_T), f"Evaluation only, {N('nTPeptides')} peptides", "T was examined in earlier work"], "held")
    ay = Y0 + 40
    D.route([(n1["x"] + n1["w"], ay), (n2["x"], ay)])
    D.route([(n2["x"] + n2["w"], ay), (n3["x"], ay)])
    D.route([(n3["x"] + n3["w"] / 2, n3["y"] + n3["h"]), (n4["x"] + n4["w"] / 2, n4["y"])])
    ry = row2 + 40
    D.route([(n4["x"], ry), (n5["x"] + n5["w"], ry)])
    D.route([(n5["x"], ry), (n6["x"] + n6["w"], ry)], dashed=True)
    # the four keys no longer fit in the gap above row 2 at this type size: use the bottom strip
    D.write(["focal", "weights", "dev", "held"])


if __name__ == "__main__":
    diagram_a()
    diagram_b()
    diagram_c()
