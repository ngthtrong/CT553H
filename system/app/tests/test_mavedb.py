"""DATA-01…03: importing a MaveDB score set by URN (plan-system 3.1).

DATA-01 maps a score set onto the tiles of the loaded reference and checks every row the ordinary import pipeline
then validates: the tile sequence comes from the reference, the position is inside the tile, overlapping positions
appear in both tiles, and a variant whose reference residue disagrees is reported rather than guessed at. One test
runs against the **real** prepared files (`realdata`), so the parser is checked on what MaveDB actually serves.

DATA-02 is the privacy rule: with fetching off, a URN that is not prepared on this computer is refused and **no
network call is made at all** — asserted by making any call fail the test.

DATA-03 is the scientific rule: a MaveDB score is not GPS ΔPSI, so the dataset is staged as an incomparable endpoint
and a comparison keeps it separate, with no pooled metric (FR-30).
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from api import mavedb
from degron_footprint.errors import DomainError
from degron_footprint.validation import tile_bounds
from tests.conftest import mk_client

REAL_DIR = Path('/home/ngthtrong/CT553H/data/raw/mavedb')
THREE = {v: k for k, v in mavedb.THREE_TO_ONE.items()}


def score_set_files(acc: str, seq: str, variants: list[tuple[int, str, str, str]], *, urn: str,
                    licence: str = 'CC0') -> tuple[bytes, bytes]:
    """A score set in MaveDB's own shape, for a protein this instance actually holds."""
    meta = {
        'urn': urn, 'title': f'Synthetic set for {acc}', 'numVariants': len(variants),
        'license': {'shortName': licence, 'longName': f'{licence} (test)'},
        'targetGenes': [{'name': 'GENE1', 'uniprotIdFromMappedMetadata': acc}],
    }
    lines = ['accession,hgvs_pro,score,sd']
    for pos, wt, mut, score in variants:
        hgvs = f'p.{THREE[wt]}{pos}{THREE[mut]}' if mut in THREE else f'p.{THREE[wt]}{pos}{mut}'
        lines.append(f'{urn}#{pos},{hgvs},{score},0.1')
    return json.dumps(meta).encode(), ('\n'.join(lines) + '\n').encode()


@pytest.fixture()
def reference(mini_db):
    """(accession, release, sequence) of a protein of the loaded miniature reference."""
    from sqlalchemy import select, text

    from db.models import Protein
    from db.session import make_engine
    with make_engine(mini_db['url']).connect() as c:
        row = c.execute(select(Protein.uniprot_acc, Protein.uniprot_release, Protein.sequence)
                        .where(Protein.uniprot_acc == 'P12345')).one()
        assert c.execute(text('SELECT 1')).scalar_one() == 1
    return row.uniprot_acc, row.uniprot_release, row.sequence


# --- DATA-01: the mapping ------------------------------------------------------------------------------------------

def test_data01_a_prepared_score_set_maps_onto_the_tiles_of_the_reference(reference, tmp_path):
    acc, release, seq = reference
    start1, end1 = tile_bounds(1)
    start2, _ = tile_bounds(2)
    overlap_pos = start2 + 2                      # inside tile 1 and tile 2 (tiles step 23 and are 28 long)
    assert start1 <= overlap_pos <= end1

    picks = [(5, seq[4], 'A' if seq[4] != 'A' else 'G', '1.5'),
             (overlap_pos, seq[overlap_pos - 1], 'W' if seq[overlap_pos - 1] != 'W' else 'Y', '-0.25')]
    meta, scores = score_set_files(acc, seq, picks, urn='urn:mavedb:00000001-a-1')
    ss = mavedb.read_score_set(meta, scores)
    assert ss.uniprot_acc == acc and ss.licence == 'CC0' and len(ss.variants) == 2

    mapped = mavedb.to_import_csv(ss, (release, seq), now=datetime(2026, 11, 23, tzinfo=UTC))
    rows = [r.split(',') for r in mapped.csv_bytes.decode().strip().split('\n')]
    header, body = rows[0], rows[1:]
    assert header[:7] == ['peptide_id', 'wt_sequence', 'position', 'wt_aa', 'mut_aa', 'observed_value', 'replicate_id']

    # the tile sequence is the reference's own, the position is inside the tile, and wt_aa agrees with both
    for r in body:
        rec = dict(zip(header, r, strict=True))
        start = int(rec['start_pos'])
        assert rec['wt_sequence'] == seq[start - 1:start + 27]
        assert 1 <= int(rec['position']) <= 28
        assert rec['wt_aa'] == rec['wt_sequence'][int(rec['position']) - 1]
        assert rec['uniprot_id'] == acc and rec['reference_release'] == release
        assert rec['replicate_id'] == 'mavedb'

    # a position in the overlap of two tiles is reported in both, with its own within-tile position
    for_overlap = [dict(zip(header, r, strict=True)) for r in body
                   if int(r[header.index('start_pos')]) + int(r[header.index('position')]) - 1 == overlap_pos]
    assert len(for_overlap) == 2, 'a position shared by two tiles must appear in both, never merged'
    assert {x['peptide_id'] for x in for_overlap} == {f'{acc}_t1', f'{acc}_t2'}
    assert len({x['position'] for x in for_overlap}) == 2

    counts = mapped.report['counts']
    assert counts['variants_read'] == 2 and counts['mapped'] == 2 and counts['rows'] == 3
    assert counts['reference_mismatch'] == 0
    assert mapped.report['licence'] == 'CC0' and mapped.report['urn'] == 'urn:mavedb:00000001-a-1'
    assert mapped.report['scores_sha256'] and mapped.report['metadata_sha256']


def test_data01b_a_variant_the_reference_contradicts_is_reported_not_guessed(reference):
    acc, release, seq = reference
    wrong = 'A' if seq[4] != 'A' else 'G'          # claim a residue the reference does not have at position 5
    meta, scores = score_set_files(acc, seq, [(5, wrong, 'W', '1.0')], urn='urn:mavedb:00000002-a-1')
    mapped = mavedb.to_import_csv(mavedb.read_score_set(meta, scores), (release, seq))
    assert mapped.report['counts'] == {**mapped.report['counts'], 'reference_mismatch': 1, 'mapped': 0, 'rows': 0}
    assert mapped.csv_bytes.decode().strip().count('\n') == 0, 'only the header: nothing was mapped'


def test_data01c_a_score_set_without_an_accession_or_outside_the_reference_is_refused(reference):
    acc, release, seq = reference
    meta = json.dumps({'urn': 'urn:mavedb:00000003-a-1', 'title': 'No target',
                       'license': {'shortName': 'CC0'}, 'targetGenes': [{'name': 'X'}]}).encode()
    scores = b'accession,hgvs_pro,score\nx,p.Met1Val,1.0\n'
    ss = mavedb.read_score_set(meta, scores)
    with pytest.raises(DomainError) as exc:
        mavedb.to_import_csv(ss, (release, seq))
    assert 'no UniProt accession' in exc.value.message

    meta2, scores2 = score_set_files('P99999', seq, [(5, seq[4], 'W', '1.0')], urn='urn:mavedb:00000004-a-1')
    with pytest.raises(DomainError) as exc2:
        mavedb.to_import_csv(mavedb.read_score_set(meta2, scores2), None)
    assert 'not in the loaded reference' in exc2.value.message


@pytest.mark.parametrize('hgvs,reason', [
    ('p.Met1=', 'not_a_single_missense'),
    ('p.Met1Ter', 'non_standard_residue'),
    ('p.[Met1Val;Thr2Ser]', 'not_a_single_missense'),
    ('NA', 'no_protein_variant'),
    ('c.3G>T', 'not_a_single_missense'),
])
def test_data01d_only_a_single_missense_substitution_is_read(hgvs, reason):
    meta = json.dumps({'urn': 'urn:mavedb:00000005-a-1', 'license': {'shortName': 'CC0'},
                       'targetGenes': [{'uniprotIdFromMappedMetadata': 'P12345'}]}).encode()
    ss = mavedb.read_score_set(meta, f'accession,hgvs_pro,score\nx,{hgvs},1.0\n'.encode())
    assert ss.variants == []
    assert ss.skipped == {reason: 1}


def test_data01e_a_row_without_a_score_keeps_a_reason_and_is_never_read_as_zero(reference):
    acc, release, seq = reference
    meta, scores = score_set_files(acc, seq, [(5, seq[4], 'W', 'NA')], urn='urn:mavedb:00000006-a-1')
    mapped = mavedb.to_import_csv(mavedb.read_score_set(meta, scores), (release, seq))
    body = mapped.csv_bytes.decode().strip().split('\n')[1:]
    assert len(body) == 1
    rec = dict(zip(mapped.csv_bytes.decode().split('\n')[0].split(','), body[0].split(','), strict=True))
    assert rec['observed_value'] == '' and 'without a score' in rec['missing_reason']
    assert mapped.report['counts']['missing_value'] == 1


@pytest.mark.realdata
def test_data01f_the_parser_reads_a_real_prepared_score_set():
    """The 26 CC0 score sets prepared for this project: the parser must read what MaveDB actually serves."""
    if not REAL_DIR.is_dir():
        pytest.skip('the prepared MaveDB snapshot is not on this computer')
    ss = mavedb.load('urn:mavedb:00000013-a-1', directory=REAL_DIR, fetch_enabled=False, base_url='', timeout=1)
    assert ss.urn == 'urn:mavedb:00000013-a-1'
    assert ss.licence == 'CC0' and ss.uniprot_acc == 'P60484'
    assert ss.n_variants_declared == 4409
    assert len(ss.variants) == 4112, 'single missense substitutions of this set'
    assert ss.skipped == {'not_a_single_missense': 157, 'non_standard_residue': 140}
    assert len(ss.variants) + sum(ss.skipped.values()) == ss.n_variants_declared
    assert all(v.wt_aa != v.mut_aa and v.protein_pos >= 1 for v in ss.variants)


# --- DATA-02: nothing leaves this computer unless it is asked for ---------------------------------------------------

def test_data02_without_opt_in_an_unprepared_urn_is_refused_and_nothing_is_sent(monkeypatch, tmp_path):
    called: list[str] = []

    def explode(*a, **k):
        called.append('urlopen')
        raise AssertionError('the fetch path must not be reached when DF_MAVEDB_FETCH is off')

    monkeypatch.setattr('urllib.request.urlopen', explode)
    with pytest.raises(DomainError) as exc:
        mavedb.load('urn:mavedb:09999999-a-1', directory=tmp_path, fetch_enabled=False,
                    base_url='http://must-not-be-used.invalid', timeout=1)
    assert called == [], 'no network call may be made'
    assert 'DF_MAVEDB_FETCH=1' in exc.value.message
    assert 'sends the URN alone' in exc.value.message


def test_data02b_the_endpoint_refuses_an_unprepared_urn_without_reaching_the_network(mini, dbcopy, tmp_path,
                                                                                     monkeypatch):
    def explode(*a, **k):
        raise AssertionError('the API must not reach MaveDB with fetching off')

    monkeypatch.setattr('urllib.request.urlopen', explode)
    c, _ = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', mavedb_dir=tmp_path / 'empty', mavedb_fetch=False)
    with c:
        pid = c.post('/v1/projects', json={'name': 'MaveDB'}).json()['project_id']
        r = c.post(f'/v1/projects/{pid}/datasets/mavedb', json={'urn': 'urn:mavedb:09999999-a-1'})
        assert r.status_code == 422, r.text
        assert r.json()['code'] == 'IMPORT_INVALID'
        assert 'DF_MAVEDB_FETCH=1' in r.json()['message']
        assert c.get(f'/v1/projects/{pid}/datasets').json()['total'] == 0


@pytest.mark.parametrize('bad', ['https://api.mavedb.org/score-sets/urn:mavedb:00000013-a-1',
                                 '../../../etc/passwd', 'urn:mavedb:00000013-a-1/../x', '00000013-a-1', '',
                                 'urn:other:00000013-a-1'])
def test_data02c_only_a_urn_is_accepted(bad):
    with pytest.raises(DomainError) as exc:
        mavedb.parse_urn(bad)
    assert exc.value.field == 'urn'
    assert 'only the URN is ever sent' in exc.value.message


# --- DATA-03: an incomparable endpoint stays separate ---------------------------------------------------------------

@pytest.fixture()
def staged(mini, mini_db, dbcopy, tmp_path):
    """A MaveDB score set of the miniature reference, staged through the ordinary pipeline."""
    from sqlalchemy import select

    from db.models import Protein
    from db.session import make_engine
    with make_engine(dbcopy).connect() as conn:
        row = conn.execute(select(Protein.uniprot_acc, Protein.uniprot_release, Protein.sequence)
                           .where(Protein.uniprot_acc == 'P12345')).one()
    acc, release, seq = row.uniprot_acc, row.uniprot_release, row.sequence
    directory = tmp_path / 'mavedb'
    directory.mkdir()
    picks = [(5, seq[4], 'A' if seq[4] != 'A' else 'G', '1.5'), (7, seq[6], 'W' if seq[6] != 'W' else 'Y', '0.2')]
    meta, scores = score_set_files(acc, seq, picks, urn='urn:mavedb:00000007-a-1')
    (directory / 'urn_mavedb_00000007-a-1.json').write_bytes(meta)
    (directory / 'urn_mavedb_00000007-a-1.scores.csv').write_bytes(scores)
    c, _ = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', mavedb_dir=directory, mavedb_fetch=False)
    with c:
        yield c, acc, release


def test_data03_a_mavedb_dataset_is_staged_as_an_incomparable_endpoint(staged):
    c, acc, _release = staged
    pid = c.post('/v1/projects', json={'name': 'MaveDB import'}).json()['project_id']
    r = c.post(f'/v1/projects/{pid}/datasets/mavedb', json={'urn': 'urn:mavedb:00000007-a-1'})
    assert r.status_code == 201, r.text
    body = r.json()
    d, rep = body['dataset'], body['mavedb']

    # the ordinary pipeline: staged, not committed, with its own validation counts (FR-28)
    assert d['state'] == 'staged' and d['counts']['valid'] >= 2
    assert d['metadata']['compatibility'] == 'other', 'a MaveDB score is not GPS ΔPSI'
    assert 'urn:mavedb:00000007-a-1' in d['metadata']['assay'] and 'CC0' in d['metadata']['source']
    assert 'not used for training' in d['metadata']['rights_note']
    assert rep['counts']['mapped'] == 2 and rep['licence'] == 'CC0'
    assert 'own scale' in rep['note']

    # committing is still the user's explicit step
    committed = c.post(f"/v1/datasets/{d['dataset_id']}", json={'action': 'commit', 'acknowledge_warnings': True})
    assert committed.status_code == 200, committed.text
    assert committed.json()['state'] == 'committed'


def test_data03b_a_comparison_keeps_it_separate_and_pools_no_metric(staged):
    c, acc, _release = staged
    pid = c.post('/v1/projects', json={'name': 'MaveDB compare'}).json()['project_id']
    did = c.post(f'/v1/projects/{pid}/datasets/mavedb',
                 json={'urn': 'urn:mavedb:00000007-a-1'}).json()['dataset']['dataset_id']
    assert c.post(f'/v1/datasets/{did}', json={'action': 'commit', 'acknowledge_warnings': True}).status_code == 200
    aid = c.post(f'/v1/projects/{pid}/analyses',
                 json={'request': {'uniprot_id': acc, 'tile_index': 1}}).json()['analysis_id']

    r = c.post(f'/v1/analyses/{aid}/comparisons', json={'dataset_id': did, 'replicate_id': 'mavedb'})
    assert r.status_code == 201, r.text
    cmp = r.json()
    assert cmp['compatible'] is False, 'an incomparable endpoint must not be declared comparable'
    assert cmp['mae'] is None and cmp['spearman'] is None, 'no pooled metric across two endpoints (FR-30)'
    assert cmp['metric_unavailable_reason']
    assert cmp['matched'] >= 1, 'the rows still line up by substitution, they are just not pooled'
