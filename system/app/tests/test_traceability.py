"""TRACE: the requirement → use case → test chain of srs.md and test-plan.md holds (plan-system H-3, SRS §7).

Until now this was checked by hand, and the 22 Nov 2026 pass found three test ids in use with no definition (DOM-03,
UX-01, UX-02). These tests read the two documents and fail when the chain breaks, so a requirement can no longer be
added without a test id, and a test id can no longer be cited without being defined.

What is deliberately *not* asserted: that a test id has a dated result. A requirement is verified only by a dated run
recorded in `acceptance-system-*.json` (SRS §7), and no static check can stand in for that.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

SYSTEM = Path(__file__).resolve().parents[2]
SRS = SYSTEM / 'srs.md'
PLAN = SYSTEM / 'test-plan.md'

ID = re.compile(r'\b([A-Z][A-Z0-9]*)-(\d{1,3})\b')
RANGE = re.compile(r'\b([A-Z][A-Z0-9]*)-(\d{1,3})\s*(?:…|\.\.\.|-)\s*(?:[A-Z][A-Z0-9]*-)?(\d{1,3})\b')
# Prefixes that name a requirement or a use case, not a test
NOT_A_TEST = {'FR', 'NFR', 'UC', 'CON', 'R', 'W', 'D', 'L', 'G', 'T', 'P', 'RS', 'Q', 'S', 'K', 'C', 'A'}


def expand(text: str) -> set[str]:
    """Every id a cell names, with `X-01…04` and `X-01…X-04` expanded."""
    out: set[str] = set()
    for m in RANGE.finditer(text):
        prefix, lo, hi = m.group(1), int(m.group(2)), int(m.group(3))
        if lo <= hi:
            out.update(f'{prefix}-{i:02d}' for i in range(lo, hi + 1))
    for m in ID.finditer(text):
        out.add(f'{m.group(1)}-{int(m.group(2)):02d}')
    return out


def rows(path: Path, first_cell: re.Pattern[str]) -> list[list[str]]:
    out = []
    for line in path.read_text(encoding='utf-8').split('\n'):
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells and first_cell.fullmatch(cells[0]):
            out.append(cells)
    return out


@pytest.fixture(scope='module')
def srs_requirements() -> dict[str, list[str]]:
    """{requirement id: its cells} for every FR and NFR row."""
    return {r[0]: r for r in rows(SRS, re.compile(r'(?:FR|NFR)-\d+'))}


@pytest.fixture(scope='module')
def defined_tests() -> set[str]:
    """Test ids the plan defines: the first cell of each of its rows, ranges expanded."""
    out: set[str] = set()
    for cells in rows(PLAN, re.compile(r'[A-Z][A-Z0-9]*-.+')):
        first = cells[0]
        ids = expand(first)
        out.update(i for i in ids if i.split('-')[0] not in NOT_A_TEST)
    return out


def test_trace01_every_requirement_names_at_least_one_test(srs_requirements):
    missing = [rid for rid, cells in srs_requirements.items()
               if cells[-1].strip().lower() not in {'legacy only', '—', '-', ''}
               and not expand(cells[-1])]
    assert missing == [], f'requirements with no test id in their Verify column: {missing}'


def test_trace02_every_test_the_srs_cites_is_defined(srs_requirements, defined_tests):
    cited: dict[str, set[str]] = {}
    for rid, cells in srs_requirements.items():
        for tid in expand(cells[-1]):
            if tid.split('-')[0] not in NOT_A_TEST:
                cited.setdefault(tid, set()).add(rid)
    undefined = {tid: sorted(rs) for tid, rs in cited.items() if tid not in defined_tests}
    assert undefined == {}, f'test ids cited by the SRS but not defined in test-plan.md: {undefined}'


def test_trace03_every_requirement_the_plan_cites_exists(srs_requirements):
    text = PLAN.read_text(encoding='utf-8')
    cited = {i for i in expand(text) if i.split('-')[0] in {'FR', 'NFR'}}
    # the plan writes FR-01, the SRS writes FR-01; compare on the same normalised form
    known = {f"{r.split('-')[0]}-{int(r.split('-')[1]):02d}" for r in srs_requirements}
    assert sorted(cited - known) == [], f'test-plan cites requirements the SRS does not define: {sorted(cited - known)}'


def test_trace04_every_use_case_of_a_requirement_exists(srs_requirements):
    srs = SRS.read_text(encoding='utf-8')
    defined = {int(m.group(1)) for m in re.finditer(r'^### UC-(\d+)', srs, re.M)}
    assert defined, 'no use case headings found'
    bad: dict[str, list[int]] = {}
    for rid, cells in srs_requirements.items():
        if rid.startswith('NFR'):
            continue
        uc_cell = cells[2]                      # | ID | Requirement | UC | Priority | Verify |
        if uc_cell in {'—', '-', ''}:
            continue
        unknown = [int(n) for n in re.findall(r'\d+', uc_cell) if int(n) not in defined]
        if unknown:
            bad[rid] = unknown
    assert bad == {}, f'requirements naming a use case the SRS does not define: {bad}'


def test_trace05_the_documents_agree_on_their_scope_line():
    """The index line of test-plan.md states the active ranges; it must match what the SRS actually defines."""
    srs = SRS.read_text(encoding='utf-8')
    plan = PLAN.read_text(encoding='utf-8')
    fr = max(int(m.group(1)) for m in re.finditer(r'^\| FR-(\d+)', srs, re.M))
    nfr = max(int(m.group(1)) for m in re.finditer(r'^\| NFR-(\d+)', srs, re.M))
    uc = max(int(m.group(1)) for m in re.finditer(r'^### UC-(\d+)', srs, re.M))
    head = plan.split('\n## ', 1)[0]
    for label, n in (('FR', fr), ('NFR', nfr), ('UC', uc)):
        assert f'{label}-01…{n}' in head or f'{label}-01…{label}-{n}' in head, \
            f'test-plan.md header does not state {label}-01…{n}; it reads: {head.strip()[:300]}'
