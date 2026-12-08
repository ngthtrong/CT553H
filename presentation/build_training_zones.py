#!/usr/bin/env python3
"""Three landscape diagrams for the training pipeline (zones A, B, C), for the defence slides.

Same content as the overview figure (build_training_pipeline.py) with more detail per box, laid out
left to right so that each diagram fits one slide. Skill: diagram-design (faithful detail, presentation
type ramp: names 16 px, sublabels 12 px). Numbers come from the thesis macros (report/assets/ch4/*.tex).

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_zones.py

Writes presentation/assets/slides/training-{a-data,b-nested,c-final}.html
"""
from __future__ import annotations

import importlib.util
import textwrap
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets" / "slides"

# numbers: reuse the macro loader of the deck builder (plan-report Q-1: no hand-typed numbers)
_spec = importlib.util.spec_from_file_location("deck", HERE / "build_deck.py")
_deck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_deck)
_deck.load_numbers()
N = _deck.N

# Readability pass, 07/12/2026: one font (Roboto, the web app's --font-sans) instead of Geist plus
# grey Geist Mono, a bigger type ramp, and a restrained palette — neutrals, one blue and one green,
# with the green kept for the one or two things that matter in each figure.
PAPER, PAPER2 = "#ffffff", "#f0f3f1"
INK, MUTED, SOFT = "#1f2a24", "#44524b", "#5a6a62"     # 15.0 : 1, 8.1 : 1, 5.7 : 1 on white
ACCENT, LINK = "#12634f", "#2f5686"                     # green accent and blue, from the app's tokens
EDGE = "#7d8b85"                                        # neutral outline, 3.6 : 1
RULE = "rgba(31,42,36,0.16)"
SANS = "'Roboto', system-ui, sans-serif"
MONO = SANS      # the grey monospace sublabels were the hard-to-read part; one family now
SERIF = SANS
FONT_LINK = "https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,400;0,500;0,700;1,400&display=swap"
R = 8
NB = " "  # no-break space keeps small units together when wrapping

KINDS = {
    "data": (PAPER2, EDGE, 1.4, "", False),
    "dev": ("#e4ecf6", LINK, 1.6, "", False),
    "weights": ("#ffffff", INK, 1.6, "", True),
    "focal": ("#e7f1ec", ACCENT, 1.8, "", False),
    "held": ("#ffffff", SOFT, 1.6, "6,5", False),
    "step": ("#ffffff", EDGE, 1.4, "", False),
    "chip-test": ("#ffffff", INK, 2.2, "", False),
}
LEGEND_LABEL = {"data": "data", "dev": "development / OOF", "weights": "trained weights", "focal": "locked decision, final output",
                "held": "held-out source T", "step": "process step"}


class Dia:
    def __init__(self, slug: str, title: str, desc: str, w: int, ts: float = 15.0):
        # ts is the sublabel size in px. Each figure sets it so that, placed 5.8 in tall on a slide,
        # no text falls under about 11 pt: the wider or taller the canvas, the larger ts has to be.
        self.ts = ts
        self.slug, self.title, self.desc, self.w = slug, title, desc, w
        self.zones: list[str] = []
        self.arrows: list[str] = []
        self.boxes: list[str] = []
        self.bottom = 0

    # ---- text
    def t(self, x, y, s, size=12, fam=MONO, fill=MUTED, weight=400, anchor="start", style=""):
        st = f' font-style="{style}"' if style else ""
        sp = ' letter-spacing="0.02em" word-spacing="3"' if fam == SERIF else ""
        return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" font-family="{fam}" '
                f'text-anchor="{anchor}"{st}{sp}>{escape(s)}</text>')

    def serif_note(self, x, y, text, width, anchor="start", lh=None):
        lh = lh or round(self.ts * 1.4)
        n = max(8, int(width / (self.ts * 0.54)))
        for i, ln in enumerate(textwrap.wrap(text, n, break_long_words=False, break_on_hyphens=False)):
            self.boxes.append(self.t(x, y + lh * i, ln, self.ts, SERIF, MUTED, 400, anchor, "italic"))
        return y + lh * (i + 1)

    # ---- shapes
    def chip(self, x, y, w, h, label, kind, size=None):
        size = size or round(self.ts * 0.95)
        fill, stroke, sw, dash, _ = KINDS[kind]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        self.boxes.append(self.t(x + w / 2, y + h / 2 + size * 0.36, label, size, MONO, INK, 600 if kind == "chip-test" else 500, "middle"))

    def card(self, x, y, w, name, items=(), kind="step", h=None, line_fill=MUTED, min_h=0):
        """Node with an auto-wrapped name and sublabel lines. items: str | ('emph', str) | ('gap', px) | ('visual', height, fn)."""
        fill, stroke, sw, dash, inset = KINDS[kind]
        ts = self.ts
        ns = round(ts * 1.34)                        # name size
        pad = 14
        name_n = max(6, int((w - 2 * pad) / (ns * 0.56)))
        mono_n = max(8, int((w - 2 * pad) / (ts * 0.54)))
        name_step, body_step = round(ns * 1.24), round(ts * 1.4)
        ops: list[tuple] = []
        cy = pad + ns
        for i, ln in enumerate(textwrap.wrap(name, name_n, break_long_words=False, break_on_hyphens=False)):
            ops.append(("name", cy, ln))
            cy += name_step
        cy += round(ts * 0.4)
        first = True
        for it in items:
            if isinstance(it, str) or (isinstance(it, tuple) and it[0] == "emph"):
                emph = isinstance(it, tuple)
                text = it[1] if emph else it
                if not first:
                    cy += 5
                for ln in textwrap.wrap(text, mono_n, break_long_words=False, break_on_hyphens=False):
                    ops.append(("emph" if emph else "line", cy, ln))
                    cy += body_step
                first = False
            elif it[0] == "gap":
                cy += it[1]
            elif it[0] == "visual":
                ops.append(("visual", cy - ts, it))
                cy += it[1] + round(ts * 1.1)
                first = False
        height = h or max(min_h, cy + 4)
        self.boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="6" fill="{PAPER}"/>')
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if inset:
            self.boxes.append(f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{height - 8}" rx="3" fill="none" stroke="{MUTED}" stroke-width="0.7"/>')
        for kind_, ry, data in ops:
            if kind_ == "name":
                self.boxes.append(self.t(x + pad, y + ry, data, ns, SANS, INK, 700))
            elif kind_ == "line":
                self.boxes.append(self.t(x + pad, y + ry, data, ts, MONO, line_fill))
            elif kind_ == "emph":
                self.boxes.append(self.t(x + pad, y + ry, data, ts, MONO, INK, 600))
            elif kind_ == "visual":
                data[2](self, x + pad, y + ry + round(ts * 0.55), w - 2 * pad)
        self.bottom = max(self.bottom, y + height)
        return {"x": x, "y": y, "w": w, "h": height}

    # ---- connectors
    def route(self, pts, dashed=False, color=MUTED, marker="arrow"):
        d = f"M{pts[0][0]},{pts[0][1]}"
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            d1 = ((x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0))
            d2 = ((x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1))
            sweep = 1 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else 0
            d += f" L{x1 - d1[0] * R},{y1 - d1[1] * R} A{R},{R} 0 0 {sweep} {x1 + d2[0] * R},{y1 + d2[1] * R}"
        d += f" L{pts[-1][0]},{pts[-1][1]}"
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        self.arrows.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"{dash} marker-end="url(#{self.slug}-{marker})"/>')

    def label(self, cx, y, text, w=None):
        """Arrow label: all caps, opaque mask, 6-10 px clear of its stroke (stroke at y + 14)."""
        ts = self.ts
        w = w or int(len(text) * ts * 0.62 + 14)
        self.arrows.append(f'<rect x="{cx - w / 2}" y="{y - ts}" width="{w}" height="{round(ts * 1.3)}" rx="2" fill="{PAPER}"/>')
        self.arrows.append(self.t(cx, y, text, ts, MONO, MUTED, 600, "middle").replace("<text", '<text letter-spacing="0.06em"', 1))

    # ---- page
    def legend(self, kinds, y, x0=14, max_w=None, hairline=True):
        """Legend strip; with max_w the items wrap to further rows (used when it sits in free space)."""
        ts = self.ts
        out = [f'<line x1="14" y1="{y - 12}" x2="{self.w - 14}" y2="{y - 12}" stroke="{RULE}" stroke-width="1"/>'] if hairline else []
        lx, row = x0, 0
        sw_box, sh_box = round(ts * 2.3), round(ts * 1.2)
        for k in kinds:
            fill, stroke, sw, dash, inset = KINDS[k]
            d = f' stroke-dasharray="{dash}"' if dash else ""
            iw = sw_box + 10 + int(len(LEGEND_LABEL[k]) * ts * 0.55) + 30
            if max_w and lx + iw > x0 + max_w and lx > x0:
                lx, row = x0, row + 1
            yy = y + row * round(ts * 1.7)
            out.append(f'<rect x="{lx}" y="{yy}" width="{sw_box}" height="{sh_box}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
            if inset:
                out.append(f'<rect x="{lx + 3}" y="{yy + 3}" width="{sw_box - 6}" height="{sh_box - 6}" rx="2" fill="none" stroke="{MUTED}" stroke-width="0.7"/>')
            out.append(self.t(lx + sw_box + 10, yy + sh_box - 2, LEGEND_LABEL[k], ts, MONO, MUTED, 500))
            lx += iw
        return "\n".join(out)

    def write(self, kinds):
        if getattr(self, "legend_xy", None):  # legend placed in free space inside the figure
            lx0, ly0, lw0 = self.legend_xy
            H = int(((self.bottom + 12 + 3) // 4) * 4)
            leg = self.legend(kinds, ly0, lx0, lw0, hairline=False)
        else:
            H = int(((self.bottom + round(self.ts * 4.6) + 3) // 4) * 4)  # content + gap + legend strip
            leg = self.legend(kinds, H - round(self.ts * 1.9))
        svg = f"""<svg viewBox="0 0 {self.w} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{self.slug}-title {self.slug}-desc">
<title id="{self.slug}-title">{escape(self.title)}</title>
<desc id="{self.slug}-desc">{escape(self.desc)}</desc>
<defs>
<marker id="{self.slug}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
<marker id="{self.slug}-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>
<marker id="{self.slug}-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
{chr(10).join(self.zones)}
{chr(10).join(self.arrows)}
{chr(10).join(self.boxes)}
{leg}
</svg>"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(self.title)}</title>
  <link href="{FONT_LINK}" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{ --color-paper: {PAPER}; --color-ink: {INK}; --color-muted: {MUTED}; --color-accent: {ACCENT};
      --font-sans: {SANS}; --font-serif: {SERIF}; --font-mono: {MONO}; }}
    body {{ font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink); min-height: 100vh;
      display: flex; align-items: center; justify-content: center; padding: 3rem 2rem; }}
    .frame {{ max-width: {self.w}px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: var(--font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em; text-transform: uppercase;
      color: var(--color-muted); margin-bottom: 0.5rem; }}
    h1 {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400; letter-spacing: -0.02em;
      line-height: 1.15; color: var(--color-ink); margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: {self.w}px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">Flowchart · Diagram Design</p>
    <h1>{escape(self.title)}</h1>
    <div class="diagram-container">
{svg}
    </div>
  </div>
</body>
</html>
"""
        path = OUT / f"{self.slug}.html"
        path.write_text(html, encoding="utf-8")
        print(f"wrote {path} ({self.w}x{H})")


# ======================================================================== A: data collection and processing
def diagram_a():
    D = Dia("training-a-data", "Training pipeline, A: data collection and processing",
            "Five stages from the public GPS assay to the development set W and the held-out source T: assay, read counts to PSI, the delta PSI label, protein groups and splits, then W and T.", 1000)
    X0, PITCH, CW, Y0 = 14, 200, 172, 16

    def bins(D_, x, y, w):
        for i in range(6):
            D_.chip(x + i * 24, y, 20, 20, str(i + 1), "data", 11)

    def folds(D_, x, y, w):
        for i in range(5):
            D_.chip(x + i * 29, y, 25, 20, str(i + 1), "chip-test" if i == 2 else "data", 11)

    n1 = D.card(X0, Y0, CW, "Public GPS assay (Zhang et al. 2023)", [
        "Saturation library: two halves a, b", "Scanning library: replicates rep1, rep2", "UniProt proteome for sequences",
        "Six sorting bins by GFP/DsRed ratio", ("visual", 20, bins), "1 = unstable, 6 = stable"], "data")
    n2 = D.card(X0 + PITCH, Y0, CW, "Read counts to PSI per variant", [
        "PSI = read-weighted mean of bins 1–6", "Reads ≥ 10 per cell", f"≥ 10 valid synonymous cells per half",
        "QC only: no PSI threshold", "No peptide removed by WT stability"], "data")
    n3 = D.card(X0 + 2 * PITCH, Y0, CW, "Label: ΔPSI per mutation cell", [
        f"ΔPSI = PSI(mutant) − PSI(WT)", "PSI(WT) = median of synonymous cells", "Saturation label = mean of halves a, b",
        f"Up to 28{NB}×{NB}19 = 532 cells per peptide", f"Events: ΔPSI{NB}≥{NB}1 positive, ≤{NB}−1 negative"], "data")
    n4 = D.card(X0 + 3 * PITCH, Y0, CW, "Protein groups and splits", [
        "MMseqs2 clusters (cov80) on UniProt", "plus cov50 similarity hits and exact-sequence unions",
        "5 outer folds by group, shared by all recipes", ("visual", 20, folds), "outer test fold k rotates",
        "Inner group split per seed 17, 29, 43"], "data")
    nT = D.card(X0 + 4 * PITCH, Y0, CW, "T · held-out", [
        "Scanning rep1, scan_T", "R/A/S substitutions", f"{N('nTPeptides')} peptides", f"{N('nTCells')} cells", f"{N('nTGroups')} groups",
        "Examined in earlier work"], "held")
    nW = D.card(X0 + 4 * PITCH, nT["y"] + nT["h"] + 16, CW, "W · development", [
        "Saturation, full PSI", f"{N('nVthreeNPeptides')} peptides", f"{N('nVthreeNCells')} cells", f"{N('nVthreeNGroups')} groups",
        "No protein group shared with T"], "dev")
    # connectors (arrows are drawn behind the boxes)
    ay = 96
    for a, b in [(n1, n2), (n2, n3), (n3, n4)]:
        D.route([(a["x"] + a["w"], ay), (b["x"], ay)])
    D.route([(n4["x"] + n4["w"], ay), (nT["x"], ay)])
    gx = n4["x"] + n4["w"] + 14
    D.route([(n4["x"] + n4["w"], ay + 70), (gx, ay + 70), (gx, nW["y"] + 56), (nW["x"], nW["y"] + 56)])
    D.write(["data", "dev", "held"])


# ======================================================================== B: nested development
def diagram_b():
    D = Dia("training-b-nested", "Training pipeline, B: nested development on W",
            "Nested development on W: a model input is scored by two families of recipes inside a loop over seeds and outer folds, with training eligibility by arm, an inner split to choose settings, a refit, and out-of-fold predictions for every W cell.", 1240)
    top, bx = 140, 252
    # container (drawn first, as a zone)
    cx, cw = 236, 770
    # --- left column: model input
    mi = D.card(12, 200, 200, "Model input for one mutation cell", [
        f"WT 28-aa tile · position i · replacement a → target ΔPSI",
        ("emph", "Never an input: measured PSI, read counts, group or fold IDs")], "step")
    # --- container heading, fold schematic
    D.boxes.append(D.t(bx, 36, "Repeated for each seed s ∈ {17, 29, 43} × outer fold k ∈ {1, …, 5}", 14, SANS, INK, 600))
    for i in range(4):
        D.chip(bx + i * 112, 52, 104, 28, "outer train", "data")
    D.chip(bx + 448, 52, 108, 28, "outer test k", "chip-test")
    D.chip(bx, 90, 330, 28, "inner train", "dev")
    D.chip(bx + 338, 90, 128, 28, "inner validation", "step")
    D.serif_note(bx + 482, 100, "protein groups, not cells, are split; k rotates", 240)
    # --- row of boxes
    fr = D.card(456, top, 330, "Frozen-feature family (ridge)", [
        "9 frozen pLMs: \u0394site + \u0394mean embedding", "PCA-64 + 60 sequence inputs, \u00b1 W5 context",
        "\u03bb \u2208 {0.1, \u2026, 1000} by inner MSE",
        f"9{NB}\u00d7{NB}2{NB}\u00d7{NB}2 arms = 36 recipes per seed and fold", f"36 \u00d7 3 seeds \u00d7 5 folds = 540 fits"], "dev")
    ad = D.card(456, fr["y"] + fr["h"] + 16, 330, "Matched adaptation (ESM-2 35M)", [
        "Frozen encoder vs LoRA (r 8, \u03b1 16, q/v)", "Same head: MLP 64, ReLU, dropout 0.2",
        "AdamW 1e-4, wd 0.01, batch 8, FP32, clip 1", "Epochs \u2264 20, patience 4 on inner val", "30 outer fits per branch"], "weights")
    ya = ad["y"] + 44                      # port on the adaptation box, 44 px below its top edge
    yf = fr["y"] + 72                      # port on the frozen box
    el = D.card(bx, top, 180, "Training eligibility by arm", [
        f"Arm B: training cells with WT PSI{NB}\u2264{NB}4", "Arm D: full range",
        "Inner validation and outer test stay full range in both arms"], "step", min_h=ya + 20 - top)
    rf = D.card(810, top + 30, 180, "Refit chosen setting on all outer-training groups", [
        "Predict the untouched outer fold k \u2192 out-of-fold (OOF) prediction"], "step", min_h=ya + 20 - (top + 30))
    oof = D.card(1030, 200, 150, "Out-of-fold predictions for every W cell", [
        "Mean of 3 seeds per cell → peptide-macro MAE, AUROC", "Paired group bootstrap, 5,000 resamples"], "dev")
    bottom = max(ad["y"] + ad["h"], el["y"] + el["h"], rf["y"] + rf["h"])
    ch = bottom + 16 - 12
    D.zones.append(f'<rect x="{cx}" y="12" width="{cw}" height="{ch}" rx="6" fill="rgba(255,255,255,0.55)" stroke="rgba(45,49,66,0.45)" stroke-width="1.2" stroke-dasharray="6,4"/>')
    # --- connectors
    D.route([(mi["x"] + mi["w"], 250), (cx, 250)])
    D.route([(bx + 90, 118), (bx + 90, top)])                                   # inner train -> eligibility
    D.route([(el["x"] + el["w"], yf), (fr["x"], yf)])                            # eligibility -> frozen
    D.route([(el["x"] + el["w"], ya), (ad["x"], ya)])                            # eligibility -> adaptation
    D.route([(fr["x"] + fr["w"], yf - 18), (rf["x"], yf - 18)])                  # frozen -> refit
    D.route([(ad["x"] + ad["w"], ya), (rf["x"], ya)])                            # adaptation -> refit
    D.route([(rf["x"] + rf["w"], 290), (oof["x"], 290)])                         # refit -> OOF (crosses the loop border)
    # exits to zone C
    D.route([(oof["x"] + oof["w"], 290), (1224, 290)])
    D.label(1208, 278, "TO C", 44)
    D.route([(cx + cw, 60), (1224, 60)])
    D.label(1117, 48, "SETTINGS TO C", 120)
    D.write(["step", "data", "dev", "weights"])


# ======================================================================== C: final training
def diagram_c():
    D = Dia("training-c-final", "Training pipeline, C: final training once on all of W",
            "Six steps: protocol locked first, final refit on all of W, seed ensemble, three-class calibrator, final model, and the held-out source T scored once after training.", 1000)
    WD, GX, X0, Y0 = [330, 330, 260], 28, 12, 16
    xs = [X0, X0 + WD[0] + GX, X0 + WD[0] + WD[1] + 2 * GX]
    n1 = D.card(xs[0], Y0, WD[0], "1 · Protocol locked first", [
        "Recipes, endpoint and two contrasts fixed before any LoRA prediction on T", "The plan is recorded with its own hash",
        "Arm D chosen after development results, before any transfer result"], "focal", line_fill=INK)
    n2 = D.card(xs[1], Y0, WD[1], "2 · Final refit on all of W", [
        "LoRA-D and frozen-D, seeds 17, 29, 43", f"Fresh start from pinned ESM-2 35M (revision {N('nTBaseRevision')})",
        f"LoRA rank {N('nTAdapterRank')}, alpha {N('nTAdapterAlpha')}, on attention query and value",
        "Epochs = median over development folds: LoRA 2/2/2, frozen 1/2/2", "No early stopping, no validation frame"], "weights")
    n3 = D.card(xs[2], Y0, WD[2], "3 · Seed ensemble", [
        "Mean of the 3 raw ΔPSI predictions", "One raw score per seed; the mean score goes to the calibrator"], "weights")
    row2 = max(n1["h"], n2["h"], n3["h"]) + Y0 + 44
    n4 = D.card(xs[2], row2, WD[2], "4 · Three-class calibrator", [
        "Multinomial logistic fit on the 3-seed OOF of W", f"Classes: ΔPSI{NB}≤{NB}−1, (−1, 1), ≥{NB}1", "Applied once to the ensemble",
        "Fit population recorded; zero T cells asserted in every fit"], "dev")
    n5 = D.card(xs[1], row2, WD[1], "5 · Final model", [
        "ΔPSI estimate + class probabilities", f"Model card: IDs, hashes, base revision, {N('nTModelCount')} LoRA-D checkpoints",
        "Checkpoint reload parity check", f"Parity across runtimes: max difference {N('nAppLoraParityCuda')} (tolerance 1e-5)"], "focal", line_fill=INK)
    n6 = D.card(xs[0], row2, WD[0], "6 · After training: T scored once", [
        "Evaluation only; T never fits or tunes anything", f"T: {N('nTPeptides')} peptides, {N('nTCells')} cells, {N('nTGroups')} groups",
        "Two prespecified contrasts: LoRA-D vs frozen-D, and vs the locked ridge W5-D",
        "T was examined in earlier work: post-hoc transfer"], "held")
    ay = Y0 + 70
    D.route([(n1["x"] + n1["w"], ay), (n2["x"], ay)])
    D.route([(n2["x"] + n2["w"], ay), (n3["x"], ay)])
    D.route([(n3["x"] + n3["w"] / 2, n3["y"] + n3["h"]), (n4["x"] + n4["w"] / 2, n4["y"])])
    ry = row2 + 60
    D.route([(n4["x"], ry), (n5["x"] + n5["w"], ry)])
    D.route([(n5["x"], ry), (n6["x"] + n6["w"], ry)], dashed=True)
    D.write(["focal", "weights", "dev", "held"])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    diagram_a()
    diagram_b()
    diagram_c()
