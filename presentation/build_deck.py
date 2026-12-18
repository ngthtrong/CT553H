#!/usr/bin/env python3
"""Build the CT553H defence deck from the CTU template with python-pptx.

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_deck.py

Inputs (read only): the CTU template and K2D font in presentation/assets/, the numeric macros of
the thesis in report/assets/ch4/*.tex, and one app screenshot in report/assets/screenshots/.
Output: presentation/degron-footprint-defence.pptx (slides in English, speaker notes in Vietnamese).
Every number on a slide is read from a thesis macro (plan-report Q-1); none is typed by hand.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
PRES = ROOT / "presentation"
TEMPLATE = PRES / "assets" / "CTU_PowerPoint_Template_English.pptx"
FONTS = PRES / "assets" / "fonts" / "k2d"
OUT = PRES / "degron-footprint-defence.pptx"
SHOT = ROOT / "report" / "assets" / "screenshots" / "05d-result-matrix-full.png"
DEMO_PNG = PRES / "assets" / "slides" / "demo-evidence-matrix.png"

FONT = "K2D"
BLUE, CYAN, TEAL, ORANGE = "0070C0", "00AFEF", "009988", "C97724"
INK, MUTED, PALE, OUTLINE, WHITE = "17212B", "526474", "F0F6FA", "D6E3EC", "FFFFFF"
L, W = 0.92, 11.5  # content left edge and width (inches), from the template's content placeholder

# --------------------------------------------------------------------------- numbers (Q-1)
_NUM: dict[str, str] = {}


def load_numbers() -> None:
    pat = re.compile(r"\\(?:renewcommand|newcommand|providecommand)\{\\(n[A-Za-z0-9]+)\}\{(.*)\}\s*(?:%.*)?$")
    for f in sorted((ROOT / "report" / "assets" / "ch4").glob("*.tex")) + [ROOT / "report" / "config" / "metadata.tex"]:
        for line in f.read_text(encoding="utf-8").splitlines():
            m = pat.match(line.strip())
            if m:
                _NUM[m.group(1)] = m.group(2)


def N(name: str) -> str:
    """Value of a thesis macro as plain text (thousand separators kept as commas)."""
    v = _NUM[name]
    v = v.replace(r"\ensuremath{-}", "\u2212").replace("$-$", "\u2212").replace(r"\,", ",").replace(r"\%", "%").replace("~", " ")
    v = re.sub(r"\\ensuremath\{([^}]*)\}", r"\1", v).replace("{}", "")
    return v.strip()


def F(name: str) -> float:
    return float(N(name).replace("\u2212", "-").replace(",", "").replace("+", ""))


# --------------------------------------------------------------------------- text measuring
_fonts: dict[tuple[bool, int], ImageFont.FreeTypeFont] = {}
LINE = 1.32  # K2D line height in em (hhea 1.048 + 0.252)


def _font(bold: bool) -> ImageFont.FreeTypeFont:
    key = (bold, 0)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(str(FONTS / ("K2D-Bold.ttf" if bold else "K2D-Regular.ttf")), 1000)
    return _fonts[key]


def lines_needed(text: str, size: float, bold: bool, width_in: float) -> int:
    f = _font(bold)
    maxw = width_in * 72 / size * 1000  # width in font units of a 1000-unit em
    n = 0
    for para in text.split("\n"):
        cur = ""
        cnt = 1
        for word in para.split(" "):
            trial = (cur + " " + word).strip()
            if f.getlength(trial) <= maxw or not cur:
                cur = trial
            else:
                cnt += 1
                cur = word
        n += cnt
    return n


WARN: list[str] = []


# --------------------------------------------------------------------------- deck
def rgb(c: str) -> RGBColor:
    return RGBColor.from_string(c)


class Deck:
    def __init__(self) -> None:
        self.prs = Presentation(str(TEMPLATE))
        lst = self.prs.slides._sldIdLst
        for sid in list(lst):
            self.prs.part.drop_rel(sid.rId)
            lst.remove(sid)
        self.layouts = {l.name: l for l in self.prs.slide_layouts}
        self.n = 0

    # ---- slide frames
    def slide(self, title: str, layout: str = "Title and Content", size: int = 28) -> object:
        s = self.prs.slides.add_slide(self.layouts[layout])
        self.n += 1
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx != 0:
                ph._element.getparent().remove(ph._element)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.94), Inches(0.28), Inches(11.5), Inches(1.15)
        tf = t.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.text = title
        r = tf.paragraphs[0].runs[0]
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), True
        r.font.color.rgb = rgb(BLUE)
        if lines_needed(title, size, True, 11.3) > 2:
            WARN.append(f"slide {self.n}: title wraps to more than two lines")
        return s

    def notes(self, s, text: str) -> None:
        s.notes_slide.notes_text_frame.text = text.strip()

    # ---- primitives
    def text(self, s, x, y, w, h, paras, size=16, color=INK, bold=False, align="left", anchor="top", name="Text",
             space=4, bullet=False):
        """paras: str | list[str | list[(text, {bold, color})]]. Warns if the text cannot fit."""
        box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        box.name = name
        tf = box.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = Inches(0.04)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
        if isinstance(paras, str):
            paras = [paras]
        total = 0.0
        for i, para in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
            p.space_after = Pt(space)
            p.space_before = Pt(0)
            runs = [(para, {})] if isinstance(para, str) else para
            plain = ""
            anybold = bold
            for txt, st in runs:
                r = p.add_run()
                r.text = txt
                r.font.name = FONT
                r.font.size = Pt(st.get("size", size))
                r.font.bold = st.get("bold", bold)
                r.font.color.rgb = rgb(st.get("color", color))
                plain += txt
                anybold = anybold or st.get("bold", False)
            if bullet:
                ppr = p._p.get_or_add_pPr()
                ppr.set("marL", str(int(Inches(0.22))))
                ppr.set("indent", str(-int(Inches(0.22))))
                bu = OxmlElement("a:buChar")
                bu.set("char", "\u2022")
                ppr.append(bu)
            avail = w - 0.08 - (0.22 if bullet else 0)
            total += lines_needed(plain, size, anybold, avail) * size * LINE / 72 + space / 72
        if total > h + 0.02:
            WARN.append(f"slide {self.n}: '{name}' needs {total:.2f} in but has {h:.2f} in: {str(paras)[:60]}")
        return box

    def box(self, s, x, y, w, h, fill=PALE, line=OUTLINE, name="Box", shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=0.8):
        sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.name = name
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = 0.06
        sh.shadow.inherit = False
        if fill:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill)
        else:
            sh.fill.background()
        if line:
            sh.line.color.rgb = rgb(line)
            sh.line.width = Pt(lw)
        else:
            sh.line.fill.background()
        return sh

    def arrow(self, s, x1, y1, x2, y2, color=CYAN, w=1.75):
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.name = "Arrow"
        c.line.color.rgb = rgb(color)
        c.line.width = Pt(w)
        el = OxmlElement("a:tailEnd")
        el.set("type", "triangle")
        c.line._get_or_add_ln().append(el)
        return c

    def card(self, s, x, y, w, h, head, body, head_color=BLUE, hsize=18, bsize=15, name="Card", bullets=False,
             hh=0.5):
        self.box(s, x, y, w, h, name=name + " box")
        self.text(s, x + 0.15, y + 0.1, w - 0.3, hh, head, size=hsize, color=head_color, bold=True, name=name + " heading")
        self.text(s, x + 0.15, y + 0.1 + hh, w - 0.3, h - hh - 0.2, body, size=bsize, name=name + " body", bullet=bullets)

    def chip(self, s, x, y, d, label, fill=BLUE, size=16):
        sh = self.box(s, x, y, d, d, fill=fill, line=None, shape=MSO_SHAPE.OVAL, name="Number chip")
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), True
        r.font.color.rgb = rgb(WHITE)

    def picture(self, s, path: Path, x, y, w, h, alt: str):
        with Image.open(path) as im:
            iw, ih = im.size
        k = min(w / iw, h / ih)
        dw, dh = iw * k, ih * k
        pic = s.shapes.add_picture(str(path), Inches(x + (w - dw) / 2), Inches(y + (h - dh) / 2), Inches(dw), Inches(dh))
        pic.name = "Figure: " + path.stem
        pic._element.nvPicPr.cNvPr.set("descr", alt)
        return pic, (x + (w - dw) / 2, y + (h - dh) / 2, dw, dh)

    # ---- chart
    def column_chart(self, s, x, y, w, h, cats, series, colors, axis_title, vmax, fmt="0.0000", legend=True,
                     point_colors=None, label_size=14):
        cd = CategoryChartData()
        cd.categories = cats
        for name, vals in series:
            cd.add_series(name, vals)
        gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        gf.name = "Chart: " + axis_title
        ch = gf.chart
        ch.font.name, ch.font.size = FONT, Pt(14)
        ch.font.color.rgb = rgb(INK)
        ch.has_title = False
        plot = ch.plots[0]
        plot.gap_width = 55
        plot.overlap = -8
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format, dl.number_format_is_linked = fmt, False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size, dl.font.name, dl.font.bold = Pt(label_size), FONT, True
        for i, ser in enumerate(plot.series):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = rgb(colors[i])
            ser.invert_if_negative = False
        if point_colors:
            for i, c in enumerate(point_colors):
                pt = plot.series[0].points[i]
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = rgb(c)
        va = ch.value_axis
        va.minimum_scale, va.maximum_scale = 0, vmax
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = rgb(OUTLINE)
        va.format.line.fill.background()
        va.tick_labels.font.size = Pt(13)
        va.tick_labels.number_format = "0.0" if vmax < 1 else "0"
        va.tick_labels.number_format_is_linked = False
        va.has_title = True
        va.axis_title.text_frame.text = axis_title
        r = va.axis_title.text_frame.paragraphs[0].runs[0]
        r.font.size, r.font.name, r.font.bold = Pt(13), FONT, False
        r.font.color.rgb = rgb(MUTED)
        ca = ch.category_axis
        ca.tick_labels.font.size = Pt(14)
        ca.format.line.color.rgb = rgb(OUTLINE)
        ch.has_legend = legend
        if legend:
            ch.legend.position = XL_LEGEND_POSITION.BOTTOM
            ch.legend.include_in_layout = False
            ch.legend.font.size = Pt(14)
        return ch


# --------------------------------------------------------------------------- demo picture
def prepare_demo_picture() -> None:
    """Crop the domain banner and the top of the effect matrix from the app screenshot (read only)."""
    DEMO_PNG.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(SHOT).convert("RGB")
    # Rows of the banner (title, domain, warning, evidence) and the matrix with its footprint column.
    banner = im.crop((0, 0, 1260, 440))
    matrix = im.crop((0, 940, 1190, 1700))
    gap = 18
    out = Image.new("RGB", (1260, banner.height + gap + matrix.height), (255, 255, 255))
    out.paste(banner, (0, 0))
    out.paste(matrix, (0, banner.height + gap))
    out.save(DEMO_PNG, optimize=True)


# --------------------------------------------------------------------------- references
# Numbered in order of first appearance in the deck. Metadata from report/bibliography/references.bib.
REFS = [
    ("varshavsky2019", "Varshavsky, A. (2019). N-degron and C-degron pathways of protein degradation. Proc. Natl. Acad. Sci. USA 116(2):358\u2013366. doi:10.1073/pnas.1816596116"),
    ("koren2018", "Koren, I., Timms, R. T., Kula, T., Xu, Q., Li, M. Z. & Elledge, S. J. (2018). The eukaryotic proteome is shaped by E3 ubiquitin ligases targeting C-terminal degrons. Cell 173(7):1622\u20131635.e14. doi:10.1016/j.cell.2018.04.028"),
    ("yen2008", "Yen, H.-C. S., Xu, Q., Chou, D. M., Zhao, Z. & Elledge, S. J. (2008). Global protein stability profiling in mammalian cells. Science 322(5903):918\u2013923. doi:10.1126/science.1160489"),
    ("zhang2023", "Zhang, Z. et al. (2023). Elucidation of E3 ubiquitin ligase specificity through proteome-wide internal degron mapping. Mol. Cell 83(18):3377\u20133392.e6. doi:10.1016/j.molcel.2023.08.022"),
    ("bernett2024", "Bernett, J., Blumenthal, D. B., Grimm, D. G., Haselbeck, F., Joeres, R., Kalinina, O. V. & List, M. (2024). Guiding questions to avoid data leakage in biological machine learning applications. Nat. Methods 21(8):1444\u20131453. doi:10.1038/s41592-024-02362-y"),
    ("steinegger2017", "Steinegger, M. & S\u00f6ding, J. (2017). MMseqs2 enables sensitive protein sequence searching for the analysis of massive data sets. Nat. Biotechnol. 35(11):1026\u20131028. doi:10.1038/nbt.3988"),
    ("voutsinos2026", "Voutsinos, V. et al. (2026). A near-complete map of human cytosolic degrons and their relevance for disease. Sci. Adv. 12(6):eadz3483. doi:10.1126/sciadv.adz3483"),
    ("zheng2024", "Zheng, M. et al. (2024). MetaDegron: multimodal feature-integrated protein language model for predicting E3 ligase targeted degrons. Brief. Bioinform. 25(6):bbae519. doi:10.1093/bib/bbae519"),
    ("degformer", "Alpine2048 (2026). Degformer: transformer model for internal and C-terminal degron prediction. GitHub repository, commit 49ee52459967; code only, not peer-reviewed. github.com/Alpine2048/Degformer"),
    ("lin2023esm", "Lin, Z. et al. (2023). Evolutionary-scale prediction of atomic-level protein structure with a language model. Science 379(6637):1123\u20131130. doi:10.1126/science.ade2574"),
    ("hu2022lora", "Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L. & Chen, W. (2022). LoRA: low-rank adaptation of large language models. Int. Conf. Learn. Represent. (ICLR). openreview.net/forum?id=nZeVKeeFYf9"),
    ("hoerl1970", "Hoerl, A. E. & Kennard, R. W. (1970). Ridge regression: biased estimation for nonorthogonal problems. Technometrics 12(1):55\u201367. doi:10.1080/00401706.1970.10488634"),
    ("zhang2023data", "Zhang, Z., Sie, B., Chang, A., Leng, Y., Nardone, C. & Elledge, S. (2023). Data accompanying the proteome-wide internal degron mapping study. Mendeley Data, v2. doi:10.17632/32h94v2yv2.2"),
    ("uniprot2023", "The UniProt Consortium (2023). UniProt: the Universal Protein Knowledgebase in 2023. Nucleic Acids Res. 51(D1):D523\u2013D531. doi:10.1093/nar/gkac1052"),
    ("efron1979", "Efron, B. (1979). Bootstrap methods: another look at the jackknife. Ann. Stat. 7(1):1\u201326. doi:10.1214/aos/1176344552"),
    ("platt1999", "Platt, J. C. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In: Advances in Large Margin Classifiers, MIT Press, pp. 61\u201374."),
    ("brier1950", "Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Mon. Weather Rev. 78(1):1\u20133. doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2"),
]
REF_NO = {k: i + 1 for i, (k, _) in enumerate(REFS)}
CITED: set[str] = set()


def cite(*keys: str) -> str:
    """'[4, 18]' marker for the numbered reference list; records the use so unused entries can be flagged."""
    CITED.update(keys)
    return "[" + ", ".join(str(REF_NO[k]) for k in keys) + "]"


# --------------------------------------------------------------------------- slides
NAVY = "1B3A6B"
OVERVIEW_IMG = PRES / "assets" / "slides" / "training-overview-rail.png"
GAP_IMG = PRES / "assets" / "slides" / "substitution-gap.png"
NECESSITY_IMG = PRES / "assets" / "slides" / "necessity-combinatorial.png"


def pill(d, s, x, y, w, h, text, fill=PALE, line=OUTLINE, color=INK, size=14, bold=False, dash=False, name="Pill"):
    sh = d.box(s, x, y, w, h, fill=fill, line=line, name=name)
    sh.adjustments[0] = 0.3
    if dash:
        sh.line.dash_style = MSO_LINE.DASH
        sh.line.width = Pt(1.5)
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
    r.font.color.rgb = rgb(color)
    if lines_needed(text, size, bold, w - 0.12) * size * LINE / 72 > h + 0.02:
        WARN.append(f"pill '{text[:30]}' does not fit ({w:.2f} x {h:.2f} in)")
    return sh


def v_sources(d, s, x, y, w, h):
    pill(d, s, x, y + 0.06, w * 0.62 - 0.05, 0.5, "Zhang et al. 2023 · CC BY 4.0", name="Source Zhang")
    pill(d, s, x + w * 0.62 + 0.05, y + 0.06, w * 0.38 - 0.05, 0.5, "UniProt", name="Source UniProt")


def v_formula(d, s, x, y, w, h):
    d.text(s, x, y + 0.08, w, 0.5, "ΔPSI = PSI(mutant) − PSI(WT)", size=21, color=BLUE, bold=True, align="center",
           anchor="middle", name="Formula")


def v_split(d, s, x, y, w, h):
    pill(d, s, x, y + 0.06, 3.35, 0.5, f"W · {N('nVthreeNPeptides')} peptides · {N('nVthreeNCells')} cells", fill="E6F1FA", line=BLUE,
         name="Set W")
    pill(d, s, x + 3.5, y + 0.06, 1.8, 0.5, f"T · {N('nTPeptides')} peptides", fill=WHITE, line=ORANGE, dash=True, name="Set T")


def v_folds(d, s, x, y, w, h):
    for i in range(5):
        hit = i == 2
        pill(d, s, x + i * 1.07, y + 0.06, 0.97, 0.5, f"fold {i + 1}", fill=TEAL if hit else PALE, line=TEAL if hit else OUTLINE,
             color=WHITE if hit else INK, bold=hit, size=13, name=f"Fold {i + 1}")


def v_window(d, s, x, y, w, h):
    cw = 0.3
    for i in range(11):
        hit = i == 5
        d.box(s, x + i * (cw + 0.02), y + 0.1, cw, 0.42, fill=ORANGE if hit else PALE, line=ORANGE if hit else OUTLINE,
              shape=MSO_SHAPE.RECTANGLE, name=f"Context cell {i + 1}")
    d.text(s, x + 3.8, y + 0.1, 1.5, 0.42, "±5 context", size=14, color=MUTED, anchor="middle", name="Context label")


def v_recipes(d, s, x, y, w, h):
    for i, t in enumerate(["Ridge · B, D", "Frozen · B, D", "LoRA · B, D"]):
        pill(d, s, x + i * 1.8, y + 0.06, 1.7, 0.5, t, fill="E0F4F1" if i == 2 else PALE, line=TEAL if i == 2 else OUTLINE, name="Recipe " + t)


def v_inner(d, s, x, y, w, h):
    d.box(s, x, y + 0.04, w, 0.56, fill=WHITE, line=OUTLINE, name="Outer training groups")
    d.text(s, x + 0.12, y + 0.06, 2.4, 0.52, "outer training groups", size=14, color=MUTED, anchor="middle", name="Outer label")
    pill(d, s, x + 2.55, y + 0.1, 2.6, 0.44, "inner split: choose by MSE", fill="E0F4F1", line=TEAL, size=13, name="Inner split")


def v_metrics(d, s, x, y, w, h):
    for i, t in enumerate(["MAE", "Precision@10", "Brier score"]):
        pill(d, s, x + i * 1.8, y + 0.06, 1.7, 0.5, t, name="Metric " + t)


def v_lock(d, s, x, y, w, h):
    pill(d, s, x, y + 0.06, w, 0.5, "recorded with its own hash, before any prediction on T", fill=WHITE, line=ORANGE, dash=True, name="Lock")


def v_seeds(d, s, x, y, w, h):
    for i, t in enumerate(["seed 17", "seed 29", "seed 43"]):
        pill(d, s, x + i * 1.05, y + 0.06, 0.97, 0.5, t, size=13, name="Seed " + t)
    d.text(s, x + 3.25, y + 0.06, 2.0, 0.5, "→ mean, calibrate", size=14, color=MUTED, anchor="middle", name="Seed note")


def v_contrasts(d, s, x, y, w, h):
    pill(d, s, x, y + 0.06, 2.0, 0.5, "vs frozen-D", fill=WHITE, line=ORANGE, dash=True, name="Contrast frozen")
    pill(d, s, x + 2.15, y + 0.06, 3.1, 0.5, "vs locked ridge W5-D", fill=WHITE, line=ORANGE, dash=True, name="Contrast ridge")


def v_budget(d, s, x, y, w, h):
    for i, (t, ww) in enumerate([("10 per peptide", 1.75), (f"{N('nPrioritySelections')} selections", 1.95), ("vs random", 1.35)]):
        pill(d, s, x + [0, 1.85, 3.9][i], y + 0.06, ww, 0.5, t, size=13.5, name="Budget " + t)


def phase_slide(d, title, items, notes):
    s = d.slide(title, size=26)
    cw, ch = 5.65, 2.55
    for i, (n, color, head, visual, body) in enumerate(items):
        x = L + (i % 2) * (cw + 0.2)
        y = 1.55 + (i // 2) * (ch + 0.15)
        d.box(s, x, y, cw, ch, name=f"Step {n} box")
        d.chip(s, x + 0.15, y + 0.14, 0.5, str(n), fill=color)
        d.text(s, x + 0.8, y + 0.15, cw - 0.95, 0.5, head, size=18, color=color, bold=True, name=f"Step {n} heading")
        visual(d, s, x + 0.2, y + 0.72, cw - 0.4, 0.62)
        d.text(s, x + 0.15, y + 1.42, cw - 0.3, 1.1, body, size=15, name=f"Step {n} body")
    d.notes(s, notes)
    return s


def diagram_slide(d, title, png, alt, notes):
    """Slide with one landscape diagram (presentation/assets/slides/*.png, built by build_training_lanes.py)."""
    s = d.slide(title, size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title: the figure gets the space
    d.picture(s, PRES / "assets" / "slides" / png, L, 1.1, W, 5.8, alt)
    d.notes(s, notes.rstrip() + f"\nSơ đồ: presentation/assets/slides/{png[:-4]}.{{html,svg,png}}, sinh bằng presentation/build_training_lanes.py từ dữ liệu thật và log huấn luyện.\n")
    return s


REPORT_FIG = PRES / "assets" / "report-figures"  # PNG renders (300 dpi) of the vector PDFs in report/assets/ch4, not redrawn


def report_figure(d, s, name, x, y, w, alt, caption=None):
    """Place a report figure unchanged at width w; optional small caption below. Returns bottom y."""
    path = REPORT_FIG / name
    if not path.exists():
        raise FileNotFoundError(f"{path}: render it from report/assets/ch4/{name[:-4]}.pdf (pdftoppm -png -r 300 -singlefile)")
    with Image.open(path) as im:
        h = w * im.height / im.width  # width fixes the scale; the box hugs the picture so it is not re-centred
    _, (px, py, pw, ph) = d.picture(s, path, x, y, w, h, alt)
    bottom = py + ph
    if caption:
        d.text(s, x, bottom + 0.1, w, 0.95, caption, size=12, color=MUTED, name="Figure caption")
        bottom += 1.05
    return bottom


def grid(d, s, cols, rows, y0, rowh, gap=0.07, size=14, head_color=None):
    """cols: list of (x, w); rows: list of lists of str; first col is the row label."""
    for r, row in enumerate(rows):
        y = y0 + r * (rowh + gap)
        for c, (cell, (x, w_)) in enumerate(zip(row, cols)):
            if c == 0:
                d.text(s, x, y, w_, rowh, cell, size=size, bold=True, color=BLUE, anchor="middle", name=f"Row label {r + 1}")
            else:
                d.box(s, x, y, w_, rowh, name=f"Cell {r + 1}.{c}")
                d.text(s, x + 0.1, y + 0.04, w_ - 0.2, rowh - 0.08, cell, size=size, anchor="middle", name=f"Cell text {r + 1}.{c}")



def build() -> Deck:
    load_numbers()
    prepare_demo_picture()
    d = Deck()
    title_en = "Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application"

    # ---------------------------------------------------------------- 1 cover
    s = d.prs.slides.add_slide(d.layouts["Title Slide"])
    d.n += 1
    for ph in list(s.placeholders):
        idx = ph.placeholder_format.idx
        if idx not in (0, 1, 12):
            ph._element.getparent().remove(ph._element)
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 0:
            ph.text_frame.text = title_en
            ph.left, ph.top, ph.width, ph.height = Inches(0.54), Inches(1.8), Inches(12.25), Inches(2.25)
            size = 30
        elif idx == 1:
            ph.text_frame.text = "Nguyen Thanh Trong - B2305615\nSupervisor: Ho Quang Thai, Ph.D."
            size = 20
        else:
            ph.text_frame.text = "Faculty of Software Engineering, Can Tho University  \u00b7  Graduation thesis - Thesis for Software Engineering\n15 December 2026"
            size = 16
        ph.text_frame.word_wrap = True
        for p in ph.text_frame.paragraphs:
            for r in p.runs:
                r.font.name, r.font.size = FONT, Pt(size)
                r.font.bold = idx == 0
    d.notes(s, """
[0:20] Em xin chào hội đồng. Em là Nguyễn Thanh Trọng, thực hiện đề tài dưới sự hướng dẫn của TS. Hồ Quang Thái.
Đề tài có hai phần gắn với nhau: dự đoán tác động của đột biến amino acid đơn lên chỉ số PSI của một thử nghiệm báo cáo degron, và một ứng dụng web phục vụ các dự đoán đó.
Nguồn: tên đề tài theo report/config/metadata.tex (\\ThesisTitle), ngày bảo vệ \\DefenseDate. Tên ba thành viên hội đồng chưa có nên không đưa lên slide.
""")

    # ---------------------------------------------------------------- 2 overview
    s = d.slide("Presentation overview")
    items = [
        ("Problem and motivation", "Why one substitution matters and why candidates must be ranked"),
        ("Prior work and proposal", "What exists, what is missing, and the training recipe proposed"),
        ("Training methodology", "The whole pipeline in three parts, from public reads to a locked test"),
        ("Results, application and conclusion", "Evidence, the two default models, software tests, application overview, conclusions"),
    ]
    for i, (h, b) in enumerate(items):
        y = 1.85 + i * 1.12
        d.text(s, L + 0.05, y, 0.8, 0.6, f"{i + 1:02d}", size=26, color=CYAN, bold=True, name="Number")
        d.text(s, L + 1.0, y, 8.6, 0.5, h, size=24, bold=True, name="Heading")
        d.text(s, L + 1.0, y + 0.5, 9.0, 0.4, b, size=16, color=MUTED, name="Description")
    d.notes(s, """
[0:15] Bài trình bày gồm bốn phần: vấn đề và lý do của đề tài; các công trình trước và công thức huấn luyện đề xuất; phương pháp huấn luyện gồm ba phần a, b, c từ dữ liệu công khai đến bài kiểm tra bị khoá; cuối cùng là kết quả, hai model mặc định, kiểm thử phần mềm, tổng quan ứng dụng (rồi demo) và kết luận.
Slide chỉ tập trung phần huấn luyện; slide 16 giới thiệu tổng quan ứng dụng, sau đó em tự trình bày luồng demo; chi tiết ứng dụng nằm trong quyển báo cáo. Thời lượng dự kiến khoảng 19–20 phút, demo 3 phút.
""")

    # ---------------------------------------------------------------- 3 problem
    s = d.slide("One amino-acid change can alter a degradation signal")
    pts = [
        [("Degrons ", {"bold": True, "color": BLUE}),
         (f"are sequence signals that send a protein to the ubiquitin\u2013proteasome system for removal {cite('varshavsky2019', 'koren2018')}.", {})],
        [("A substitution ", {"bold": True, "color": BLUE}),
         ("can weaken, create or reshape a signal. Its effect cannot be read from the amino-acid names.", {})],
        [("Measured by GPS: ", {"bold": True, "color": BLUE}),
         (f"a 28-residue peptide is fused to a fluorescent reporter and its stability is read out as PSI, from 1 (unstable) to 6 (stable) {cite('yen2008', 'zhang2023')}.", {})],
        [("The task: ", {"bold": True, "color": BLUE}),
         ("predict \u0394PSI = PSI(mutant) \u2212 PSI(WT) for every substitution, as a continuous regression on that one endpoint.", {})],
        [("Out of scope: ", {"bold": True, "color": ORANGE}),
         ("the responsible E3 ligase, intact-protein half-life and clinical effect.", {})],
    ]
    fx, fw = 6.42, 6.0
    bottom = report_figure(d, s, "thesis-ups-pathway.png", fx, 1.2, fw,
                           "Thesis figure: the canonical ubiquitin-proteasome route. Ubiquitin passes from E1 to E2 to the E3 ligase, which recognises a degron on the substrate; "
                           "a poly-ubiquitin chain sends the substrate to the 26S proteasome, and ubiquitin is recycled.")
    bottom = report_figure(d, s, "thesis-mutation-label.png", fx, bottom + 0.1, fw,
                  "Thesis figure: a single substitution in a 28-residue tile, the effect matrix of replacement by position, and the label route "
                  "(delta PSI from measured PSI of mutant and wild type) against the prediction route, which never takes measured PSI as input.")
    # The five statements sit vertically centred against the two stacked figures on the right.
    d.text(s, L, 1.2, 5.3, bottom - 1.2, pts, size=15, space=8, anchor="middle", name="Problem statements")
    d.notes(s, """
[0:50] Protein bị phân huỷ có chọn lọc nhờ hệ ubiquitin–proteasome; degron là đoạn trình tự đóng vai trò tín hiệu cho quá trình đó (Varshavsky 2019; Koren và cộng sự 2018). Hình trên là sơ đồ khái niệm lấy nguyên từ Ch.2 của quyển báo cáo: E1 hoạt hoá ubiquitin, E2 mang, E3 nhận biết degron trên cơ chất, chuỗi poly-ubiquitin đưa cơ chất tới proteasome 26S. Chỉ cần đổi một amino acid, tín hiệu có thể yếu đi, mới xuất hiện hoặc đổi ngữ cảnh, và không thể suy ra từ tên amino acid.
Dữ liệu đo bằng GPS (Global Protein Stability profiling, Yen và cộng sự 2008) theo cách áp dụng của Zhang và cộng sự 2023: mỗi peptide 28 residue gắn vào reporter, tế bào được xếp vào sáu bin theo tỉ lệ GFP/DsRed, đếm đọc trong mỗi bin cho ra PSI từ 1 đến 6; PSI cao nghĩa là reporter ổn định hơn.
Hình dưới (lấy nguyên từ báo cáo): một ô đột biến là bộ ba (peptide, vị trí, amino acid thay thế); nhãn ΔPSI = PSI của đột biến trừ PSI của trình tự hoang dã; đường dự đoán chỉ nhận trình tự, không bao giờ nhận PSI đo được. ΔPSI dương nghĩa là reporter ổn định hơn, có thể phù hợp với việc degron yếu đi nhưng chưa xác định E3 hay cơ chế.
Bài toán: hồi quy liên tục trên một điểm cuối của thử nghiệm. Nói rõ phạm vi: không dự đoán E3 chịu trách nhiệm, không dự đoán half-life của protein nguyên chiếc, không suy luận lâm sàng.
Nguồn: luận văn, Mở đầu §1.1 (From Proteins to Regulated Degradation; The Specific Prediction Problem), Ch.2 hình ups-pathway và mutation-label; tài liệu [1]–[4] ở phần References.
""")

    # ---------------------------------------------------------------- 4 why
    s = d.slide("Why this is necessary: substitutions outnumber what any assay can measure", size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title: the illustration gets the space
    # The two peptide counts are drawn into necessity-combinatorial.png by hand; fail loudly if the thesis moves.
    for macro, drawn in (("nVthreeNPeptides", "235"), ("nTPeptides", "1,410")):
        if N(macro) != drawn:
            WARN.append(f"slide 4: necessity-combinatorial.png is drawn with {drawn}, but macro {macro} is now {N(macro)}; redraw it")
    d.text(s, L, 1.14, W, 0.28, "Broader applications of degron-stability (\u0394PSI) data",
           size=13, bold=True, color=MUTED, space=0, name="Motivation heading")
    cards4 = [
        (L, 4.10, BLUE, OUTLINE, 0.8,
         "1 \u00b7 Synthetic biology",
         "Engineered degron switches with tuned degradation rates to control protein levels.",
         "App synthetic"),
        (L + 4.30, 4.35, BLUE, OUTLINE, 0.8,
         "2 \u00b7 Targeted protein degradation (TPD)",
         "PROTACs & molecular glues: guide E3-ligase interfaces and flag resistance sites.",
         "App TPD"),
        (L + 8.85, 2.65, ORANGE, ORANGE, 1.4,
         "Thesis scope",
         "Predicts foundational \u0394PSI only \u2014 not drug design.",
         "App scope"),
    ]
    for cx, cw, hcol, lcol, lw, head, body, cname in cards4:
        d.box(s, cx, 1.44, cw, 0.98, fill=PALE, line=lcol, lw=lw, name=cname + " box")
        d.text(s, cx + 0.12, 1.49, cw - 0.24, 0.30, head, size=14, color=hcol, bold=True, space=0, name=cname + " heading")
        d.text(s, cx + 0.12, 1.80, cw - 0.24, 0.56, body, size=13, color=INK, space=0, name=cname + " body")
    d.picture(s, NECESSITY_IMG, L, 2.44, W, 4.52,
              "Left, a general argument: one 28-residue peptide has 28 positions, each with 19 possible substitutions, "
              "so 532 single-residue cases exist for that one peptide alone, before multiplying by every other protein in the cell. "
              "Right, a smaller inset of what this specific dataset actually measured: "
              f"the {N('nVthreeNPeptides')} saturated peptides measured almost exhaustively, the {N('nTPeptides')} scanned peptides "
              "with only one of nineteen substitutions measured per position, and everything else with none measured at all. "
              "Bottom: for an unmeasured peptide, which substitution is worth trying first?")
    d.notes(s, """
[0:45] Vì sao việc hiểu và dự đoán ΔPSI lại quan trọng? Mở đầu bằng bức tranh ứng dụng rộng hơn giải thích vì sao dữ liệu về mức độ thay đổi độ bền của degron có giá trị trong sinh học hiện đại:
- Thứ nhất, trong sinh học tổng hợp: giúp thiết kế các "công tắc sinh học" (degron nhân tạo) với tốc độ phân huỷ tinh chỉnh chính xác để chủ động kiểm soát nồng độ protein mục tiêu trong tế bào.
- Thứ hai, trong thiết kế thuốc phân huỷ protein mục tiêu (TPD) như PROTAC hay molecular glues: giúp gợi ý vùng bề mặt tương tác hiệu quả với E3 ligase và cảnh báo sớm các vị trí dễ phát sinh đột biến kháng thuốc.
(Nhấn mạnh ranh giới như ở slide trước: luận văn này không trực tiếp thiết kế thuốc mà giải bài toán nền tảng phía trước là dự đoán ΔPSI của thử nghiệm GPS.)

Lý do cốt lõi khiến chúng ta bắt buộc phải dùng mô hình tính toán nằm ở bài toán số lượng tổ hợp trên hình:
- Lập luận tổng quát (bên trái hình): chỉ riêng MỘT đoạn peptide dài 28 amino acid, mỗi vị trí có 19 cách thay thế sang amino acid khác, nghĩa là chỉ một đoạn ngắn đã có 28 × 19 = 532 trường hợp đột biến đơn có thể xảy ra. Nhân con số này với hàng nghìn protein khác trong tế bào thì không gian đột biến là cực kỳ khổng lồ. Đây là tính chất chung của MỌI sàng lọc đột biến, không riêng bộ dữ liệu của đề tài.
- Bằng chứng cụ thể (khung nhỏ bên phải, nền xám nhạt): ngay cả bộ dữ liệu thực nghiệm lớn và tốt nhất hiện có cho bài toán này (của Zhang và cộng sự, 2023) cũng chỉ đo gần kín được 235 peptide bão hoà (tập phát triển W), thêm 1.410 peptide quét (nguồn giữ lại T — mỗi vị trí chỉ thử đúng 1 trên 19 cách đổi), còn tuyệt đại đa số các peptide khác đều chưa được đo trường hợp nào.
Điểm cần nhấn khi chuyển từ bên trái sang bên phải: khoảng trống không nằm ở việc đo chưa kỹ một peptide cụ thể, mà ở việc có quá ít peptide được đo đầy đủ — thí nghiệm không thể chạy kịp quy mô tổ hợp.
Câu hỏi nghiên cứu (dưới cùng hình): với một peptide chưa từng được đo, đột biến nào đáng để phòng thí nghiệm ưu tiên thử trước? Đó là chỗ đề tài bước vào — dự đoán bằng tính toán thay vì phải đo hết mọi trường hợp.
Giới hạn phải nói kèm: việc xếp hạng chỉ được đo bằng mức thu hồi hit trong một replay hồi cứu cùng ngân sách (slide 13), không đo tiết kiệm phòng thí nghiệm thực; đề tài không suy luận lâm sàng.
Nếu hội đồng hỏi quy mô proteome thật: repo CÓ đo (sàng peptidome 360.724 tile đo được trên 18.536 protein; 116.702 tile là degron ở PSI ≤ 3,0 — research/variant-coverage-2026-10-15), nhưng các số đó KHÔNG có trong quyển. Trả lời miệng và nói rõ đó là đo ngoài phạm vi quyển.
Chuyện rò rỉ dữ liệu và chia fold theo nhóm protein không đặt ở slide này: xem slide 5 (thực hành đánh giá) và slide 6 (nguyên tắc khoá bài kiểm tra).
Câu hỏi nghiên cứu bản đầy đủ nằm trong báo cáo: dự đoán tốt đến đâu hiệu ứng liên tục của một thay thế trên một điểm cuối của thử nghiệm, khi so sánh độ phủ nhãn, biểu diễn, head và thích nghi dưới cùng một cách đánh giá theo nhóm protein.
Số liệu peptide trên hình (235, 1.410) lấy từ macro nVthreeNPeptides, nTPeptides của quyển; 532 = 28×19 là số học cố định, không phải macro.
Nguồn: Mở đầu §1.1 (Mutation Measurements and Their Limits), §1.2; Ch.2 (dựng nhãn, tile 28 residue); Ch.4 §4.2; tài liệu [4] (Zhang và cộng sự 2023). Sơ đồ: presentation/assets/slides/necessity-combinatorial.png, vẽ trong Figma (file gxC1ZbIyZeAQnUre0Mxywc, node 10:2), tiếng Anh, font K2D.
""")

    # ---------------------------------------------------------------- 5 prior work
    s = d.slide("Prior work: what exists, what is missing, what this thesis adds", size=26)
    tx, tw = L, 7.75
    c1w, c2w = 3.1, tw - 3.1
    d.text(s, tx, 1.2, c1w, 0.35, "Study", size=15, color=MUTED, bold=True, name="Study heading")
    d.text(s, tx + c1w + 0.1, 1.2, c2w - 0.1, 0.35, "What it provides, and why it is here", size=15, color=MUTED, bold=True, name="Provides heading")
    # Five studies only: the label source, the nearest predictor of this task, a neighbouring task,
    # the closest architecture, and the evaluation hazard this thesis designs against.
    studies = [
        (f"Zhang et al. 2023 {cite('zhang2023')}", "Label source \u00b7 proteome-wide internal degron map",
         "GPS screen of internal degrons. This thesis takes its 28-residue tiles and PSI labels from here."),
        (f"Voutsinos et al. 2026 {cite('voutsinos2026')}", "Nearest predictor \u00b7 human cytosolic degron map, PAP",
         "A CNN of peptide abundance, with variant effect read as mutant minus wild type."),
        (f"Zheng et al. 2024 {cite('zheng2024')}", "Neighbouring task \u00b7 MetaDegron",
         "Predicts which E3 ligase targets a degron, not how far one substitution moves PSI."),
        (f"Alpine2048 2026 {cite('degformer')}", "Closest architecture \u00b7 Degformer, code only, not peer-reviewed",
         "A transformer peptide predictor. Its released checkpoint already saw most of our cells."),
        (f"Bernett et al. 2024 {cite('bernett2024')}", "Evaluation hazard \u00b7 data leakage in biological ML",
         "Similar sequences on both sides of a split inflate scores. Hence folds by protein group here."),
    ]
    rh, gap, y0 = 0.935, 0.12, 1.6
    for i, (who, topic, what) in enumerate(studies):
        y = y0 + i * (rh + gap)
        d.box(s, tx, y, tw, rh, name=f"Study row {i + 1}")
        d.text(s, tx + 0.08, y + 0.02, c1w - 0.1, rh - 0.04,
               [[(who, {"bold": True, "color": BLUE, "size": 14})], [(topic, {"color": MUTED, "size": 11})]],
               size=14, space=0, anchor="middle", name=f"Study {i + 1}")
        d.text(s, tx + c1w + 0.1, y + 0.02, c2w - 0.18, rh - 0.04, what, size=13, anchor="middle", name=f"Provides {i + 1}")
    rx, rw = tx + tw + 0.2, W - tw - 0.2
    d.box(s, rx, 1.2, rw, 2.55, line=ORANGE, lw=1.4, name="Missing box")
    d.text(s, rx + 0.12, 1.25, rw - 0.24, 0.4, "Still missing", size=17, color=ORANGE, bold=True, name="Missing heading")
    d.text(s, rx + 0.12, 1.68, rw - 0.24, 2.05, [
        "Scores from different endpoints and datasets are not on a common footing.",
        "No study targets this reporter endpoint with a matched adapted-vs-frozen comparison.",
        "Evaluation guidance is general; this endpoint needs a concrete design.",
    ], size=12, bullet=True, space=5, name="Missing list")
    d.box(s, rx, 3.9, rw, 2.95, fill="E6F1FA", line=BLUE, name="Thesis box")
    d.text(s, rx + 0.12, 3.95, rw - 0.24, 0.4, "This thesis", size=17, color=BLUE, bold=True, name="Thesis heading")
    d.text(s, rx + 0.12, 4.38, rw - 0.24, 2.45, [
        "One endpoint, one task: \u0394PSI regression for every substitution of a 28-residue peptide.",
        "LoRA against a frozen control on identical data, folds and seeds, with the cost.",
        "Protein-group folds, group-bootstrap intervals and a held-out source scored once; failed controls kept.",
    ], size=12, bullet=True, space=5, name="Thesis list")
    d.notes(s, """
[1:15] Chuỗi lập luận: công trình trước làm được gì, còn thiếu gì, đề tài làm gì. Slide chỉ giữ NĂM nghiên cứu, mỗi dòng đúng một vai trò, đọc từ trên xuống.
1. Zhang và cộng sự 2023 — nguồn nhãn. Sàng GPS degron nội tại trên toàn proteome; tile 28 residue và giá trị PSI của đề tài lấy từ đây. Không có dòng này thì không có bài toán.
2. Voutsinos và cộng sự 2026 — mô hình dự đoán gần nhất. PAP là CNN dự đoán độ phong phú peptide, xét tác động biến thể bằng hiệu mutant trừ WT. Đây là đối thủ trực tiếp, và slide dự phòng có số đo: ridge thắng ΔPAP đóng băng trên benchmark giới hạn.
3. Zheng và cộng sự 2024, MetaDegron — bài toán lân cận. Dự đoán E3 ligase nào nhắm vào degron, không phải một thay thế làm PSI dịch bao nhiêu. Để ở đây để nói rõ: có mô hình dự đoán degron, nhưng câu hỏi khác.
4. Degformer (Alpine2048, 2026) — kiến trúc gần nhất. Transformer dự đoán peptide. Checkpoint công bố đã thấy phần lớn ô của mình trong tệp huấn luyện của nó, nên điểm cao của nó không phải ngoài mẫu; chi tiết ở slide dự phòng.
5. Bernett và cộng sự 2024 — rủi ro đánh giá. Trình tự giống nhau ở hai phía của phép chia làm điểm số lạc quan. Đây là lý do fold chia theo nhóm protein, không chia theo ô.
Điểm còn thiếu: điểm cuối và tập dữ liệu khác nhau nên điểm báo cáo không đặt trên cùng một nền; chưa có so sánh ghép cặp LoRA với bản đóng băng trên điểm cuối này; với điểm cuối này cần một thiết kế đánh giá cụ thể: chia theo nhóm protein, đối chứng ghép cặp, tập kiểm tra không bị đụng tới.
Nếu hội đồng hỏi "sao không có X?" — slide cố ý thu từ tám dòng còn năm, mỗi dòng một vai trò; những công trình sau vẫn ở trong quyển, chỉ không lên slide:
- Larsen và cộng sự 2025 (degron của yếu tố phiên mã, preprint): bản đồ thực nghiệm thứ ba, và quyển xếp nó là nguồn chỉ dùng cho nghiên cứu, KHÔNG nhập tự động vào train (Ch.3 bảng nguồn). Nói rõ như vậy nếu được hỏi, đừng để hiểu là nguồn nhãn.
- DEGRONOPEDIA (Szulc và cộng sự 2024) và DegronMD (Xu và cộng sự 2023): tài nguyên web chú giải và dự đoán degron, không phải mô hình cho bài toán ΔPSI.
- ESM-2 (Lin và cộng sự 2023) và LoRA (Hu và cộng sự 2022): là công cụ, không phải công trình về bài toán này; chúng xuất hiện ở slide 6 nơi đề xuất phương pháp.
- DOME (Walsh và cộng sự 2021): hướng dẫn báo cáo chung; quyển có bảng DOME đầy đủ ở Ch.3. Slide giữ Bernett vì đó là bằng chứng trực tiếp cho cách chia fold.
Lưu ý: kết hợp pLM với CNN tự nó không phải đóng góp mới; luận văn nói rõ điều này. Em cũng không nói các công trình trên chưa từng dự đoán tác động biến thể.
Nguồn: Mở đầu §1.2 (What Existing Studies Establish; Variant Effects, Shared Data and Evaluation Practice); Ch.3 bảng nguồn dữ liệu; Phụ lục B (audit MetaDegron).
""")

    # ---------------------------------------------------------------- 6 proposal
    s = d.slide("Proposal: a wider label range, an adapted encoder, a locked test", size=26)
    cx = [(L, 1.85), (L + 2.0, 4.1), (L + 6.55, 4.95)]
    d.text(s, cx[1][0], 1.32, cx[1][1], 0.6, [[("Baseline recipe", {"bold": True, "color": MUTED, "size": 17})],
                                               [("early studies of this project", {"color": MUTED, "size": 11})]], size=17, space=0, name="Baseline heading")
    d.text(s, cx[2][0], 1.5, cx[2][1], 0.4, "Proposed recipe", size=17, color=BLUE, bold=True, name="Proposed heading")
    rows6 = [
        ("Training labels", f"Restricted range: WT PSI ≤ 4 only (GPS data {cite('zhang2023', 'zhang2023data')})", f"Full WT-PSI range: {N('nVthreeNPeptides')} peptides, {N('nVthreeNCells')} mutation cells; UniProt sequences {cite('uniprot2023')}"),
        ("Model", f"Ridge regression {cite('hoerl1970')} on 180 sequence features", f"ESM-2 35M {cite('lin2023esm')} with LoRA adapters {cite('hu2022lora')}; ridge with ±5 context kept as the locked reference"),
        ("Evaluation", "Restricted benchmark of 91 peptides", f"Protein-group folds (MMseqs2 {cite('steinegger2017')}) on W; held-out source T scored once"),
        ("Output", "Raw ΔPSI score", "ΔPSI and calibrated class probabilities"),
    ]
    rh6, y6 = 0.74, 1.95
    for i, (lab, a, b) in enumerate(rows6):
        y = y6 + i * (rh6 + 0.1)
        d.text(s, cx[0][0], y, cx[0][1], rh6, lab, size=16, bold=True, color=BLUE, anchor="middle", name=f"Row label {i + 1}")
        d.box(s, cx[1][0], y, cx[1][1], rh6, name=f"Baseline {i + 1}")
        d.text(s, cx[1][0] + 0.1, y + 0.04, cx[1][1] - 0.2, rh6 - 0.08, a, size=14, anchor="middle", name=f"Baseline text {i + 1}")
        d.box(s, cx[2][0], y, cx[2][1], rh6, fill="E6F1FA", line=BLUE, name=f"Proposed {i + 1}")
        d.text(s, cx[2][0] + 0.1, y + 0.04, cx[2][1] - 0.2, rh6 - 0.08, b, size=14, anchor="middle", name=f"Proposed text {i + 1}")
        d.arrow(s, cx[1][0] + cx[1][1] + 0.03, y + rh6 / 2, cx[2][0] - 0.03, y + rh6 / 2)
    principles = [
        ("1 · Cover the label range", "Train on high as well as low WT PSI."),
        ("2 · Adapt with a control", "LoRA against a frozen encoder, same data and seeds."),
        ("3 · Lock the test", "Group folds, and a plan fixed before T is scored."),
    ]
    pw = (W - 2 * 0.25) / 3
    for i, (h, b) in enumerate(principles):
        x = L + i * (pw + 0.25)
        d.box(s, x, 5.5, pw, 1.3, name=f"Principle {i + 1} box")
        d.text(s, x + 0.12, 5.55, pw - 0.24, 0.45, h, size=17, bold=True, color=TEAL, name=f"Principle {i + 1} heading")
        d.text(s, x + 0.12, 6.0, pw - 0.24, 0.75, b, size=15, name=f"Principle {i + 1} body")
    d.notes(s, """
[1:00] Đề xuất, trình bày theo kiểu trước và sau. Bên trái là công thức cơ sở của các nghiên cứu đầu: chỉ huấn luyện trên peptide có WT PSI ≤ 4, hồi quy ridge trên 180 đặc trưng trình tự, đánh giá trên benchmark hạn chế 91 peptide, đầu ra là điểm ΔPSI thô.
Bên phải là công thức đề xuất: huấn luyện trên toàn dải WT PSI (235 peptide, 122.412 ô đột biến); ESM-2 35M với adapter LoRA, giữ ridge ngữ cảnh ±5 làm tham chiếu khoá; chia fold theo nhóm protein, nguồn giữ lại T chỉ chấm một lần; đầu ra là ΔPSI cùng xác suất đã hiệu chuẩn.
Ba nguyên tắc: (1) phủ rộng dải nhãn; (2) thích nghi encoder nhưng luôn có đối chứng đóng băng cùng dữ liệu, fold, seed; (3) tách nhóm protein và khoá giao thức trước khi chấm T. Ba slide kết quả sau đó bám đúng ba nguyên tắc này.
Các câu hỏi nghiên cứu RQ1–RQ6 nằm trong quyển báo cáo, không đưa lên slide.
Công thức cơ sở là công thức của các nghiên cứu đầu của chính dự án này (hồi quy ridge, Hoerl và Kennard 1970), không phải một phương pháp đã công bố; nhãn từ Zhang và cộng sự 2023 (dữ liệu Mendeley v2), trình tự từ UniProt 2023, ESM-2 theo Lin và cộng sự 2023, LoRA theo Hu và cộng sự 2022, cụm protein bằng MMseqs2 (Steinegger và Söding 2017).
Nguồn: Mở đầu §1.2 (Research Questions), Ch.3 §3.1; tài liệu [4], [7], [14], [15], [17]–[19].
""")

    # ---------------------------------------------------------------- 7 flowchart
    s = d.slide("Methodology: the whole training pipeline in three parts", size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title, as on slides 8-10
    d.picture(s, OVERVIEW_IMG, L, 1.1, W, 5.8,
              "Training pipeline on one rail, read left to right, with seven numbered stops in three parts. "
              "a, data: public GPS assay, read counts to PSI, the delta PSI label, protein groups and outer folds. "
              "b, development on W: nested cross-validation over seeds and outer folds, frozen-feature and matched-adaptation recipes, out-of-fold predictions. "
              "c, final training: protocol locked first, refit on all of W, calibrated final model. "
              "The held-out source T leaves the rail at stop four onto a dashed second rail below, never fits, selects or calibrates, and is scored once at the end.")
    d.notes(s, """
[0:30] Toàn bộ quá trình huấn luyện gồm ba phần a, b, c; mỗi phần có một slide chi tiết sau đây.
Phần a, dữ liệu: thử nghiệm GPS công khai của Zhang và cộng sự (2023), đổi số đếm đọc thành PSI rồi ΔPSI, gom nhóm protein và tách nguồn giữ lại T (nét đứt) khỏi tập phát triển W.
Phần b, phát triển lồng nhau trên W: lặp theo seed 17, 29, 43 và năm fold ngoài; hai họ công thức (ridge trên đặc trưng đóng băng, và thích nghi ESM-2 35M có LoRA); refit rồi dự đoán ngoài fold cho mọi ô của W.
Phần c, huấn luyện cuối, đúng một lần trên toàn bộ W: khoá giao thức trước, refit, gộp seed, bộ hiệu chuẩn ba lớp, model cuối; T (nét đứt) chỉ chấm một lần sau huấn luyện và không bao giờ vào việc fit, chọn hay hiệu chuẩn.
Chữ trong hình tổng thể nhỏ khi chiếu; các chi tiết đọc trên ba slide sau.
Nguồn: Ch.3 §3.1 (hình research pipeline, nested evaluation), Ch.4 §4.2. Sơ đồ: presentation/assets/slides/training-overview-rail.{html,svg,png}, sinh bằng presentation/build_training_overview_rail.py. Đọc theo đường ray từ trái sang phải, bảy chặng; T rẽ xuống ray nét đứt ở chặng 4.
""")

    # ---------------------------------------------------------------- 8 phase 1
    diagram_slide(d, "A \u00b7 Data collection and processing", "training-a-lanes.png",
                  "Landscape diagram of zone A: public GPS assay, read counts to PSI, the delta PSI label, protein groups and splits, then the held-out source T and the development set W.", """
[1:45, khoảng 25 giây mỗi bước] Giai đoạn 1, dữ liệu.
Bước 1: nhãn đến từ các thử nghiệm GPS của Zhang và cộng sự (2023) trên Mendeley Data phiên bản 2 (CC BY 4.0), cùng trình tự UniProt; phiên bản, giấy phép và băm tệp đều được ghi lại trong sổ nguồn gốc dữ liệu.
Bước 2: PSI là chỉ số trung bình theo trọng số bin của sáu bin; tham chiếu WT là trung vị PSI của các ô đồng nghĩa trong cùng nửa nhân bản, ΔPSI là trung bình của hai nửa.
Bước 3: tách tập phát triển W (235 peptide, 122.412 ô đột biến) và nguồn giữ lại T (1.410 peptide) cùng phòng thí nghiệm, không có chồng lấn nhóm protein được ghi nhận với W, nhưng đã được khảo sát ở công việc trước.
Bước 4: phân cụm tương đồng bằng MMseqs2 cho 221 nhóm protein; năm fold ngoài cố định dùng chung cho mọi công thức, mỗi nhóm nằm trọn trong huấn luyện hoặc kiểm tra.
Chi tiết không còn trên hình:
- Tế bào được sắp vào sáu bin theo tỉ số GFP/DsRed.
- QC: ít nhất 10 đọc mỗi ô và 10 ô đồng nghĩa hợp lệ mỗi nửa; không có ngưỡng PSI, không loại peptide theo độ bền của WT.
- Mỗi peptide tối đa 28 × 19 = 532 ô; sự kiện là ΔPSI ≥ +1 hoặc ≤ −1.
- Nhóm: cụm MMseqs2 cov80 trên UniProt, gộp thêm hit cov50 và trình tự trùng khít; chia nhóm bên trong riêng cho seed 17, 29, 43.
- PSI(WT) của 235 peptide: 91 (≤ 3), 85 (3–4], 36 (4–5], 23 (> 5).
- Hình tế bào, máy phân loại và máy giải trình tự do Figma AI tạo, chỉ để minh hoạ.
Nguồn: Ch.4 §4.2 (Data, Models and Protocol), data/README.md; macro nVthreeNPeptides, nVthreeNCells, nVthreeNGroups, nTPeptides.
""")

    # ---------------------------------------------------------------- 9 phase 2
    diagram_slide(d, "B \u00b7 Nested development on W", "training-b-lanes.png",
                  "Landscape diagram of zone B: model input, a loop over seeds and outer folds with training eligibility by arm, frozen-feature and matched-adaptation recipes, a refit, and out-of-fold predictions for every W cell.", """
[1:45] Giai đoạn 2, phát triển lồng nhau trên W.
Bước 5: đầu vào là tile WT và tile đột biến, cùng 60 giá trị phụ (one-hot WT và amino acid thay thế, thành phần peptide); ridge dùng thêm ngữ cảnh có thứ tự ±5 residue. PSI đo được chỉ dùng làm nhãn, điều kiện huấn luyện và phân tầng chẩn đoán, không bao giờ là đặc trưng.
Bước 6: các công thức đi theo cặp ghép: ridge, ESM-2 35M đóng băng và ESM-2 35M với LoRA, mỗi loại ở arm B (WT PSI ≤ 4) và arm D (toàn dải). Frozen và LoRA dùng chung dữ liệu, fold, seed, head 64 đơn vị.
Bước 7: vòng trong: trong mỗi tập huấn luyện ngoài, một lần chia nhóm bên trong chọn độ mạnh ridge và số epoch (tối đa 20, patience 4) theo MSE; sau đó huấn luyện mới và chấm tập kiểm tra ngoài chưa bị đụng tới.
Bước 8: năm fold × ba seed cho dự đoán ngoài fold, lấy trung bình theo seed; bộ hiệu chuẩn ba lớp được fit không dùng fold kiểm tra; chỉ số chính là MAE vĩ mô theo peptide, thứ cấp là Precision@10 và Brier; bootstrap theo nhóm 5.000 lần. Lưu ý trung thực: ba seed dùng chung một phân hoạch ngoài.
Chi tiết không còn trên hình:
- Encoder ESM-2 35M: 12 lớp, hidden 480, 20 head, đóng băng; LoRA hạng 8, alpha 16 trên query và value.
- Đầu vào gộp 1.020 giá trị (480 tại vị trí đột biến, 480 trung bình, 60 đặc trưng trình tự); head Linear 1020→64, ReLU, dropout 0,2, Linear 64→1.
- 249.729 trọng số học được = 184.320 LoRA + 65.409 head, trên 33.763.171 trọng số encoder.
- Ridge: Δ vị trí và Δ trung bình, PCA-64, 60 đầu vào trình tự, có hoặc không ngữ cảnh W5; hệ số phạt chọn trong {0,1; 1; 10; 100; 1000}; 36 công thức mỗi seed và fold.
- Frozen và LoRA: AdamW 1e-4, weight decay 0,01, batch 8, FP32, clip 1.
Nguồn: Ch.3 §3.1 (campaign methods), Ch.4 §4.2; macro nTAdapterRank, nTAdapterAlpha.
""")

    # ---------------------------------------------------------------- 10 phase 3
    diagram_slide(d, "C \u00b7 Final training and the locked test", "training-c-lanes.png",
                  "Landscape diagram of zone C: protocol locked first, final refit on all of W, seed ensemble, three-class calibrator, final model, and the held-out source T scored once after training.", """
[1:45] Giai đoạn 3, huấn luyện cuối và bài kiểm tra bị khoá.
Bước 9: kế hoạch phân tích, các công thức, điểm cuối, hai đối chiếu và cách tính khoảng tin cậy được ghi lại (kèm băm của chính bản kế hoạch) trước khi có bất kỳ dự đoán nào trên T. Arm D được chỉ định khi khoá replay: sau khi biết kết quả phát triển trên W nhưng trước mọi kết quả chuyển giao của các model so sánh; nó được chọn để khớp với ridge toàn dải chứ không phải vì sai số phát triển thấp hơn.
Bước 10: cả LoRA-D và frozen-D huấn luyện lại từ ESM-2 35M trên toàn bộ W, ba seed; số epoch là trung vị năm fold của chính seed đó (hai epoch cho mỗi seed LoRA-D), không có tập validation; bộ hiệu chuẩn chỉ fit trên dự đoán ngoài fold của W. Dự đoán trên W lúc này là trong mẫu nên chỉ để chẩn đoán.
Bước 11: T chấm đúng một lần; hai đối chiếu đã ghi trước: LoRA-D với bản đóng băng cùng điều kiện và với ridge W5-D khoá. T đã khảo sát trước nên đây là post-hoc transfer.
Bước 12: replay cùng ngân sách: mọi phương pháp cùng số lượt chọn, so với chọn ngẫu nhiên; ba checkpoint, bộ hiệu chuẩn và băm nguồn gốc được ghi vào model card.
Chi tiết không còn trên hình:
- ESM-2 35M ghim ở revision 6fbf070e65b0; LoRA hạng 8, alpha 16.
- Số epoch: LoRA 2/2/2, frozen 1/2/2; khoảng 12,8 phút mỗi epoch LoRA trên một GPU RTX 5060 Laptop.
- Mỗi checkpoint 1.016.583 byte; bộ hiệu chuẩn là hồi quy logistic đa thức, hash 4a982bb2.
- Nhãn thật trên 122.412 ô của W: 1.577 · 108.782 · 12.053.
- Trục gộp seed và các đường xác suất trên hình là sơ đồ minh hoạ, không phải số đo.
Nguồn: Ch.3 §3.1 (Final Refit and Locked Transfer Protocol), Ch.4 (Equal-Budget Retrospective Prioritisation); macro nPrioritySelections, nTModelCount.
""")

    # ---------------------------------------------------------------- 12 result 1
    s = d.slide("Result 1 \u00b7 Full-range training and LoRA lower development error", size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title: the report figure gets the space
    report_figure(d, s, "fig-campaign-core.png", L, 1.3, 7.3,
                  "Report figure: matched adaptation evidence on W. (a) Ensemble peptide-macro MAE of frozen and LoRA recipes in arms B and D, with the individual seeds; "
                  "(b) paired LoRA minus frozen MAE differences with adjusted 98.75% intervals, both below zero.",
                  "Matched adaptation evidence (a: ensemble and single-seed MAE; b: paired LoRA \u2212 frozen difference, adjusted 98.75% CI). "
                  f"Peptide-macro MAE: mean absolute \u0394PSI error within each peptide, then averaged over peptides; lower is better. Intervals: protein-group bootstrap {cite('efron1979')}. "
                  "The seeds share the outer folds and are not independent cohorts.")
    d.text(s, L, 5.8, 7.3, 0.95,
           "Also in the report, not shown: richer frozen encoders and cross-endpoint pre-training change the error less than label coverage does (RQ2, RQ3).",
           size=12, color=MUTED, name="Other questions")
    d.text(s, 8.45, 1.3, 3.97, 5.55, [
        [("Reference. ", {"bold": True, "color": BLUE}),
         (f"Predicting no effect gives MAE {N('nCampaignZero')}. LoRA-D removes {F('nCampaignSkillLoraD') * 100:.1f}% of that error, frozen-D {F('nCampaignSkillFrozenD') * 100:.1f}%; in the most stable stratum (WT PSI above 5) no recipe beats it.", {})],
        [("Coverage. ", {"bold": True, "color": BLUE}),
         (f"Ridge MAE falls from {N('nVthreeRidgeB')} to {N('nVthreeRidgeD')} when training spans the full WT-PSI range.", {})],
        [("Adaptation. ", {"bold": True, "color": BLUE}),
         ("LoRA beats its matched frozen control in both arms; adjusted paired intervals support both gains.", {})],
        [("Ranking. ", {"bold": True, "color": BLUE}),
         (f"Positive-event AUROC of LoRA-D is {N('nCampaignLoraAucD')}, a secondary metric.", {})],
        [("Not uniform. ", {"bold": True, "color": ORANGE}),
         (f"LoRA-D is not better than LoRA-B ({N('nArmDelta')} MAE).", {})],
        [("Cost. ", {"bold": True, "color": ORANGE}),
         (f"{N('nTLatLora')} s per tile on a CPU for LoRA, against {N('nTLatRidge')} ms for the calibrated ridge.", {})],
    ], size=13, space=8, name="Result 1 analysis")
    d.notes(s, """
[1:15] Kết quả 1, trên tập phát triển W, dự đoán ngoài fold. Hình lấy nguyên từ quyển báo cáo (Ch.4, RQ4 matched adaptation): (a) MAE của bản trung bình ba seed (chấm) và từng seed riêng (dấu x) cho encoder đóng băng và LoRA ở arm B và D, cùng dữ liệu, fold và seed; (b) hiệu LoRA trừ đóng băng ở mỗi arm với khoảng tin cậy 98,75% đã hiệu chỉnh, đều nằm dưới 0.
Chỉ số chính là MAE vĩ mô theo peptide (sai số tuyệt đối của ΔPSI tính trong từng peptide rồi lấy trung bình trên các peptide); khoảng tin cậy bằng bootstrap theo nhóm protein (Efron 1979). Mốc tham chiếu bắt buộc: dự đoán "không hiệu ứng" cho MAE 0,4369 trên W; LoRA-D loại bỏ 16,5% sai số đó, frozen-D 10,7%, và ở tầng ổn định nhất (WT PSI > 5) không recipe nào thắng mốc này. Xếp hạng sự kiện dương là chỉ số thứ cấp (AUROC của LoRA-D 0,8536).
Phân tích: (1) Độ phủ nhãn: ridge giảm MAE từ 0,4336 xuống 0,4078 khi huấn luyện toàn dải; lợi ích tập trung ở vùng WT PSI cao và chưa tách được ảnh hưởng của vùng WT-PSI khỏi ảnh hưởng của protein mang nó. (2) Thích nghi: LoRA thấp hơn bản đóng băng ở cả hai arm, khoảng ghép cặp đã hiệu chỉnh ủng hộ cả hai mức giảm; cả ba seed đều cải thiện. (3) Không đồng đều: LoRA-D không tốt hơn LoRA-B (chênh +0,0013). (4) Chi phí: LoRA 39,1 s mỗi tile trên CPU so với 20,2 ms của ridge hiệu chuẩn; fine-tune toàn bộ chưa được đánh giá.
Đây là bằng chứng phát triển trên dữ liệu đã dùng để thiết kế, chưa phải kiểm chứng độc lập.
Các câu hỏi RQ2 (biểu diễn, head) và RQ3 (tiền huấn luyện khác điểm cuối) có trong quyển báo cáo, không trình bày chi tiết: encoder đóng băng lớn hơn và nhãn từ điểm cuối khác thay đổi sai số ít hơn độ phủ nhãn.
Nguồn: Ch.4 RQ1 (macro nVthreeRidgeB/D), RQ4 (nCampaignFrozenB/D, nCampaignLoraB/D, nCampaignZero, nCampaignSkillLoraD/FrozenD, nCampaignLoraAucD, nArmDelta, nTLatLora, nTLatRidge), Bảng campaign-core; tài liệu [20].
""")

    # ---------------------------------------------------------------- 13 result 2
    s = d.slide("Result 2 \u00b7 Held-out source: both contrasts won, one stratum lost", size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title: two report figures need the height
    FW = 7.75
    report_figure(d, s, "fig-transfer-contrasts.png", L, 1.1, FW,
                  "Report figure: transfer error on the held-out source T and the two prespecified paired contrasts, both negative, favouring LoRA-D.")
    report_figure(d, s, "fig-transfer-strata.png", L, 4.0, FW,
                  "Report figure: error by measured wild-type PSI stratum, and LoRA-D minus the zero predictor with adjusted intervals; the stratum above PSI 5 lies above zero.")
    cx, cw = L + FW + 0.2, W - FW - 0.2
    d.box(s, cx, 1.2, cw, 1.85, name="Contrast box")
    d.text(s, cx + 0.1, 1.24, cw - 0.2, 0.55, "Two prespecified contrasts, both favour LoRA-D", size=13, color=BLUE, bold=True, name="Contrast heading")
    d.text(s, cx + 0.1, 1.8, cw - 0.2, 1.23, [
        f"{N('nTDeltaFrozen')} MAE vs matched frozen control",
        f"{N('nTDeltaWfive')} MAE vs locked ridge",
        f"MAE {N('nTLoraMae')} vs {N('nTZeroMae')} for predicting no effect: {F('nTSkillLora') * 100:.1f}% of that error removed",
    ], size=12, bullet=True, space=3, name="Contrast list")
    d.box(s, cx, 3.15, cw, 1.3, name="Probability box")
    d.text(s, cx + 0.1, 3.19, cw - 0.2, 0.35, "Ranking and probabilities", size=13, color=BLUE, bold=True, name="Probability heading")
    d.text(s, cx + 0.1, 3.55, cw - 0.2, 0.88,
           f"Positive AUROC {N('nTLoraAuc')}. Three-class Brier {N('nTWfiveBrier')} \u2192 {N('nTLoraBrier')} (ridge \u2192 LoRA-D), yet positive-event ECE rises {N('nTWfiveEce')} \u2192 {N('nTLoraEce')}.",
           size=12, name="Probability text")
    d.box(s, cx, 4.55, cw, 2.3, line=ORANGE, lw=1.4, name="Negative result box")
    d.text(s, cx + 0.1, 4.59, cw - 0.2, 0.35, "Where it fails", size=13, color=ORANGE, bold=True, name="Negative heading")
    d.text(s, cx + 0.1, 4.95, cw - 0.2, 1.88, [
        f"WT PSI above 5: predicting no effect beats LoRA-D by {N('nTGtFiveDelta')} (adjusted interval {N('nTGtFiveCI')}); mechanism unresolved.",
        "A test fixed in advance rejects sequence similarity as the cause.",
        "T was examined before: post-hoc transfer.",
    ], size=12, bullet=True, space=3, name="Negative text")
    d.notes(s, """
[1:30] Kết quả 2, hai hình lấy nguyên từ báo cáo (Ch.4, transfer-refit): hình trên là MAE trên T và hai đối chiếu đã ghi trước, hình dưới là sai số theo tầng WT PSI. Trên nguồn giữ lại T (1.410 peptide), refit trên toàn bộ W và chấm đúng một lần. LoRA-D đạt MAE 0,3470, bản đóng băng 0,3875, ridge W5-D 0,3991. Cả hai đối chiếu đã ghi trước đều nghiêng về thích nghi: −0,0405 so với bản đóng băng và −0,0522 so với ridge.
Kết quả âm em giữ nguyên: ở stratum ổn định nhất (WT PSI > 5), dự đoán "không hiệu ứng" có MAE thấp hơn LoRA-D 0,0152, khoảng đã hiệu chỉnh [0,0051; 0,0260] nằm hoàn toàn trên 0; cơ chế chưa xác định. Một phép kiểm định ghi trước loại trừ độ giống trình tự với peptide huấn luyện làm lời giải thích, trong dải đồng nhất hẹp của tập này (0,143–0,357) và chỉ cho đồng nhất cục bộ.
Xếp hạng và xác suất trên T (Ch.4, đoạn Probabilities): AUROC dương 0,9083; Brier ba lớp giảm 0,1291 → 0,1100 (ridge → LoRA-D) nhưng sai số hiệu chuẩn sự kiện dương tăng 0,0384 → 0,0523, nên một điểm tổng hợp không đủ để kết luận xác suất dùng được. So với dự đoán "không hiệu ứng" (MAE 0,4024), LoRA-D loại bỏ 13,8% sai số trên T.
T đã được khảo sát ở các phân tích trước nên đây là post-hoc transfer, không phải kiểm chứng độc lập. Bootstrap điều kiện theo dự đoán đã fit, không gồm bất định huấn luyện; ba seed chung một phân hoạch ngoài.
Nguồn: Ch.4 RQ5 (macro nTLoraMae, nTFrozenMae, nTWfiveMae, nTDeltaFrozen, nTDeltaWfive, nTGtFiveDelta, nTGtFiveCI, nTIdentityMin/Max); Bảng giới hạn (tab:transfer-limits).
""")

    # ---------------------------------------------------------------- 14 result 3
    s = d.slide("Result 3 \u00b7 One selection budget, more measured hits", size=26)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)  # compact title: the report figure gets the space
    report_figure(d, s, "fig-priority-budget.png", L, 1.3, 7.1,
                  "Report figure: positive-hit budget curves from the stored out-of-fold replay. Left: mean hits per peptide; right: mean recall; both against selections per peptide on a log axis. "
                  "LoRA-D and LoRA-B lie above ridge W5-D and frozen-D; random expectation is far below.",
                  "Positive-hit budget curves from the stored OOF replay (log axis). Bands: 95% group-bootstrap intervals of each LoRA-D or W5-D curve, not of their difference; "
                  "grey band: 95% conditional random-allocation variation.")
    d.card(s, 8.2, 1.3, 4.22, 2.9, "Same budget of " + N("nPrioritySelections") + " selections",
           [f"LoRA-D recovers {N('nPriorityLoraHits')} measured stabilising mutations, ridge {N('nPriorityWfiveHits')}, random choice {N('nPriorityRandomHits')} expected.",
            f"Positive Precision@10: {N('nPriorityLoraPrecision')}% against {N('nPriorityWfivePrecision')}% (ridge) and {N('nPriorityRandomPrecision')}% (random).",
            f"Gain over ridge: {N('nPriorityDeltaWfive')} points, adjusted 97.5% interval {N('nPriorityWfiveCI')}."],
           head_color=BLUE, hsize=17, bsize=14, name="Replay numbers", hh=0.45)
    d.card(s, 8.2, 4.35, 4.22, 2.5, "What it does not show",
           ["A retrospective replay on a cohort examined repeatedly.", "It counts mutation selections, not laboratory spending or prospective yield.",
            "Calibration error for positive events still exposes errors."],
           head_color=ORANGE, hsize=17, bsize=14, name="Replay limits", bullets=True, hh=0.45)
    d.notes(s, """
[1:00] Kết quả 3 trả lời RQ6 về tính hữu dụng khi ra quyết định. Hình là đường cong ngân sách lấy nguyên từ báo cáo (số lần chọn mỗi peptide, trục log): LoRA-D nằm trên ridge W5-D ở mọi ngân sách trung gian, cả hai xa hơn chọn ngẫu nhiên; dải là khoảng bootstrap theo nhóm của từng đường, không phải của hiệu. Với cùng ngân sách 2.350 lượt chọn (10 đột biến mỗi peptide), xếp hạng của LoRA-D thu về 1.260 đột biến làm ổn định đã đo được, ridge W5-D 1.087, chọn ngẫu nhiên kỳ vọng 229,9. Precision@10 dương: 53,62% so với 46,26% và 9,78%; hơn ridge 7,36 điểm phần trăm, khoảng đã hiệu chỉnh 97,5% là [3,36; 11,39].
Giới hạn nói ngay trên slide: đây là kết quả hồi cứu trên tập đã khảo sát nhiều lần; ngân sách đếm số lượt chọn đột biến, không phải chi phí phòng thí nghiệm; chưa đo năng suất tiền cứu hay tiết kiệm thực. Sai số hiệu chuẩn của sự kiện dương và độ tin cậy ở xác suất cao vẫn cho thấy lỗi.
Nguồn: Ch.4 RQ6 (macro nPrioritySelections, nPriorityLora/Wfive/RandomHits, nPriority…Precision, nPriorityDeltaWfive, nPriorityWfiveCI).
""")

    # ---------------------------------------------------------------- 14 default models
    s = d.slide("Why two models are registered as defaults")
    cols14 = [(L, 2.25), (L + 2.4, 4.3), (L + 6.85, 4.65)]
    d.text(s, cols14[1][0], 1.5, cols14[1][1], 0.42, "Calibrated ridge", size=18, bold=True, color=BLUE, name="Ridge heading")
    d.text(s, cols14[2][0], 1.5, cols14[2][1], 0.42, "LoRA-D", size=18, bold=True, color=TEAL, name="LoRA heading")
    rows14 = [
        ["Role", "Built-in default of the registry; serves the public configuration",
         "Default on the author's local installation"],
        ["Accuracy evidence", f"Restricted benchmark: Platt scaling lowers the Brier score from {N('nCalBrierRaw')} to {N('nCalBrierPlatt')} {cite('platt1999', 'brier1950')}",
         f"MAE {N('nCampaignLoraD')} in development and {N('nTLoraMae')} on T, both below the frozen control and the ridge"],
        ["Calibration and parity", "Platt calibrator; scores agree with the research code to 1e-9",
         f"Calibrator on out-of-fold scores of W; {N('nAppLoraParityTests')} parity cases pass, max difference {N('nAppLoraParityCuda')}"],
        ["Cost per tile", f"{N('nTLatRidge')} ms at the 95th percentile",
         f"{N('nTLatLora')} s on a CPU, {N('nTLatRatio')} times longer; misses the {N('nTLatTarget')} ms target"],
        ["Domain policy", f"Gate built and evaluated for this model (AUROC {N('nRthreeLookupAuc')} on screen PSI)",
         "Baseline gate applies; a policy of its own for a full-PSI model is future work"],
    ]
    grid(d, s, cols14, rows14, 2.0, 0.78, gap=0.07, size=14)
    d.box(s, L, 6.42, W, 0.5, fill="E6F1FA", line=BLUE, name="Decision box")
    d.text(s, L + 0.15, 6.44, W - 0.3, 0.46, "A configuration choice made with this evidence: it ranks neither model and changes no research result.",
           size=14, bold=True, color=BLUE, anchor="middle", name="Decision text")
    d.notes(s, """
[1:00] Vì sao hai model mặc định. Hai model cùng được đăng ký để phục vụ; việc model nào chạy trên một bản cài là một lựa chọn cấu hình, không xếp hạng hai model và không đổi trạng thái của bất kỳ kết quả nghiên cứu nào.
Ridge hiệu chuẩn là mặc định tích hợp của registry và là model của cấu hình công khai: nhanh (20,2 ms mỗi tile ở phân vị 95), chạy được trên máy chủ nhỏ, có bộ hiệu chuẩn Platt (Brier giảm 0,1272 → 0,0925 trên benchmark hạn chế), có cổng miền được xây và đánh giá riêng cho nó (AUROC 0,9111 theo PSI sàng), điểm khớp mã nghiên cứu tới 1e-9.
LoRA-D là mặc định trên bản cài local của tác giả vì cho sai số thấp hơn cả đối chứng đóng băng lẫn ridge ở phát triển (0,3650) và trên T (0,3470), và vì bản refit cuối đủ ba điều kiện của một model phục vụ: checkpoint xác định, bộ hiệu chuẩn có quần thể fit được ghi lại, và khớp suy luận (9 ca parity đạt; chênh lệch giữa runtime chiến dịch và máy chủ ứng dụng tối đa 3,0e-06 so với dung sai 1e-05).
Chi phí là lý do LoRA-D không được thăng làm mặc định tích hợp: 39,1 s mỗi tile trên CPU (gấp 1.938 lần ridge), vượt mục tiêu 300 ms hai bậc độ lớn, khiến job protein nguyên chiếc không thực tế; giao diện nêu thời gian chờ ước tính cho job dài. Ngoài ra cổng miền và chính sách hiệu chuẩn của baseline không được mặc nhiên coi là đúng cho model mới; chính sách riêng cho model toàn dải là việc tương lai.
Nguồn: Ch.3 §3.1 (From Research Model to Served Model), Ch.4 RQ5, paragraph "Why the better model is still not the served model", Kết luận; macro nCalBrierRaw/Platt, nRthreeLookupAuc, nTLatRidge/Lora/Ratio/Target, nAppLoraParityTests/Cuda.
""")

    # ---------------------------------------------------------------- 16 application overview
    s = d.slide("Application overview \u00b7 the Degron Footprint tool", size=28)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)
    blocks16 = [
        ("Predict and rank",
         "Score a typed 28-mer or a protein tile: 28 \u00d7 19 effect matrix, per-position footprint and within-tile ranking. Whole proteins run as durable background jobs."),
        ("Evidence before numbers",
         "A two-tier domain gate and warnings come before any score. Reference and ClinVar annotation, comparison with imported measurements, model and data provenance."),
        ("Workspace",
         "Projects and history, immutable saved analyses, export with provenance, candidate report and shortlist."),
        ("Two models, two configurations",
         "Calibrated ridge and LoRA-D, selectable and comparable. The local stack runs with sign-in, roles and quotas, or in one-user mode; the public configuration is not deployed."),
    ]
    paras16 = []
    for h, b in blocks16:
        paras16.append([(h, {"bold": True, "color": BLUE, "size": 16})])
        paras16.append([(b, {"size": 14})])
    d.text(s, L, 1.2, 5.4, 4.85, paras16, size=14, space=5, name="Application overview")
    d.box(s, L, 6.15, 5.4, 0.7, line=ORANGE, name="App limit box")
    d.text(s, L + 0.1, 6.17, 5.2, 0.66, "Tested locally in acceptance runs; a software tool on a development benchmark, not a biological validation.",
           size=12, color=ORANGE, bold=True, anchor="middle", name="App limit")
    rx, rw = 6.55, 5.87
    bottom = report_figure(d, s, "thesis-app-architecture.png", rx, 1.2, rw,
                           "Thesis figure: architecture on one local computer. A React browser interface behind nginx, a FastAPI service with ridge and LoRA-D inference, a worker that "
                           "leases queued jobs, a PostgreSQL 16 database, model and workspace volumes, and a one-off ETL that loads reference data and verified weights.",
                           "Thesis figure (Ch. 3): the application on one local computer under Docker Compose. Interface, service, worker and database are separate containers; "
                           "jobs go through a database queue, so they survive a restart.")
    d.notes(s, """
[1:00] Tổng quan ứng dụng, trước khi demo. Em tự trình bày luồng demo sau slide này (xem presentation/outline.md §5 nếu cần nhắc lại dữ liệu chuẩn bị sẵn).
Ứng dụng là công cụ web phục vụ các dự đoán của nghiên cứu: cho một đoạn 28 residue gõ vào hoặc một tile của protein UniProt, trả ma trận hiệu ứng 28 × 19, cột footprint theo vị trí và xếp hạng trong tile; protein nguyên chiếc chạy thành job nền bền.
Cảnh báo và cổng miền hai tầng đứng trước điểm số: tile ngoài miền huấn luyện bị từ chối trừ khi người dùng chọn ghi đè (có ghi lại). Kèm chú giải ClinVar và tham chiếu, so sánh với số đo nhập vào, và xuất xứ của model và dữ liệu.
Không gian làm việc: project và lịch sử, analysis đã lưu là bất biến (giữ model, cổng và chú giải của ngày lưu), xuất kèm xuất xứ, báo cáo và danh sách rút gọn cho một thí nghiệm.
Hai model: ridge hiệu chuẩn (mặc định của cấu hình công khai, 20,2 ms mỗi tile) và LoRA-D (mặc định trên bản cài local của tác giả, 39,1 s mỗi tile trên CPU) có thể chọn và so sánh. Bản cài local chạy ở chế độ tài khoản (đăng nhập, vai trò trong project, hạn mức) hoặc chế độ một người dùng cho kiểm thử; cấu hình công khai chưa triển khai.
Hình bên phải lấy nguyên từ báo cáo (Ch.3): Docker Compose trên một máy, giao diện React sau nginx, API FastAPI chứa suy luận ridge và LoRA-D, worker lấy việc từ hàng đợi trong cơ sở dữ liệu PostgreSQL 16, ETL chạy một lần để nạp dữ liệu tham chiếu và trọng số đã kiểm băm.
Nói rõ: đây là công cụ phần mềm trên benchmark development, đã qua kiểm thử nghiệm thu trên máy local (slide 15), không phải kiểm chứng sinh học.
Nguồn: Kết luận (Program and Practical Application Potential), Ch.1 use case, Ch.3 hình app-architecture.
""")

    # ---------------------------------------------------------------- 15 conclusion
    s = d.slide("Conclusions: what the evidence supports and where it stops")
    colw3 = [4.0, 4.0, 3.2]
    cx = [L, L + 4.15, L + 8.3]
    blocks = [
        ("Supports", TEAL, [
            "Label coverage matters more than the number of protein clusters.",
            "LoRA lowers error against a matched frozen control, in development and on the held-out source.",
            "Under one budget the adapted ranking recovers more measured hits.",
            "The application passed its acceptance tests locally.",
        ]),
        ("Does not establish", ORANGE, [
            "Independent validation: T was examined before.",
            "A general gain: predicting no effect wins in the most stable stratum.",
            "Independent seeds: the three share one outer partition.",
            "Wet-lab, intact-protein or clinical benefit; the public configuration is not deployed.",
        ]),
        ("Next", BLUE, [
            "Evaluate on labels that take no part in any design decision.",
            "Test shortlists prospectively.",
            "Deploy the public configuration and measure it.",
        ]),
    ]
    for (h, c, items), x, w_ in zip(blocks, cx, colw3):
        d.box(s, x, 1.65, w_, 5.05, name=h + " box")
        d.text(s, x + 0.15, 1.72, w_ - 0.3, 0.45, h, size=19, color=c, bold=True, name=h + " heading")
        d.text(s, x + 0.15, 2.25, w_ - 0.3, 4.4, items, size=17, bullet=True, space=12, name=h + " list")
    d.notes(s, """
[1:00] Kết luận. Ủng hộ: độ phủ nhãn quan trọng hơn số cụm protein; LoRA giảm sai số so với đối chứng đóng băng ghép cặp, cả trên dữ liệu phát triển lẫn nguồn giữ lại; dưới cùng một ngân sách, xếp hạng của mô hình thích nghi thu về nhiều hit đo được hơn; ứng dụng đã qua kiểm thử nghiệm thu trên máy local.
Không chứng minh: kiểm chứng độc lập (T đã khảo sát trước), lợi ích tổng quát (dự đoán "không hiệu ứng" thắng ở stratum ổn định nhất), seed độc lập (ba seed chung một phân hoạch ngoài), lợi ích wet lab, protein nguyên chiếc hay lâm sàng; cấu hình công khai chưa triển khai. Không có thí nghiệm wet lab mới trong luận văn. Mười giới hạn đầy đủ nằm ở Bảng 4.18 của luận văn và đủ điều kiện cho mọi claim ở trên.
Bước tiếp theo: đánh giá trên nhãn không tham gia bất kỳ quyết định thiết kế nào; thử tiền cứu giá trị của danh sách ứng viên; triển khai cấu hình công khai rồi đo.
Trạng thái khoa học giữ nguyên development_not_gate_closure; Trọng chốt đóng phạm vi G2 mức development, GVHD chưa ghi nhận.
Giữ slide này trên màn hình trong lúc hỏi đáp.
Câu hỏi dự kiến: (1) Vì sao một số tile bị từ chối? Cổng miền xếp tile ngoài miền theo PSI của sàng; đó là hệ quả của cổng, không phải lỗi. (2) LoRA-D chậm thì phục vụ thế nào? Cấu hình công khai dùng ridge hiệu chuẩn, LoRA-D là mặc định của bản cài local; hai lựa chọn phục vụ không xếp hạng hai model. (3) Đã triển khai chưa? Chưa; cấu hình công khai đã kiểm thử trên máy local. (4) Kết quả có độc lập không? Không: T đã khảo sát trước, đây là post-hoc transfer.
Nguồn: Kết luận (Findings, Limitations and Challenges, Future Work).
""")


    # ---------------------------------------------------------------- 18-19 references
    unused = [k for k, _ in REFS if k not in CITED]
    if unused:
        WARN.append("references never cited on a slide: " + ", ".join(unused))
    half = (len(REFS) + 1) // 2
    for part, chunk in enumerate((REFS[:half], REFS[half:]), start=1):
        s = d.slide(f"References ({part}/2)", size=28)
        s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)
        paras = []
        for k, txt in chunk:
            paras.append([(f"[{REF_NO[k]}]  ", {"bold": True, "color": BLUE}), (txt, {})])
        d.text(s, L, 1.2, W, 5.65, paras, size=12, space=6, name="Reference list")
        d.notes(s, "Danh sách tài liệu tham khảo, đánh số theo thứ tự xuất hiện đầu tiên trên slide; thông tin thư mục lấy từ report/bibliography/references.bib. "
                   "Degformer là mã nguồn GitHub, chưa bình duyệt. Danh sách chỉ giữ tài liệu có trích trên slide, nên ngắn hơn thư mục của quyển: "
                   "Larsen 2025, DEGRONOPEDIA, DegronMD và DOME nằm trong quyển nhưng không còn trên slide nào. "
                   "Không cần đọc; dùng khi hội đồng hỏi nguồn của một khẳng định.")

    # ---------------------------------------------------------------- 20 thank you
    s = d.prs.slides.add_slide(d.layouts["Title Slide"])
    d.n += 1
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx not in (0, 1, 12):
            ph._element.getparent().remove(ph._element)
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 0:
            ph.text_frame.text = "Thank you"
            ph.left, ph.top, ph.width, ph.height = Inches(0.54), Inches(2.0), Inches(12.25), Inches(1.6)
            size = 54
        elif idx == 1:
            ph.text_frame.text = "Questions and discussion\nNguyen Thanh Trong (B2305615)  \u00b7  Supervisor: Ho Quang Thai, Ph.D."
            size = 22
        else:
            ph.text_frame.text = "Faculty of Software Engineering, Can Tho University  \u00b7  Thesis CT553H"
            size = 16
        ph.text_frame.word_wrap = True
        for p_ in ph.text_frame.paragraphs:
            for r in p_.runs:
                r.font.name, r.font.size = FONT, Pt(size)
                r.font.bold = idx == 0
    d.notes(s, """
Em xin cảm ơn hội đồng và thầy hướng dẫn đã lắng nghe. Em sẵn sàng trả lời câu hỏi.
Nếu cần quay lại nội dung: slide 17 (kết luận) và slide 11–13 (kết quả); nguồn của từng khẳng định ở slide 18–19.
Slide dự phòng 21 (RQ2: chín pLM đóng băng và so sánh với ΔPAP, Degformer) chỉ mở khi hội đồng hỏi.
""")

    # ---------------------------------------------------------------- 21 backup: RQ2 representation
    # The nine-checkpoint values are a table, not macros: read them from the generated thesis table (read only).
    fam = []
    for line in (ROOT / "report" / "assets" / "ch4" / "tab-campaign-family.tex").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*([^&\\]+?)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*\\\\", line)
        if m:
            fam.append((m.group(1), m.group(4), m.group(5)))  # checkpoint, D only, D + W5
    if len(fam) != 9:
        raise ValueError(f"tab-campaign-family.tex: expected 9 checkpoints, parsed {len(fam)}")
    best, worst = min(fam, key=lambda r: float(r[1])), max(fam, key=lambda r: float(r[1]))
    w5_helps = sum(float(r[2]) < float(r[1]) for r in fam)
    s = d.slide("Backup · Representation (RQ2): bigger frozen encoders and published predictors do not win", size=24)
    s.shapes.title.top, s.shapes.title.height = Inches(0.2), Inches(0.85)
    report_figure(d, s, "fig-campaign-family.png", L, 1.15, 6.95,
                  "Report figure: frozen-feature ridge MAE in arm D for nine protein language model checkpoints (ESM-2 8M to 650M, ESM-1b, ESM-1v, ESM C, ProtT5, Ankh), "
                  "each without and with W5 ordered context. The axis spans only 0.400 to 0.407 PSI; ESM-2 8M is lowest and larger ESM-2 models are higher.",
                  f"Report figure (Ch. 4, RQ2): frozen pLM features + ridge, arm D, three-seed OOF ensembles on W. Circle: pLM only; square: pLM + W5. "
                  f"The axis spans only 0.400–0.407 PSI; connectors are not confidence intervals.")
    rx, rw = L + 6.95 + 0.2, W - 6.95 - 0.2
    d.card(s, rx, 1.15, rw, 2.75, "Nine frozen pLMs (W, arm D)",
           [f"MAE {best[1]} ({best[0]}) to {worst[1]} ({worst[0]}); larger ESM-2 is not better.",
            f"W5 context lowers MAE for only {w5_helps} of 9; no interval excludes zero.",
            f"Nested choice among 36 candidates: {N('nCampaignNested')}; LoRA-D: {N('nCampaignLoraD')}."],
           head_color=BLUE, hsize=16, bsize=13, name="Family card", bullets=True, hh=0.42)
    d.card(s, rx, 4.0, rw, 2.85, "Published predictors (AUROC)",
           [f"{N('nNPep')}-peptide benchmark: ridge {N('nAucRidge')} vs frozen ΔPAP {cite('voutsinos2026')} {N('nAucDPAP')}: {N('nDRidgeDPAP')}, interval {N('nCIRidgeDPAP')}.",
            f"Degformer checkpoint {cite('degformer')} {N('nAucDegOfficial')}, but {N('nOverlapPct')}% of the cells are in its training file.",
            f"Same architecture retrained on our folds: {N('nAucDegArch')}, {N('nDDegArchRidge')} vs ridge."],
           head_color=BLUE, hsize=16, bsize=13, name="Published card", bullets=True, hh=0.42)
    d.notes(s, f"""
[Dự phòng, chỉ mở khi hội đồng hỏi "sao không dùng pLM lớn hơn?" hoặc "so với PAP/Degformer thì sao?"]
Trái: hình lấy nguyên từ báo cáo (Ch.4 RQ2, Nine-Checkpoint Frozen-Feature Comparison). Đặc trưng của chín pLM với encoder đóng băng, fit bằng ridge, arm D, bản trung bình ba seed ngoài fold trên W. Đây không phải mô hình LoRA. MAE chỉ từ {best[1]} ({best[0]}) đến {worst[1]} ({worst[0]}): trong họ ESM-2, model càng lớn sai số càng cao. Thêm ngữ cảnh W5 chỉ giảm MAE ở {w5_helps}/9 checkpoint (ESM C, ProtT5, Ankh) và không khoảng nào loại được 0. Lưu ý trục chỉ chạy 0,400–0,407 nên chênh lệch trông lớn hơn thực tế; cả họ chênh nhau nhỏ hơn nhiều so với lợi ích của LoRA ({N('nCampaignFrozenD')} → {N('nCampaignLoraD')}). Chọn lồng nhau trong 36 ứng viên đạt MAE {N('nCampaignNested')} (AUROC {N('nNestedAuroc')}), hay chọn ESM-2 8M và Ankh. Báo cáo không đưa ra kết luận ý nghĩa thống kê cho cả họ; so sánh giữa các runtime không tách được tác động của kích thước hay tiền huấn luyện. Không nói đây là lý do chọn ESM-2 35M cho LoRA: LoRA trên model lớn hơn chưa được thử.
Phải: benchmark hạn chế {N('nNPep')} peptide trong {N('nNClu')} cụm, chỉ số AUROC vĩ mô. Ridge đạt {N('nAucRidge')}, cao hơn ΔPAP đóng băng (Voutsinos 2026) {N('nAucDPAP')}; hiệu {N('nDRidgeDPAP')}, khoảng bootstrap theo cụm {N('nCIRidgeDPAP')}. Checkpoint Degformer công bố đạt {N('nAucDegOfficial')} nhưng {N('nOverlapPct')}% ô đột biến có trình tự nằm sẵn trong tệp huấn luyện của nó, và WT của cả {N('nNPep')} peptide cũng vậy, nên không phải kết quả ngoài mẫu. Huấn luyện lại kiến trúc Degformer trên fold của luận văn chỉ đạt {N('nAucDegArch')}, thấp hơn ridge {N('nDDegArchRidge')} (khoảng {N('nCIDegArchRidge')}). Năm thiết kế lớn hơn (gated, FiLM, bilinear, cross-product ridge, Degformer huấn luyện lại) đều không thắng ridge theo tiêu chí ghi trước. Degformer là mã nguồn GitHub, chưa bình duyệt.
Nguồn: Ch.4 RQ2 (Bảng tab-campaign-family, Hình fig-campaign-family, Bảng tab-g2, tab-e2; mục Published Degformer Checkpoint and Retrained Architecture); macro nCampaignNested, nNestedAuroc, nAucRidge, nAucDPAP, nDRidgeDPAP, nCIRidgeDPAP, nAucDegOfficial, nOverlapPct, nAucDegArch, nDDegArchRidge, nCIDegArchRidge.
""")

    cp = d.prs.core_properties
    cp.title = title_en
    cp.author = "Nguyen Thanh Trong"
    cp.subject = "CT553H defence slides"
    cp.keywords = "degron, mutation effect prediction, LoRA, web application"
    return d


def main() -> int:
    d = build()
    d.prs.save(str(OUT))
    print(f"wrote {OUT} ({d.n} slides)")
    for w in WARN:
        print("WARN", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
