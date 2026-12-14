#!/usr/bin/env python3
"""Layout checks on the built PDFs (plan-report V-5, V-6 and task 8.2).

Three read-only checks, on both the one-sided and the two-sided build:

  margin      text that reaches outside the Faculty text area
              (left 3.5 cm, right 2 cm, top/bottom 3 cm)
  whitespace  a blank band taller than one third of the text height, measured on
              the rendered page so that figures and rules count as content
  floatsplit  a float placed between two halves of the same paragraph: the line
              above the float runs to the right margin and the line below it
              starts without a paragraph indent

Needs Poppler (``pdftotext``, ``pdftoppm``) and the standard library only.

Usage:
    python3 scripts/check_layout.py [--json OUT] [--dpi 50] [--check margin ...]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

REPORT = Path(__file__).resolve().parent.parent
PDFS = {
    "content": REPORT / "build/content/content.pdf",
    "content-twoside": REPORT / "build/content-twoside/content.pdf",
}

CM = 72 / 2.54
PAGE_W, PAGE_H = 21.0 * CM, 29.7 * CM
TEXT_LEFT, TEXT_RIGHT = 3.5 * CM, PAGE_W - 2.0 * CM          # 99.2 .. 538.6
TEXT_TOP, TEXT_BOTTOM = 3.0 * CM, PAGE_H - 3.0 * CM          # 85.0 .. 756.9
WIDE_LEFT = 2.8 * CM                 # \ThesisWideEnv forms use 28 mm margins
HEADER_TOP, FOOTER_BOTTOM = 20.0, PAGE_H - 20.0

TOLERANCE = 1.0                      # points; below this is rounding
INDENT = 1.27 * CM                   # \parindent
LINE_FULL = TEXT_RIGHT - 38.0        # a line this long did not end its paragraph
MIN_FLOAT_GAP = 36.0                 # a gap smaller than this is not a float
INK_LEVEL = 200                      # grey value counted as ink at 8 bit


@dataclass
class Issue:
    check: str
    variant: str
    page: int
    detail: str
    severity: str = "block"


def words_by_page(pdf: Path) -> list[list[dict]]:
    """Word boxes per page from pdftotext -bbox-layout."""
    out = subprocess.run(
        ["pdftotext", "-bbox-layout", str(pdf), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    root = ElementTree.fromstring(out)
    ns = {"x": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {}
    tag = (lambda name: f"{{{ns['x']}}}{name}") if ns else (lambda name: name)
    pages: list[list[dict]] = []
    for page in root.iter(tag("page")):
        words = []
        # A landscape float page carries /Rotate 90, and pdftotext reports its words in the
        # rotated frame (wider than tall). Map them back to the portrait frame of the A4 sheet,
        # where the header, footer and margins are checked like any other page.
        # pdftotext keeps the portrait page size but gives word boxes in the rotated frame, so a
        # rotated page shows as words lying beyond the page width.
        width, height = float(page.get("width", 0)), float(page.get("height", 0))
        raw = [(float(w.get("xMin")), float(w.get("xMax")), float(w.get("yMin")),
                float(w.get("yMax")), (w.text or "").strip()) for w in page.iter(tag("word"))]
        rotated = any(x1 > width + 1.0 for _, x1, _, _, _ in raw)
        for x0, x1, y0, y1, text in raw:
            if rotated:                      # displayed (X, Y) -> portrait (Y, height - X)
                x0, x1, y0, y1 = y0, y1, height - x1, height - x0
            words.append({"x0": x0, "x1": x1, "y0": y0, "y1": y1,
                          "text": text, "rotated": rotated})
        pages.append(words)
    return pages


def lines_of(words: list[dict], tol: float = 3.0) -> list[dict]:
    """Group words into text lines, ignoring the header and footer bands."""
    body = [w for w in words if TEXT_TOP - 6 <= w["y0"] and w["y1"] <= TEXT_BOTTOM + 6]
    lines: list[dict] = []
    for word in sorted(body, key=lambda w: (round(w["y0"], 1), w["x0"])):
        for line in lines:
            if abs(line["y0"] - word["y0"]) <= tol:
                line["x0"] = min(line["x0"], word["x0"])
                line["x1"] = max(line["x1"], word["x1"])
                line["y1"] = max(line["y1"], word["y1"])
                line["words"].append(word["text"])
                break
        else:
            lines.append({"x0": word["x0"], "x1": word["x1"], "y0": word["y0"],
                          "y1": word["y1"], "words": [word["text"]]})
    return sorted(lines, key=lambda line: line["y0"])


def check_margins(variant: str, pages: list[list[dict]]) -> list[Issue]:
    issues: list[Issue] = []
    for number, words in enumerate(pages, start=1):
        if number <= 2:                      # covers are typeset to their own frame
            continue
        right = [w for w in words if w["x1"] > TEXT_RIGHT + TOLERANCE]
        left = [w for w in words if w["x0"] < WIDE_LEFT - TOLERANCE]
        narrow = [w for w in words
                  if WIDE_LEFT - TOLERANCE <= w["x0"] < TEXT_LEFT - TOLERANCE]
        vertical = [w for w in words
                    if w["y0"] < HEADER_TOP or w["y1"] > FOOTER_BOTTOM]
        for group, where, severity in (
            (right, "right of the text area", "block"),
            (left, "left of the widest margin used", "block"),
            (vertical, "above or below the printable band", "block"),
            (narrow, "left of 3.5 cm (wide-margin form page?)", "warn"),
        ):
            if not group:
                continue
            worst = max(group, key=lambda w: abs(w["x1"] - TEXT_RIGHT))
            over = max(worst["x1"] - TEXT_RIGHT, TEXT_LEFT - worst["x0"])
            issues.append(Issue(
                "margin", variant, number,
                f"{len(group)} word(s) {where}, worst {over:.1f} pt: "
                f"{worst['text'][:40]!r}", severity))
    return issues


def ink_rows(pgm: Path, dpi: int) -> list[bool]:
    """Per-row ink flags of a rendered page."""
    data = pgm.read_bytes()
    if not data.startswith(b"P5"):
        raise SystemExit(f"{pgm}: expected a binary PGM from pdftoppm")
    fields: list[int] = []
    index = 2
    while len(fields) < 3:
        while index < len(data) and data[index : index + 1].isspace():
            index += 1
        if data[index : index + 1] == b"#":
            while data[index : index + 1] not in (b"\n", b""):
                index += 1
            continue
        start = index
        while index < len(data) and not data[index : index + 1].isspace():
            index += 1
        fields.append(int(data[start:index]))
    index += 1
    width, height, _ = fields
    rows = []
    for row in range(height):
        line = data[index + row * width : index + (row + 1) * width]
        rows.append(bool(line) and min(line) < INK_LEVEL)
    return rows


def check_whitespace(variant: str, pdf: Path, pages: int, dpi: int) -> list[Issue]:
    issues: list[Issue] = []
    scale = dpi / 72.0
    top, bottom = int(TEXT_TOP * scale), int(TEXT_BOTTOM * scale)
    limit = (TEXT_BOTTOM - TEXT_TOP) / 3.0
    with tempfile.TemporaryDirectory() as box:
        prefix = Path(box) / "page"
        subprocess.run(["pdftoppm", "-gray", "-r", str(dpi), str(pdf), str(prefix)],
                       check=True, capture_output=True)
        rendered = sorted(prefix.parent.glob("page-*.pgm"))
        if not rendered:
            rendered = sorted(prefix.parent.glob("page-*.pbm"))
        for number, page in enumerate(rendered, start=1):
            if number <= 2 or number > pages:
                continue
            rows = ink_rows(page, dpi)
            band = rows[top : min(bottom, len(rows))]
            run = best = 0
            best_end = 0
            for position, inked in enumerate(band + [True]):
                if inked:
                    if run > best:
                        best, best_end = run, position
                    run = 0
                else:
                    run += 1
            gap_pt = best / scale
            if gap_pt > limit:
                start_pt = TEXT_TOP + (best_end - best) / scale
                issues.append(Issue(
                    "whitespace", variant, number,
                    f"blank band {gap_pt:.0f} pt ({gap_pt / (TEXT_BOTTOM - TEXT_TOP):.0%} "
                    f"of the text height) starting {start_pt - TEXT_TOP:.0f} pt "
                    f"below the top margin", "warn"))
    return issues


def check_float_splits(variant: str, pages: list[list[dict]]) -> list[Issue]:
    issues: list[Issue] = []
    for number, words in enumerate(pages, start=1):
        if number <= 2 or any(w.get("rotated") for w in words):
            continue                         # covers; a landscape float page holds no paragraph
        lines = lines_of(words)
        for before, after in zip(lines, lines[1:]):
            gap = after["y0"] - before["y1"]
            if gap < MIN_FLOAT_GAP:
                continue
            # A paragraph is only cut if the line above stops mid-sentence and
            # the line below resumes it: no terminal punctuation, no indent, and
            # a continuation rather than a new heading, caption or sentence.
            tail = " ".join(before["words"])[-1:]
            head = after["words"][0]
            continues = (
                before["x1"] >= LINE_FULL
                and tail not in ".!?:;”)"
                and after["x0"] < TEXT_LEFT + INDENT / 2
                and len(after["words"]) > 3
                and (head[:1].islower() or head[:1] in "(“")
                and not re.match(r"^(?:\d+(?:\.\d+)*\.?|Figure|Table|Chapter|Part|Appendix)$",
                                 head)
            )
            if continues:
                issues.append(Issue(
                    "floatsplit", variant, number,
                    f"{gap:.0f} pt gap between "
                    f"“{' '.join(before['words'][-6:])}” and "
                    f"“{' '.join(after['words'][:6])}”"))
    return issues


CAPTION_HEAD = re.compile(r"^(?:Figure|Table)$")
BLOCK_GAP = 14.0                     # caption and table lines sit ~4 pt apart; a float ends at a wider gap


def check_top_splits(variant: str, pages: list[list[dict]]) -> list[Issue]:
    """A float set at the top of a page between the two halves of a paragraph.

    The paragraph runs on from the previous page (its last body line is full and does not end a
    sentence), and on this page a figure or table caption appears before the line that resumes
    it. Reported as a warning: it is standard float placement, but the reader sees the float
    inside the paragraph.
    """
    issues: list[Issue] = []
    for number in range(3, len(pages) + 1):
        words, prev = pages[number - 1], pages[number - 2]
        if any(w.get("rotated") for w in words + prev):
            continue
        prev_lines = lines_of(prev)
        if not prev_lines:
            continue
        last = prev_lines[-1]
        tail = " ".join(last["words"])[-1:]
        if last["x1"] < LINE_FULL or tail in ".!?:;”)":
            continue
        if " ".join(last["words"]).endswith("Continued on next page"):
            continue                         # a long table running on, not a paragraph
        lines = lines_of(words)
        seen_caption, in_block, prev_y = False, False, None
        for line in lines:
            ws = line["words"]
            head = ws[0]
            gap = (line["y0"] - prev_y) if prev_y is not None else 99.0
            prev_y = line["y1"]
            # A caption carries "Figure 3.4." with a final period; an in-text reference does not.
            # The bold label may be merged anywhere into the line, so search the whole line.
            if any(CAPTION_HEAD.match(a) and re.match(r"^[0-9AB]+\.\d+\.$", b)
                   for a, b in zip(ws, ws[1:])):
                seen_caption, in_block = True, True
                continue
            if in_block and gap < BLOCK_GAP:   # rest of the caption, or the body of a table
                continue
            in_block = False
            resumes = (line["x0"] < TEXT_LEFT + INDENT / 2 and len(ws) > 6
                       and (head[:1].islower() or head[:1] in "(“"))
            starts = line["x0"] >= TEXT_LEFT + INDENT / 2 and len(ws) > 6
            if resumes or (starts and seen_caption):
                if resumes and seen_caption:
                    issues.append(Issue(
                        "topsplit", variant, number,
                        f"float between “{' '.join(last['words'][-6:])}” (p.{number - 1}) and "
                        f"“{' '.join(ws[:6])}”", "warn"))
                break
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="PDF layout checks (read-only)")
    parser.add_argument("--json", dest="json_out")
    parser.add_argument("--dpi", type=int, default=50)
    parser.add_argument("--check", action="append",
                        choices=["margin", "whitespace", "floatsplit", "topsplit"])
    args = parser.parse_args()
    wanted = set(args.check or ["margin", "whitespace", "floatsplit", "topsplit"])

    issues: list[Issue] = []
    for variant, pdf in PDFS.items():
        if not pdf.exists():
            print(f"  ! chưa có {pdf.relative_to(REPORT)}; bỏ qua", file=sys.stderr)
            continue
        pages = words_by_page(pdf)
        print(f"{variant}: {len(pages)} trang")
        if "margin" in wanted:
            issues += check_margins(variant, pages)
        if "floatsplit" in wanted:
            issues += check_float_splits(variant, pages)
        if "topsplit" in wanted:
            issues += check_top_splits(variant, pages)
        if "whitespace" in wanted:
            issues += check_whitespace(variant, pdf, len(pages), args.dpi)

    titles = {"margin": "Mực/chữ ngoài vùng văn bản (V-6)",
              "whitespace": "Khoảng trống lớn hơn 1/3 chiều cao vùng chữ (8.2)",
              "floatsplit": "Float cắt ngang một đoạn văn (V-5)",
              "topsplit": "Float đầu trang chen giữa đoạn văn chạy từ trang trước"}
    for check in ("margin", "floatsplit", "topsplit", "whitespace"):
        group = [i for i in issues if i.check == check]
        print(f"\n=== {titles[check]}: {len(group)} ===")
        for issue in sorted(group, key=lambda i: (i.variant, i.page)):
            mark = "!" if issue.severity == "block" else "~"
            print(f"  {mark} {issue.variant} p.{issue.page}: {issue.detail}")

    blocking = [i for i in issues if i.severity == "block"]
    print(f"\nTổng: {len(blocking)} chặn, {len(issues) - len(blocking)} cảnh báo.")
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps([vars(i) for i in issues], ensure_ascii=False, indent=2),
            encoding="utf-8")
        print(f"Đã ghi {args.json_out}")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
