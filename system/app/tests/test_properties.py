"""PROP-01…06: property-based tests of the sequence inputs (plan-system H-5, tip-system §2.4, 29 Nov 2026).

The fixed cases elsewhere check the inputs someone thought of. These generate them: any text, any mix of case and
whitespace, any length, control characters, and the non-ASCII letters that Python upper-cases into ASCII ones. The
last group found a real defect on its first run (PROP-02): `str.upper()` was applied before the character check, so
`ı` was scored as `I`, `ſ` as `S`, and in a whole protein `ß` became `SS` and shifted every later tile by one residue.
"""
from __future__ import annotations

import re

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from api.config import Settings
from api.importer import validate as validate_import
from api.jobs import _protein_items
from degron_footprint.constants import AAS, TILE_LEN, TILE_STEP
from degron_footprint.errors import DomainError
from degron_footprint.validation import ascii_upper, n_tiles, normalize_sequence, tile_sequence

# Letters outside ASCII whose upper case is, or contains, an ASCII amino-acid letter. Each one is a mistyped
# character, never an amino acid; the list is checked against Python itself below so it cannot drift.
TRAPS = ['\u0131', '\u017f', '\u00df', '\ufb00', '\ufb01', '\ufb05', '\ufb06', '\u1e96']
ASCII_WS = st.sampled_from([' ', '\t', '\n', '\r\n', '  '])
tiles28 = st.text(alphabet=AAS, min_size=TILE_LEN, max_size=TILE_LEN)
case_mixed = tiles28.flatmap(lambda s: st.lists(st.booleans(), min_size=len(s), max_size=len(s)).map(
    lambda flags: ''.join(c.lower() if f else c for c, f in zip(s, flags, strict=True))))

FAST = settings(max_examples=60, deadline=None)


def test_traps_are_what_they_claim():
    for ch in TRAPS:
        assert not ch.isascii()
        assert any(c in AAS for c in ch.upper()), ch          # upper-casing alone would have let it through


# ---- PROP-01: normalize_sequence is total, coded and idempotent ------------------------------------------------------
@FAST
@given(st.text(max_size=60))
def test_prop01_any_text_is_accepted_as_28_aas_or_refused_with_a_code(raw):
    try:
        seq = normalize_sequence(raw)
    except DomainError as e:
        assert e.code in ('INVALID_LENGTH', 'INVALID_CHARACTER') and e.status == 422
        return
    assert len(seq) == TILE_LEN and set(seq) <= set(AAS)
    assert raw.strip().isascii() and raw.strip().upper() == seq     # nothing but case and outer whitespace changed
    assert normalize_sequence(seq) == seq                          # idempotent


# ---- PROP-02: a non-ASCII letter is never read as an amino acid ------------------------------------------------------
@FAST
@given(tiles28, st.integers(0, TILE_LEN - 1), st.sampled_from(TRAPS))
def test_prop02_non_ascii_letters_are_refused_not_upper_cased_into_amino_acids(seq, i, trap):
    bad = seq[:i] + trap + seq[i + 1:]
    with pytest.raises(DomainError) as e:
        normalize_sequence(bad)
    assert e.value.code == 'INVALID_CHARACTER'
    assert ascii_upper(bad) is None


# ---- PROP-03: case and outer whitespace do not change the tile -------------------------------------------------------
@FAST
@given(case_mixed, ASCII_WS, ASCII_WS)
def test_prop03_case_and_outer_whitespace_are_normalised(mixed, before, after):
    assert normalize_sequence(before + mixed + after) == mixed.upper()


@FAST
@given(tiles28, st.integers(1, TILE_LEN - 1), st.sampled_from(['\x00', '\x07', '\x1b', '\x7f', '\x0b']))
def test_prop03b_an_inner_control_character_is_refused(seq, i, ctl):
    with pytest.raises(DomainError) as e:
        normalize_sequence(seq[:i] + ctl + seq[i:])
    assert e.value.code in ('INVALID_LENGTH', 'INVALID_CHARACTER')


# ---- PROP-04: the endpoint never answers 5xx to any sequence (REG-01 on the read path) -------------------------------
@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.one_of(st.text(max_size=40), tiles28.map(lambda s: s[:5] + '\x00' + s[6:]),
                 tiles28.flatmap(lambda s: st.sampled_from(TRAPS).map(lambda t: s[:3] + t + s[4:]))))
def test_prop04_predict_answers_200_or_a_coded_422_never_5xx(client, raw):
    r = client.post('/v1/predict', json={'sequence': raw})
    assert r.status_code in (200, 422), (r.status_code, r.text[:200])
    if r.status_code == 422:
        assert r.json()['code'] in ('INVALID_LENGTH', 'INVALID_CHARACTER', 'INVALID_REQUEST')
        # the input is not echoed back (NFR-09). Only for input long enough that it cannot occur inside the fixed message
        # text by chance: 'ds' is a substring of "amino acids", and Hypothesis found exactly that on 5 Dec 2026.
        assert raw not in r.text or len(raw) < 8


# ---- PROP-05: whole-protein tiling is exact, and a non-ASCII letter cannot shift it ----------------------------------
proteins = st.text(alphabet=AAS, min_size=TILE_LEN, max_size=200)


@FAST
@given(proteins, st.lists(st.tuples(st.integers(0, 199), ASCII_WS), max_size=6), st.booleans())
def test_prop05_tiles_of_a_typed_protein_match_the_cleaned_sequence(seq, spaces, lower):
    typed = seq.lower() if lower else seq
    for pos, ws in sorted(spaces, reverse=True):                   # whitespace anywhere, as pasted from a FASTA
        typed = typed[:pos] + ws + typed[pos:]
    items, _, _ = _protein_items(None, {'input_id': 'p', 'sequence': typed}, Settings())  # type: ignore[arg-type]
    assert len(items) == n_tiles(len(seq))
    for it in items:
        start = (it['tile_index'] - 1) * TILE_STEP + 1
        assert (it['start_pos'], it['end_pos']) == (start, start + TILE_LEN - 1)
        assert tile_sequence(seq, it['tile_index']) is not None


@FAST
@given(proteins, st.integers(0, TILE_LEN - 1), st.sampled_from(TRAPS))
def test_prop05b_a_non_ascii_letter_in_a_protein_is_refused(seq, i, trap):
    with pytest.raises(DomainError) as e:
        _protein_items(None, {'input_id': 'p', 'sequence': seq[:i] + trap + seq[i + 1:]}, Settings())  # type: ignore[arg-type]
    assert e.value.code == 'INVALID_CHARACTER'


# ---- PROP-06: an imported row with a non-ASCII letter is rejected, not mapped --------------------------------------
META = {'name': 'n', 'assay': 'a', 'endpoint': 'DeltaPSI', 'units': 'PSI', 'source': 's',
        'reference_description': 'r', 'compatibility': 'other'}


@FAST
@given(tiles28, st.integers(1, TILE_LEN), st.sampled_from(TRAPS), st.sampled_from(['wt_sequence', 'wt_aa', 'mut_aa']))
def test_prop06_import_rows_with_non_ascii_letters_are_rejected(seq, pos, trap, where):
    wt = seq[pos - 1]
    mut = next(a for a in AAS if a != wt)
    row = {'peptide_id': 'p1', 'wt_sequence': seq, 'position': str(pos), 'wt_aa': wt, 'mut_aa': mut,
           'observed_value': '0.5', 'replicate_id': 'r1'}
    if where == 'wt_sequence':
        row['wt_sequence'] = seq[:pos - 1] + trap + seq[pos:]
    else:
        row[where] = trap
    header = list(row)
    data = (','.join(header) + '\n' + ','.join(row[h] for h in header) + '\n').encode()
    rep = validate_import(data, META, 100, lambda acc: None)
    assert rep.counts['valid'] == 0 and rep.counts['rejected'] == 1, rep.issues
    assert not rep.rows or all(r.get('status') != 'valid' for r in rep.rows)
    assert not re.search('[^\x00-\x7f]', ''.join(str(r.get('mut_aa', '')) for r in rep.rows if r.get('status') == 'valid'))
