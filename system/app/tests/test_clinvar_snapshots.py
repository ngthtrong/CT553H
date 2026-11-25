"""DATA-04, DATA-05: a second ClinVar snapshot beside the one in use (plan-system 3.2).

DATA-04 is the rule that matters scientifically: updating the reference data must not change a saved analysis. An
analysis stores its own ClinVar overlay when it is saved (A-6, FR-22), so reopening it after a newer file is loaded —
and after that file is activated — must give the same variants, the same classifications and the same file date.

DATA-05 is the arithmetic: the difference the instance reports between two snapshots must equal what counting the
rows directly gives, for added, removed and reclassified alike.
"""
from __future__ import annotations

import uuid
from datetime import UTC, date, datetime

import pytest
from sqlalchemy import text

from db.session import make_engine
from tests.conftest import mk_client

SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'


def active_id(eng) -> str:
    with eng.begin() as c:
        return c.execute(text("SELECT snapshot_id FROM clinvar_snapshot WHERE state = 'active'")).scalar_one()


def load_second_snapshot(eng, *, file_date: date, added: list[dict], removed: list[int],
                         reclassified: dict[int, str]) -> str:
    """Copy the active snapshot into a new one, then apply the three kinds of change by hand.

    Building it from the active rows is what makes DATA-05 checkable: the expected numbers are exactly what was done
    here, not what an ETL run happened to produce.
    """
    new_id = str(uuid.uuid4())
    with eng.begin() as c:
        old_id = c.execute(text("SELECT snapshot_id FROM clinvar_snapshot WHERE state = 'active'")).scalar_one()
        src = c.execute(text('SELECT source_id, scope FROM clinvar_snapshot WHERE snapshot_id = :i'),
                        {'i': old_id}).mappings().one()
        c.execute(text('INSERT INTO clinvar_snapshot (snapshot_id, clinvar_file_date, source_id, scope, state, '
                       'loaded_at, variant_count, notes) VALUES (:i, :d, :s, :sc, :st, :t, 0, NULL)'),
                  {'i': new_id, 'd': file_date, 's': src['source_id'], 'sc': src['scope'], 'st': 'available',
                   't': datetime.now(UTC)})
        c.execute(text(
            'INSERT INTO clinvar_variant (snapshot_id, variation_id, uniprot_acc, protein_pos, ref_aa, alt_aa, '
            'clinsig, review_status, last_evaluated, clinvar_file_date, source_id) '
            'SELECT :new, variation_id, uniprot_acc, protein_pos, ref_aa, alt_aa, clinsig, review_status, '
            'last_evaluated, :d, source_id FROM clinvar_variant WHERE snapshot_id = :old'),
            {'new': new_id, 'old': old_id, 'd': file_date})
        for vid in removed:
            c.execute(text('DELETE FROM clinvar_variant WHERE snapshot_id = :i AND variation_id = :v'),
                      {'i': new_id, 'v': vid})
        for vid, sig in reclassified.items():
            c.execute(text('UPDATE clinvar_variant SET clinsig = :s WHERE snapshot_id = :i AND variation_id = :v'),
                      {'s': sig, 'i': new_id, 'v': vid})
        for row in added:
            c.execute(text(
                'INSERT INTO clinvar_variant (snapshot_id, variation_id, uniprot_acc, protein_pos, ref_aa, alt_aa, '
                'clinsig, review_status, last_evaluated, clinvar_file_date, source_id) '
                'VALUES (:i, :v, :a, :p, :r, :m, :c, NULL, NULL, :d, :s)'),
                {'i': new_id, 'd': file_date, 's': src['source_id'], **row})
        n = c.execute(text('SELECT COUNT(*) FROM clinvar_variant WHERE snapshot_id = :i'), {'i': new_id}).scalar_one()
        c.execute(text('UPDATE clinvar_snapshot SET variant_count = :n WHERE snapshot_id = :i'),
                  {'n': n, 'i': new_id})
    return new_id


@pytest.fixture()
def two_snapshots(mini, mini_db, dbcopy, tmp_path):
    """An instance whose ClinVar has a second, newer snapshot loaded beside the active one."""
    eng = make_engine(dbcopy)
    with eng.begin() as c:
        rows = [dict(r) for r in c.execute(text(
            'SELECT variation_id, uniprot_acc, protein_pos, ref_aa, alt_aa, clinsig FROM clinvar_variant '
            'ORDER BY variation_id')).mappings()]
    assert len(rows) >= 3, 'the miniature tree must hold a few ClinVar variants for this test to mean anything'
    removed = [rows[0]['variation_id']]
    target = rows[1]
    reclassified = {target['variation_id']: ('benign' if target['clinsig'] != 'benign' else 'pathogenic')}
    added = [{'v': 999_001, 'a': rows[0]['uniprot_acc'], 'p': rows[0]['protein_pos'],
              'r': rows[0]['ref_aa'], 'm': 'W' if rows[0]['ref_aa'] != 'W' else 'Y', 'c': 'vus'},
             {'v': 999_002, 'a': rows[0]['uniprot_acc'], 'p': rows[0]['protein_pos'],
              'r': rows[0]['ref_aa'], 'm': 'C' if rows[0]['ref_aa'] != 'C' else 'S', 'c': 'likely_pathogenic'}]
    new_id = load_second_snapshot(eng, file_date=date(2026, 11, 1), added=added, removed=removed,
                                  reclassified=reclassified)
    c, app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws')
    with c:
        yield c, eng, new_id, {'added': 2, 'removed': 1, 'reclassified': 1,
                               'reclassified_id': target['variation_id'],
                               'reclassified_to': reclassified[target['variation_id']],
                               'removed_id': removed[0], 'old_total': len(rows)}


# --- DATA-05 ------------------------------------------------------------------------------------------------------

def test_data05_the_reported_difference_equals_counting_the_rows(two_snapshots):
    c, eng, new_id, made = two_snapshots
    body = c.get('/v1/sources/clinvar').json()
    assert body['active'] is not None
    assert [s['snapshot_id'] for s in body['available']] == [new_id]
    diff = body['available'][0]['difference_from_active']

    counts = diff['counts']
    assert counts['added'] == made['added']
    assert counts['removed'] == made['removed']
    assert counts['reclassified'] == made['reclassified']
    assert counts['old_total'] == made['old_total']
    assert counts['new_total'] == made['old_total'] - made['removed'] + made['added']
    assert counts['unchanged'] == made['old_total'] - made['removed'] - made['reclassified']

    # the same numbers, counted directly against the database
    with eng.begin() as conn:
        old_id = conn.execute(text("SELECT snapshot_id FROM clinvar_snapshot WHERE state = 'active'")).scalar_one()
        direct = conn.execute(text(
            'SELECT (SELECT COUNT(*) FROM clinvar_variant n WHERE n.snapshot_id = :new AND n.variation_id NOT IN '
            '  (SELECT variation_id FROM clinvar_variant WHERE snapshot_id = :old)) AS added, '
            '(SELECT COUNT(*) FROM clinvar_variant o WHERE o.snapshot_id = :old AND o.variation_id NOT IN '
            '  (SELECT variation_id FROM clinvar_variant WHERE snapshot_id = :new)) AS removed, '
            '(SELECT COUNT(*) FROM clinvar_variant o JOIN clinvar_variant n ON n.variation_id = o.variation_id '
            '  AND n.snapshot_id = :new WHERE o.snapshot_id = :old AND o.clinsig <> n.clinsig) AS reclassified'),
            {'old': old_id, 'new': new_id}).mappings().one()
    assert counts['added'] == direct['added']
    assert counts['removed'] == direct['removed']
    assert counts['reclassified'] == direct['reclassified']


def test_data05b_the_sample_names_what_changed_and_says_what_it_was_before(two_snapshots):
    c, _eng, _new_id, made = two_snapshots
    diff = c.get('/v1/sources/clinvar').json()['available'][0]['difference_from_active']
    assert {v['variation_id'] for v in diff['added']} == {999_001, 999_002}
    assert [v['variation_id'] for v in diff['removed']] == [made['removed_id']]
    recl = diff['reclassified']
    assert len(recl) == 1 and recl[0]['variation_id'] == made['reclassified_id']
    assert recl[0]['clinsig'] == made['reclassified_to']
    assert recl[0]['clinsig_before'] != recl[0]['clinsig'], 'a reclassification must show both classifications'
    assert diff['truncated'] == {'added': 0, 'removed': 0, 'reclassified': 0}


def test_data05c_an_available_snapshot_does_not_answer_requests(two_snapshots):
    """The newly loaded file is there to be compared. Until it is activated, the overlay comes from the active one."""
    c, _eng, _new_id, made = two_snapshots
    body = c.get('/v1/sources/clinvar').json()
    assert body['active']['state'] == 'active'
    served = c.get('/v1/proteins/P12345/tiles/1/clinvar').json()
    assert served['clinvar_file_date'] == body['active']['clinvar_file_date']
    assert 999_001 not in {v['variation_id'] for v in served['variants']}, \
        'a variant that exists only in the available snapshot must not be served'
    assert 'activated' in body['note'] or 'activated' in body['note'].lower()


# --- DATA-04 ------------------------------------------------------------------------------------------------------

def activate(eng, snapshot_id: str) -> None:
    with eng.begin() as conn:
        conn.execute(text("UPDATE clinvar_snapshot SET state = 'available'"))
        conn.execute(text("UPDATE clinvar_snapshot SET state = 'active' WHERE snapshot_id = :i"), {'i': snapshot_id})


def test_data04_a_saved_analysis_is_unchanged_after_the_reference_is_updated(two_snapshots, mini, dbcopy, tmp_path):
    c, eng, new_id, made = two_snapshots
    pid = c.post('/v1/projects', json={'name': 'Before the update'}).json()['project_id']
    r = c.post(f'/v1/projects/{pid}/analyses', json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}})
    assert r.status_code == 201, r.text
    aid = r.json()['analysis_id']
    before = c.get(f'/v1/analyses/{aid}').json()
    overlay_before = before['snapshot']['annotations']['clinvar']
    csv_before = c.get(f'/v1/analyses/{aid}/export?format=csv').text

    activate(eng, new_id)

    # a *new* analysis sees the new file ...
    fresh = c.get('/v1/proteins/P12345/tiles/1/clinvar').json()
    assert fresh['clinvar_file_date'] == '2026-11-01'
    assert 999_001 in {v['variation_id'] for v in fresh['variants']}

    # ... and the saved one does not change, in any of the three places it can be read back
    after = c.get(f'/v1/analyses/{aid}').json()
    overlay_after = after['snapshot']['annotations']['clinvar']
    assert overlay_after == overlay_before, 'the stored ClinVar overlay of a saved analysis must not move'
    assert overlay_after['clinvar_file_date'] != '2026-11-01'
    assert 999_001 not in {v['variation_id'] for v in overlay_after['variants']}, \
        'a variant that only the newer file holds must not appear in an analysis saved before it'
    assert c.get(f'/v1/analyses/{aid}/export?format=csv').text == csv_before, 'the export must not move either'
    report = c.get(f'/v1/analyses/{aid}/report?format=html').text
    assert overlay_after['clinvar_file_date'] in report
    assert '2026-11-01' not in report, 'the report of a saved analysis must not show the newer file date'


def test_data04b_reopening_after_a_restart_still_reads_the_stored_overlay(two_snapshots, mini, dbcopy, tmp_path):
    """The same rule across a restart: a second client on the same database reads the stored snapshot, not the file."""
    c, eng, new_id, _made = two_snapshots
    pid = c.post('/v1/projects', json={'name': 'Across a restart'}).json()['project_id']
    aid = c.post(f'/v1/projects/{pid}/analyses',
                 json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}}).json()['analysis_id']
    stored = c.get(f'/v1/analyses/{aid}').json()['snapshot']['annotations']['clinvar']

    activate(eng, new_id)
    c2, _ = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws2')
    with c2:
        again = c2.get(f'/v1/analyses/{aid}').json()['snapshot']['annotations']['clinvar']
    assert again == stored
