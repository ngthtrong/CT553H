#!/usr/bin/env python3
"""RS-1: read-only submission-text check for the thesis sources and built PDFs.

Flags text that belongs to a progress report rather than a submitted thesis:

  date        execution dates in the body (Q-11)
  progress    progress-report vocabulary and open-status wording
  code        repository paths, file names, hashes, internal record ids (Q-12)
  placeholder unfilled administrative fields and TODO markers

The script never writes to the thesis sources. Approved exceptions live in
``scripts/submission-text-allowlist.json`` and are listed separately so a
validation record can quote them.

Usage:
    python3 scripts/check_submission_text.py [--json OUT] [--pdf] [--quiet]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPORT = Path(__file__).resolve().parent.parent

# Source trees that end up in the PDF body. Bibliography and templates are out
# of scope: .bib years are citations, templates carry no thesis prose.
SOURCE_DIRS = ("frontmatter", "chapters", "appendices", "assets/ch4", "assets/figures", "config")

PDFS = ("build/content/content.pdf", "build/content-twoside/content.pdf")

MONTHS = (
    "January|February|March|April|May|June|July|August|September|October|November|December"
)
MONTHS_ABBR = "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec"

# (category, severity, label, compiled pattern)
RULES: list[tuple[str, str, str, re.Pattern[str]]] = [
    # --- Q-11: dates of execution -------------------------------------------
    ("date", "block", "ngày đầy đủ", re.compile(rf"\b\d{{1,2}}\s+(?:{MONTHS})\s+\d{{4}}\b")),
    ("date", "block", "ngày đầy đủ", re.compile(rf"\b(?:{MONTHS})\s+\d{{1,2}},?\s+\d{{4}}\b")),
    ("date", "block", "tháng/năm", re.compile(rf"\b(?:{MONTHS})\s+\d{{4}}\b")),
    ("date", "block", "khoảng ngày", re.compile(rf"\b\d{{1,2}}\s*(?:--|–|-)\s*\d{{1,2}}\s+(?:{MONTHS}|{MONTHS_ABBR})\.?")),
    ("date", "block", "ngày viết tắt", re.compile(rf"\b\d{{1,2}}\s+(?:{MONTHS_ABBR})\.(?!\w)")),
    ("date", "block", "ngày viết tắt", re.compile(rf"\b(?:{MONTHS_ABBR})\.\s+\d{{1,2}}\b")),
    ("date", "block", "ngày số", re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b")),
    ("date", "block", "ngày ISO", re.compile(r"\b\d{4}-\d{2}-\d{2}\b")),
    ("date", "block", "ngày tiếng Việt", re.compile(r"ngày\s+\d{1,2}")),
    ("date", "warn", "tháng/năm số", re.compile(r"(?<![\d.])\d{1,2}/\d{4}(?![\d.])")),
    # --- progress-report vocabulary -----------------------------------------
    ("progress", "block", "progress", re.compile(r"\bprogress\b", re.I)),
    ("progress", "block", "cutoff", re.compile(r"\bcut-?off\b", re.I)),
    ("progress", "block", "pending", re.compile(r"\bpending\b", re.I)),
    ("progress", "block", "has/have not yet", re.compile(r"\b(?:has|have|had|is|are|was|were)\s+not\s+yet\b", re.I)),
    ("progress", "block", "not yet", re.compile(r"\bnot\s+yet\s+(?:completed|recorded|available|done|been)\b", re.I)),
    ("progress", "block", "provisional", re.compile(r"\bprovisional\w*\b", re.I)),
    ("progress", "block", "next phase", re.compile(r"\bnext\s+(?:research\s+)?phase\b", re.I)),
    ("progress", "block", "this report", re.compile(r"\b(?:this|the\s+present|the\s+current)\s+(?:progress\s+)?(?:report|review|version\s+of\s+the\s+thesis)\b", re.I)),
    ("progress", "block", "still expected", re.compile(r"\bstill\s+(?:expected|open|missing|outstanding)\b", re.I)),
    ("progress", "block", "remaining work", re.compile(r"\bremain(?:s|ing)?\s+(?:open|unfinished|untested|unmeasured|unavailable|unresolved|outstanding)\b", re.I)),
    ("progress", "warn", "báo cáo (vi)", re.compile(r"\bbáo cáo\b", re.I)),
    ("progress", "warn", "as of / so far", re.compile(r"\b(?:as\s+of\b|so\s+far\b|to\s+date\b|at\s+present\b)", re.I)),
    ("progress", "warn", "currently", re.compile(r"\bcurrent(?:ly)?\b", re.I)),
    # review 30/11 (A-10): narrative-of-progress wording that the earlier rules missed
    ("progress", "warn", "now", re.compile(r"\bnow\b", re.I)),
    ("progress", "warn", "earlier review", re.compile(r"\b(?:earlier|previous)\s+review\b", re.I)),
    ("progress", "warn", "moved from", re.compile(r"\bmoved\s+from\b", re.I)),
    ("progress", "warn", "historical", re.compile(r"\bhistorical\b", re.I)),
    ("progress", "warn", "follow-up/initial", re.compile(r"\b(?:the\s+follow-up\s+adds|initial\s+measurements)\b", re.I)),
    # --- Q-12: code, sessions, internal records -----------------------------
    ("code", "block", "tên tệp", re.compile(r"[\w./-]+\.(?:py|json|cmd|ts|tsx|jsx|yml|yaml|csv|tsv|npz|pt|pkl|sh|ps1|ipynb|bib|tex)\b")),
    ("code", "block", "đường dẫn repo", re.compile(r"\b(?:research|system|data|topics|report|presentation|degron_v3)/[\w./*-]+")),
    ("code", "block", "hash campaign", re.compile(r"\b[0-9a-f]{16,}\b")),
    ("code", "block", "mã hồ sơ", re.compile(r"\((?:L(?:10|[1-9]))\)")),
    # Requirement ids (FR-/NFR-) are specification identifiers, not internal records.
    ("code", "block", "mã quyết định", re.compile(r"\b(?:D-[1-9]\d?|R-[0-9]\d?|G2|G3|G-SYS|P0|P1|P3|R0|R6)\b")),
    ("code", "block", "biến thể nội bộ", re.compile(r"\b(?:cnn2w1|cnn\d+w\d+|m3-ext[\d.]+\S*)\b")),
    ("code", "block", "nền tảng chạy", re.compile(r"\b(?:Kaggle|PowerShell|WSL|Colab)\b")),
    ("code", "warn", "nền tảng/máy", re.compile(r"\b(?:Windows|processor host|local host)\b")),
    ("code", "warn", "session", re.compile(r"\bsession\b", re.I)),
    # "checkpoint" alone is standard machine-learning vocabulary (a pretrained
    # encoder checkpoint); only the campaign runner is an internal tool name.
    ("code", "warn", "runner", re.compile(r"\brunners?\b", re.I)),
    ("code", "warn", "trạng thái runner", re.compile(r"\b(?:resumed?|paused?|STOP file)\s+(?:from\s+)?checkpoints?\b", re.I)),
    # --- unfilled administrative fields -------------------------------------
    ("placeholder", "block", "placeholder ngoặc vuông", re.compile(r"\[(?:MM/YYYY|Month[^\]]*|Name|PENDING|TBD|[^\]]*\.\.\.)\]")),
    ("placeholder", "block", "dấu việc còn lại", re.compile(r"\b(?:TODO|FIXME|XXX)\b")),
]

CATEGORY_TITLES = {
    "date": "Q-11 — ngày thực hiện trong thân bài",
    "progress": "Văn phong báo cáo tiến độ",
    "code": "Q-12 — mã nguồn, phiên làm việc, mã hồ sơ",
    "placeholder": "Placeholder hành chính và dấu việc còn lại",
}

VERBATIM_BEGIN = re.compile(r"\\begin\{(lstlisting|verbatim|Verbatim|minted)\}")
VERBATIM_END = re.compile(r"\\end\{(lstlisting|verbatim|Verbatim|minted)\}")


@dataclass
class Finding:
    category: str
    severity: str
    label: str
    location: str
    text: str
    line: str
    allowed_by: str | None = None


@dataclass
class Allowlist:
    entries: list[dict] = field(default_factory=list)

    @classmethod
    def load(cls, path: Path) -> "Allowlist":
        if not path.exists():
            return cls([])
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(data.get("allow", []))

    def match(self, rel: str, category: str, text: str, line: str = "") -> str | None:
        for entry in self.entries:
            if entry.get("category") not in (None, category):
                continue
            where = entry.get("file")
            if where and not (rel == where or rel.startswith(where.rstrip("*"))):
                continue
            pattern = entry.get("pattern")
            if pattern and not re.search(pattern, text):
                continue
            literal = entry.get("text")
            if literal and literal != text:
                continue
            context = entry.get("context")
            if context and not re.search(context, line, re.I):
                continue
            if not pattern and not literal and not context:
                continue
            return entry.get("reason", "ngoại lệ đã duyệt")
        return None


def strip_comments(line: str) -> str:
    """Drop a LaTeX comment, keeping escaped percent signs."""
    out: list[str] = []
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "\\" and i + 1 < len(line):
            out.append(line[i : i + 2])
            i += 2
            continue
        if ch == "%":
            break
        out.append(ch)
        i += 1
    return "".join(out)


def iter_sources() -> list[Path]:
    files: list[Path] = []
    for rel in SOURCE_DIRS:
        base = REPORT / rel
        if base.is_dir():
            files.extend(sorted(base.rglob("*.tex")))
    return files


def scan_sources(allow: Allowlist) -> tuple[list[Finding], list[Finding], int]:
    findings: list[Finding] = []
    exceptions: list[Finding] = []
    verbatim_lines = 0
    for path in iter_sources():
        rel = path.relative_to(REPORT).as_posix()
        in_verbatim = False
        paragraph: list[tuple[int, str]] = []
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if VERBATIM_BEGIN.search(raw):
                in_verbatim = True
                verbatim_lines += 1
                continue
            if VERBATIM_END.search(raw):
                in_verbatim = False
                continue
            if in_verbatim:
                verbatim_lines += 1
                continue
            body = strip_comments(raw).strip()
            if not body:
                flush(paragraph, rel, allow, findings, exceptions)
                paragraph = []
                continue
            paragraph.append((number, body))
        flush(paragraph, rel, allow, findings, exceptions)
    return findings, exceptions, verbatim_lines


def flush(paragraph, rel, allow, findings, exceptions):
    """Match the rules over a whole paragraph.

    Scanning line by line would miss a phrase that a line break splits, so the
    paragraph is joined first and each match is reported at the line its text
    starts on.
    """
    if not paragraph:
        return
    joined = " ".join(body for _, body in paragraph)
    starts, offset = [], 0
    for number, body in paragraph:
        starts.append((offset, number))
        offset += len(body) + 1

    def line_of(position: int) -> int:
        chosen = starts[0][1]
        for begin, number in starts:
            if begin <= position:
                chosen = number
            else:
                break
        return chosen

    seen: set[tuple[str, str]] = set()
    for category, severity, label, pattern in RULES:
        for match in pattern.finditer(joined):
            text = " ".join(match.group(0).split())
            key = (category, text)
            if key in seen:
                continue
            seen.add(key)
            reason = allow.match(rel, category, text, joined)
            start = match.start()
            window = joined[max(0, start - 60):start + 100]
            findings_list = exceptions if reason else findings
            findings_list.append(Finding(
                category=category,
                severity=severity,
                label=label,
                location=f"{rel}:{line_of(start)}",
                text=text,
                line=window,
                allowed_by=reason,
            ))


def scan_pdf(pdf: Path, allow: Allowlist) -> tuple[list[Finding], list[Finding]]:
    try:
        proc = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:  # pragma: no cover
        print(f"  ! không đọc được {pdf.name}: {exc}", file=sys.stderr)
        return [], []
    rel = pdf.relative_to(REPORT).as_posix()
    findings: list[Finding] = []
    exceptions: list[Finding] = []
    for page_index, page in enumerate(proc.stdout.split("\f"), start=1):
        for category, severity, label, pattern in RULES:
            if category == "code" and severity == "warn":
                continue
            seen: set[tuple[str, str]] = set()
            for match in pattern.finditer(page):
                text = " ".join(match.group(0).split())
                key = (category, text)
                if key in seen:
                    continue
                seen.add(key)
                reason = allow.match(rel, category, text) or allow.match("pdf", category, text)
                finding = Finding(
                    category=category,
                    severity=severity,
                    label=label,
                    location=f"{pdf.name} p.{page_index}",
                    text=text,
                    line="",
                    allowed_by=reason,
                )
                (exceptions if reason else findings).append(finding)
    return findings, exceptions


def report(findings: list[Finding], exceptions: list[Finding], quiet: bool) -> None:
    blocking = [f for f in findings if f.severity == "block"]
    warnings = [f for f in findings if f.severity == "warn"]
    for tier, items in (("CHẶN", blocking), ("CẢNH BÁO", warnings)):
        if not items:
            continue
        print(f"\n=== {tier}: {len(items)} ===")
        for category in ("placeholder", "date", "progress", "code"):
            group = [f for f in items if f.category == category]
            if not group:
                continue
            print(f"\n-- {CATEGORY_TITLES[category]} ({len(group)}) --")
            by_location: dict[str, list[Finding]] = {}
            for finding in group:
                by_location.setdefault(finding.location, []).append(finding)
            for location, entries in by_location.items():
                texts = ", ".join(sorted({f'"{e.text}"' for e in entries}))
                print(f"  {location}: {texts}")
                if not quiet and entries[0].line:
                    print(f"      | {entries[0].line}")
    if exceptions:
        print(f"\n=== NGOẠI LỆ ĐÃ DUYỆT: {len(exceptions)} ===")
        grouped: dict[str, list[Finding]] = {}
        for finding in exceptions:
            grouped.setdefault(finding.allowed_by or "", []).append(finding)
        for reason, entries in grouped.items():
            locations = sorted({e.location for e in entries})
            shown = ", ".join(locations[:6]) + (" …" if len(locations) > 6 else "")
            print(f"  [{reason}] {len(entries)} chỗ: {shown}")
    print(
        f"\nTổng: {len(blocking)} chặn, {len(warnings)} cảnh báo, "
        f"{len(exceptions)} ngoại lệ đã duyệt."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="RS-1 submission text check (read-only)")
    parser.add_argument("--json", dest="json_out", help="ghi kết quả ra tệp JSON")
    parser.add_argument("--pdf", action="store_true", help="quét cả văn bản PDF đã dựng")
    parser.add_argument("--quiet", action="store_true", help="không in dòng nguồn")
    parser.add_argument(
        "--category",
        action="append",
        choices=sorted(CATEGORY_TITLES),
        help="chỉ xét một nhóm (lặp lại được)",
    )
    args = parser.parse_args()

    allow = Allowlist.load(REPORT / "scripts" / "submission-text-allowlist.json")
    findings, exceptions, verbatim_lines = scan_sources(allow)

    pdf_scanned: list[str] = []
    if args.pdf:
        for rel in PDFS:
            pdf = REPORT / rel
            if not pdf.exists():
                print(f"  ! chưa có {rel}; bỏ qua", file=sys.stderr)
                continue
            pdf_scanned.append(rel)
            more, more_exc = scan_pdf(pdf, allow)
            findings.extend(more)
            exceptions.extend(more_exc)

    if args.category:
        findings = [f for f in findings if f.category in args.category]
        exceptions = [f for f in exceptions if f.category in args.category]

    print(f"Nguồn quét: {len(iter_sources())} tệp .tex; {verbatim_lines} dòng verbatim bỏ qua.")
    if pdf_scanned:
        print(f"PDF quét: {', '.join(pdf_scanned)}")
    report(findings, exceptions, args.quiet)

    if args.json_out:
        payload = {
            "sources": [p.relative_to(REPORT).as_posix() for p in iter_sources()],
            "pdfs": pdf_scanned,
            "blocking": [vars(f) for f in findings if f.severity == "block"],
            "warnings": [vars(f) for f in findings if f.severity == "warn"],
            "allowed": [vars(f) for f in exceptions],
        }
        Path(args.json_out).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Đã ghi {args.json_out}")

    return 1 if any(f.severity == "block" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
