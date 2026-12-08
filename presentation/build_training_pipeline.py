#!/usr/bin/env python3
"""Generate the degron training-pipeline diagram as a self-contained HTML/SVG file.

Redraw of the reference figure "Fig - degron training pipeline" with the diagram-design skill:
every box, line of text and connector of the reference is kept (detail level "faithful", three zones a, b, c).

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_pipeline.py

Writes presentation/assets/slides/training-pipeline.html. PNG/SVG are exported from the HTML with the
skill's export scripts (see presentation/outline.md). Numbers are those of the reference figure.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent / "assets" / "slides" / "training-pipeline.html"

# ---- skin: default skill tokens (style-guide.md)
PAPER, PAPER2 = "#f5f5f5", "#ececec"
INK, MUTED, SOFT = "#2d3142", "#4f5d75", "#5a6580"
ACCENT, LINK = "#bf4520", "#2e5aa8"
RULE = "rgba(45,49,66,0.12)"
SANS = "'Geist', system-ui, sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"
SERIF = "'Instrument Serif', 'Noto Serif', serif"

W, H = 1864, 1092
R = 8  # elbow radius

# node kinds -> (fill, stroke, stroke-width, dash, inset)
KINDS = {
    "data": ("rgba(79,93,117,0.12)", SOFT, 1, "", False),
    "dev": ("rgba(46,90,168,0.10)", LINK, 1.2, "", False),
    "weights": ("rgba(45,49,66,0.05)", INK, 1.2, "", True),
    "focal": ("rgba(191,69,32,0.08)", ACCENT, 1.4, "", False),
    "held": ("rgba(45,49,66,0.02)", "rgba(45,49,66,0.55)", 1.2, "5,4", False),
    "step": ("#ffffff", INK, 1, "", False),
    "chip-test": ("#ffffff", INK, 2, "", False),
}

parts: list[str] = []
arrows: list[str] = []
boxes: list[str] = []
zones: list[str] = []


def t(x, y, s, size=12, fam=MONO, fill=MUTED, weight=400, anchor="start", style="", extra=""):
    st = f' font-style="{style}"' if style else ""
    if fam == SERIF:
        extra += ' letter-spacing="0.02em" word-spacing="3"'
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" font-family="{fam}" '
            f'text-anchor="{anchor}"{st}{extra}>{escape(s)}</text>')


def node(x, y, w, h, name, lines=(), kind="step", name_size=16, lines_fill=MUTED, name_fill=INK, center=False):
    fill, stroke, sw, dash, inset = KINDS[kind]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    if inset:
        boxes.append(f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" rx="3" fill="none" stroke="{MUTED}" stroke-width="0.7"/>')
    tx, anchor = (x + w / 2, "middle") if center else (x + 16, "start")
    ny = y + 30 if lines else y + h / 2 + 5
    boxes.append(t(tx, ny, name, name_size, SANS, name_fill, 600, anchor))
    for i, ln in enumerate(lines):
        boxes.append(t(tx, y + 54 + 18 * i, ln, 12, MONO, lines_fill, 400, anchor))


def chip(x, y, w, h, label, kind):
    fill, stroke, sw, dash, _ = KINDS[kind]
    boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    boxes.append(t(x + w / 2, y + h / 2 + 4, label, 11, MONO, INK, 500 if kind == "chip-test" else 400, "middle"))


def route(pts, color=MUTED, dashed=False, marker="arrow"):
    """Orthogonal polyline with quarter-arc elbows of radius R and an arrowhead at the last point."""
    d = f"M{pts[0][0]},{pts[0][1]}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        d1 = ((x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0))
        d2 = ((x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1))
        sweep = 1 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else 0
        d += f" L{x1 - d1[0] * R},{y1 - d1[1] * R} A{R},{R} 0 0 {sweep} {x1 + d2[0] * R},{y1 + d2[1] * R}"
    d += f" L{pts[-1][0]},{pts[-1][1]}"
    dash = ' stroke-dasharray="5,4"' if dashed else ""
    arrows.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"{dash} marker-end="url(#training-pipeline-{marker})"/>')


def zone(x, y, w, h, letter, title):
    zones.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER2}" stroke="{RULE}" stroke-width="1"/>')
    zones.append(f'<rect x="{x + 16}" y="{y + 14}" width="16" height="16" rx="2" fill="transparent" stroke="{INK}" stroke-opacity="0.4" stroke-width="0.8"/>')
    zones.append(t(x + 24, y + 26, letter, 9, MONO, INK, 500, "middle", extra=' letter-spacing="0.06em"'))
    zones.append(t(x + 42, y + 28, title, 14, SANS, INK, 600))


# ------------------------------------------------------------------ zones
zone(40, 40, 440, 832, "A", "Data collection and processing")
zone(536, 40, 740, 896, "B", "Nested development on W: selection and out-of-fold evaluation")
zone(1332, 40, 492, 856, "C", "Final training (once, on all of W)")

# ------------------------------------------------------------------ zone A
AX, AW = 56, 408
node(AX, 88, AW, 108, "Public GPS assay (Zhang et al. 2023)",
     ["Saturation library: two halves a, b", "Scanning library: replicates rep1, rep2", "UniProt proteome for sequences"], "data")
node(AX, 236, AW, 108, "Read counts to PSI per variant",
     ["Reads ≥ 10 per cell", "≥ 10 valid synonymous cells per half", "QC only: no PSI threshold"], "data")
node(AX, 384, AW, 108, "Label: ΔPSI per mutation cell",
     ["ΔPSI = PSI(mutant) − PSI(WT)", "PSI(WT) = median of synonymous cells", "Saturation label = mean of halves a, b"], "data")
node(AX, 532, AW, 108, "Protein groups and splits",
     ["MMseqs2 clusters (cov80) on UniProt", "5 outer folds by group, shared by all recipes", "Inner group split per seed 17, 29, 43"], "data")
node(56, 680, 200, 128, "T · held-out",
     ["Scanning rep1, scan_T", "1,410 peptides", "39,234 cells", "730 groups"], "held")
node(264, 680, 200, 128, "W · development",
     ["Saturation, full PSI", "235 peptides", "122,412 cells", "221 groups"], "dev")
boxes.append(t(364, 838, "No protein group is shared", 14, SERIF, MUTED, 400, "middle", "italic"))
boxes.append(t(364, 856, "by W and T", 14, SERIF, MUTED, 400, "middle", "italic"))
for y0, y1 in [(196, 236), (344, 384), (492, 532)]:
    route([(260, y0), (260, y1)])
route([(156, 640), (156, 680)])
route([(364, 640), (364, 680)])

# ------------------------------------------------------------------ zone B
BX, BW = 552, 704
node(BX, 88, BW, 88, "Model input for one mutation cell",
     ["WT 28-aa tile · position i · replacement a → target ΔPSI"], "step")
boxes.append(t(BX + 16, 54 + 88 + 18, "Never an input: measured PSI, read counts, group or fold IDs", 12, MONO, INK, 600))
route([(904, 176), (904, 216)])
# repeated container (dashed zone)
zones.append(f'<rect x="{BX}" y="216" width="{BW}" height="576" rx="6" fill="rgba(255,255,255,0.55)" stroke="rgba(45,49,66,0.45)" stroke-width="1.2" stroke-dasharray="6,4"/>')
boxes.append(t(BX + 16, 244, "Repeated for each seed s ∈ {17, 29, 43} × outer fold k ∈ {1, …, 5}", 14, SANS, INK, 600))
for i in range(4):
    chip(568 + 120 * i, 264, 112, 32, "outer train", "data")
chip(1048, 264, 112, 32, "outer test k", "chip-test")
chip(568, 308, 352, 32, "inner train", "dev")
chip(928, 308, 128, 32, "inner validation", "step")
for i, ln in enumerate(["protein groups,", "not cells, are split;", "k rotates"]):
    boxes.append(t(1068, 322 + 16 * i, ln, 14, SERIF, MUTED, 400, "start", "italic"))
route([(744, 340), (744, 372)])
node(568, 372, 672, 88, "Training eligibility by arm",
     ["Arm B: training cells with WT PSI ≤ 4  ·  Arm D: full range",
      "Inner validation and outer test stay full range in both arms"], "step")
route([(732, 460), (732, 504)])
route([(1076, 460), (1076, 504)])
node(568, 504, 328, 160, "Frozen-feature family (ridge)",
     ["9 frozen pLMs: Δsite + Δmean embedding", "PCA-64 + 60 sequence inputs,", "± W5 context",
      "λ ∈ {0.1, …, 1000} by inner MSE", "9 × 2 × 2 arms × 3 seeds × 5 folds", "= 540 fits"], "dev")
node(912, 504, 328, 160, "Matched adaptation (ESM-2 35M)",
     ["Frozen encoder vs LoRA (r 8, α 16, q/v)", "Same head: MLP 64, ReLU, dropout 0.2", "AdamW 1e-4, batch 8, FP32",
      "Epochs ≤ 20, patience 4 on inner val", "30 outer fits per branch"], "weights")
route([(732, 664), (732, 704)])
route([(1076, 664), (1076, 704)])
node(568, 704, 672, 64, "Refit chosen setting on all outer-training groups",
     ["Predict the untouched outer fold k → out-of-fold (OOF) prediction"], "step")
route([(904, 768), (904, 832)])
node(BX, 832, BW, 88, "Out-of-fold predictions for every W cell",
     ["Mean of 3 seeds per cell → peptide-macro MAE, AUROC", "Paired group bootstrap, 5,000 resamples"], "dev")

# ------------------------------------------------------------------ zone C
CX, CW = 1348, 460
node(CX, 88, CW, 84, "Protocol locked first",
     ["Recipes, endpoint and contrasts fixed before any LoRA", "prediction on T"], "focal", lines_fill=INK)
node(CX, 216, CW, 152, "Final refit on all of W",
     ["LoRA-D and frozen-D, seeds 17, 29, 43", "Fresh start from pinned ESM-2 35M", "Epochs = median over development folds:",
      "LoRA 2/2/2, frozen 1/2/2", "No early stopping, no validation frame"], "weights")
node(CX, 408, CW, 68, "Seed ensemble", ["Mean of the 3 raw ΔPSI predictions"], "weights")
node(CX, 516, CW, 108, "Three-class calibrator",
     ["Multinomial logistic fit on 3-seed OOF of W", "Classes: ΔPSI ≤ −1, (−1, 1), ≥ 1", "Applied once to the ensemble"], "dev")
node(CX, 664, CW, 108, "Final model",
     ["ΔPSI estimate + class probabilities", "Model card: IDs, hashes, base revision", "Checkpoint reload parity check"], "focal", lines_fill=INK)
node(CX, 812, CW, 68, "After training: T scored once", ["Evaluation only; T never fits or tunes anything"], "held")
for y0, y1 in [(172, 216), (368, 408), (476, 516), (624, 664)]:
    route([(1578, y0), (1578, y1)])
route([(1578, 772), (1578, 812)], dashed=True)

# ------------------------------------------------------------------ links between zones
route([(464, 744), (508, 744), (508, 132), (552, 132)])                 # W -> model input
route([(1256, 540), (1296, 540), (1296, 292), (1348, 292)])             # selected settings -> final refit
route([(1256, 876), (1316, 876), (1316, 570), (1348, 570)])             # OOF of W -> calibrator
route([(156, 808), (156, 984), (1578, 984), (1578, 880)], dashed=True)  # T set aside until the end
callout = ("T is set aside here and enters no fit, selection or calibration")
arrows.append(f'<rect x="657" y="958" width="420" height="18" rx="2" fill="{PAPER}"/>')
arrows.append(t(867, 972, callout, 14, SERIF, MUTED, 400, "middle", "italic"))

# ------------------------------------------------------------------ legend (bottom strip)
leg = [f'<line x1="56" y1="1016" x2="{W - 56}" y2="1016" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>',
       t(56, 1044, "LEGEND", 8, MONO, MUTED, 500, "start", extra=' letter-spacing="0.14em"')]
items = [("data", "data"), ("dev", "development / OOF"), ("weights", "trained weights"), ("focal", "locked decision, final output"),
         ("held", "held-out source T"), ("step", "process step")]
lx = 140
for kind, label in items:
    fill, stroke, sw, dash, inset = KINDS[kind]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    leg.append(f'<rect x="{lx}" y="1032" width="32" height="16" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    if inset:
        leg.append(f'<rect x="{lx + 3}" y="1035" width="26" height="10" rx="2" fill="none" stroke="{MUTED}" stroke-width="0.7"/>')
    leg.append(t(lx + 42, 1045, label, 11, MONO, MUTED))
    lx += 42 + int(len(label) * 6.9) + 36

SVG = f"""<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="training-pipeline-title training-pipeline-desc">
<title id="training-pipeline-title">Degron training pipeline</title>
<desc id="training-pipeline-desc">Three zones: data collection and processing into a development set W and a held-out source T; nested development on W with out-of-fold evaluation; and a final training on all of W, with T scored once at the end.</desc>
<defs>
<marker id="training-pipeline-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
<marker id="training-pipeline-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>
<marker id="training-pipeline-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
{chr(10).join(zones)}
{chr(10).join(arrows)}
{chr(10).join(boxes)}
{chr(10).join(leg)}
</svg>"""

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Degron training pipeline</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Noto+Serif:ital@0;1&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{ --color-paper: {PAPER}; --color-ink: {INK}; --color-muted: {MUTED}; --color-accent: {ACCENT};
      --font-sans: 'Geist', system-ui, sans-serif; --font-serif: 'Instrument Serif', 'Noto Serif', serif; --font-mono: 'Geist Mono', ui-monospace, monospace; }}
    body {{ font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink); min-height: 100vh;
      display: flex; align-items: center; justify-content: center; padding: 3rem 2rem; }}
    .frame {{ max-width: {W}px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: var(--font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em; text-transform: uppercase;
      color: var(--color-muted); margin-bottom: 0.5rem; }}
    h1 {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400; letter-spacing: -0.02em;
      line-height: 1.15; color: var(--color-ink); margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: {W}px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">Flowchart · Diagram Design</p>
    <h1>Degron training pipeline</h1>
    <div class="diagram-container">
{SVG}
    </div>
  </div>
</body>
</html>
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HTML, encoding="utf-8")
print(f"wrote {OUT} ({W}x{H})")
