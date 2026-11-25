"""ANN-02…04: the extended annotation layer, UniProt sequence features (plan-system 2.4).

Three things are worth testing and nothing else here is:

* **ANN-02, the licence gate.** A feature source that may not be redistributed must stop the run before a single
  feature row is written, exactly as for every other source (ETL-03, R-6).
* **ANN-03, the coordinates.** This is the scientific risk of the whole section. The features are curated on one
  UniProt release and the sequences served here are another, so a coordinate carries over only where the two
  sequences are identical. A protein whose sequence changed must yield **no** features and say so — never features
  at shifted positions, and never a bare empty list that reads as "nothing is annotated here".
* **ANN-04, the attribution.** UniProt is CC BY: the attribution has to reach the reader, in the response, in the
  analysis saved from it and in the file exported from that. The saved overlay must also survive a newer release
  being loaded and activated (A-6, FR-22, as DATA-04 asserts for ClinVar).

The miniature tree is built so these cases exist: P12345 keeps its sequence between the two releases and carries
six features of the loaded kinds, P22222 differs by one residue in the feature release, and O00001 is too short to
have a tile.
"""
from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime

import pytest
import yaml
from sqlalchemy import text

from db.session import make_engine
from tests import minidata
from tests.conftest import fresh_db_url, mk_client

FEATURE_SOURCE = f'uniprot-features-{minidata.FEATURE_RELEASE}'


@pytest.fixture()
def api(mini, mini_db, dbcopy, tmp_path):
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws')
    with c:
        yield c, make_engine(dbcopy)


# --- ANN-02: the licence gate ----------------------------------------------------------------------------------

def _tree(tmp_path, **kw):
    from tests.test_etl import migrate
    mini = minidata.build(tmp_path / 'tree', **kw)
    url = fresh_db_url(tmp_path)
    migrate(url)
    return mini, url


def _run(mini, url, **kw):
    from etl import load as etl
    return etl.run(url, mini['topic'], mini['sources'], mini['params'], 'all', mini['model_dir'], **kw)


def test_ann02_a_feature_source_that_may_not_be_redistributed_loads_nothing(tmp_path):
    """The gate is the same one every source goes through: the run aborts and the tables stay empty."""
    from etl import load as etl
    mini, url = _tree(tmp_path)
    doc = yaml.safe_load(mini['sources'].read_text())
    for s in doc['sources']:
        if s['source_id'] == FEATURE_SOURCE:
            s.update(redistribution_ok=False, license_class='internal_only')
    mini['sources'].write_text(yaml.safe_dump(doc, sort_keys=False))

    with pytest.raises(etl.LicenceBlock):
        _run(mini, url)

    with make_engine(url).connect() as c:
        assert c.execute(text('SELECT COUNT(*) FROM uniprot_feature')).scalar_one() == 0
        assert c.execute(text('SELECT COUNT(*) FROM feature_snapshot')).scalar_one() == 0


def test_ann02b_features_are_optional_and_their_absence_is_not_an_error(tmp_path):
    """`--features no` leaves an instance without the layer; the endpoint then refuses instead of inventing one."""
    mini, url = _tree(tmp_path)
    rep = _run(mini, url, features='no')
    assert 'uniprot_features' not in rep
    with make_engine(url).connect() as c:
        assert c.execute(text('SELECT COUNT(*) FROM feature_snapshot')).scalar_one() == 0
    c, _app = mk_client(mini, url, workspace_dir=tmp_path / 'ws2')
    with c:
        r = c.get('/v1/proteins/P12345/tiles/1/features')
    assert r.status_code == 503 and r.json()['code'] == 'SERVICE_UNAVAILABLE'


def test_ann02c_a_blocked_source_is_still_registered_but_holds_no_feature(mini_db):
    with make_engine(mini_db['url']).connect() as c:
        ids = {r[0] for r in c.execute(text('SELECT DISTINCT source_id FROM uniprot_feature'))}
    assert ids == {FEATURE_SOURCE}, 'only the registered feature source may own feature rows'


# --- ANN-03: the coordinates ------------------------------------------------------------------------------------

def test_ann03_feature_positions_are_the_release_coordinates_mapped_into_the_tile(api):
    """Tile 1 of P12345 is residues 1-28. Every feature overlapping it is reported with both coordinate systems,
    and `tile_start`/`tile_end` are the protein positions minus the tile offset — never a realignment."""
    c, _eng = api
    body = c.get('/v1/proteins/P12345/tiles/1/features').json()
    assert body['state'] == 'available'
    assert body['feature_release'] == minidata.FEATURE_RELEASE
    assert body['reference_release'] == '2026_03'
    by_kind = {f['kind']: f for f in body['features']}

    # a single modified residue at protein position 5 is position 5 of this tile
    assert by_kind['Modified residue']['start_pos'] == 5
    assert (by_kind['Modified residue']['tile_start'], by_kind['Modified residue']['tile_end']) == (5, 5)
    assert by_kind['Modified residue']['note'] == 'Phosphoserine; by CK1', 'GFF percent-encoding must be undone'
    assert by_kind['Modified residue']['evidence'] == 'ECO:0000250'

    # the ubiquitin cross-link, the reason this layer is interesting for degrons
    assert (by_kind['Cross-link']['start_pos'], by_kind['Cross-link']['tile_start']) == (12, 12)

    # a domain that runs past the end of the tile is clipped for display, not trimmed in the database
    assert (by_kind['Domain']['start_pos'], by_kind['Domain']['end_pos']) == (1, 40)
    assert (by_kind['Domain']['tile_start'], by_kind['Domain']['tile_end']) == (1, 28)

    # the disordered region 20-30 starts inside this tile and runs past its end
    assert (by_kind['Region']['start_pos'], by_kind['Region']['end_pos']) == (20, 30)
    assert (by_kind['Region']['tile_start'], by_kind['Region']['tile_end']) == (20, 28)

    # features outside the tile are not reported for it
    assert 'Motif' not in by_kind and 'Compositional bias' not in by_kind


def test_ann03b_a_feature_that_straddles_two_tiles_is_reported_in_both(api):
    """Tiles overlap by five residues (step 23, length 28), so one feature may belong to two tiles. Each tile maps
    it into its own coordinates; neither hides it."""
    c, _eng = api
    t1 = [f for f in c.get('/v1/proteins/P12345/tiles/1/features').json()['features'] if f['kind'] == 'Region']
    t2 = [f for f in c.get('/v1/proteins/P12345/tiles/2/features').json()['features'] if f['kind'] == 'Region']
    assert len(t1) == 1 and len(t2) == 1
    assert (t1[0]['tile_start'], t1[0]['tile_end']) == (20, 28)      # tile 1 covers 1-28
    assert (t2[0]['tile_start'], t2[0]['tile_end']) == (1, 7)        # tile 2 covers 24-51
    assert t1[0]['start_pos'] == t2[0]['start_pos'] == 20, 'the protein coordinate is the same in both'


def test_ann03c_a_protein_whose_sequence_changed_gets_no_feature_and_says_why(api):
    """The case that matters: P22222 differs by one residue between the two releases. Its curated feature is **not**
    loaded, and the overlay reports `sequence_not_comparable` — not an empty list, which would read as
    "this tile carries no annotation"."""
    c, eng = api
    body = c.get('/v1/proteins/P22222/tiles/1/features').json()
    assert body['state'] == 'sequence_not_comparable'
    assert body['features'] == []
    assert 'differs' in body['reason'] and 'realigned' in body['reason']
    with eng.connect() as conn:
        assert conn.execute(text("SELECT COUNT(*) FROM uniprot_feature WHERE uniprot_acc = 'P22222'"))\
            .scalar_one() == 0
        assert conn.execute(text('SELECT reason FROM feature_protein_excluded '
                                 "WHERE uniprot_acc = 'P22222'")).scalar_one() == 'sequence_changed'


def test_ann03d_no_feature_in_this_tile_is_distinct_from_not_comparable(api):
    """Tile 4 of P12345 (residues 70-97) overlaps the compositional bias. Tile 5 (93-120) carries none of the
    loaded kinds, and must say so as `no_match` with the absence spelled out."""
    c, _eng = api
    assert {f['kind'] for f in c.get('/v1/proteins/P12345/tiles/4/features').json()['features']} \
        == {'Compositional bias'}
    body = c.get('/v1/proteins/P12345/tiles/5/features').json()
    assert body['state'] == 'no_match'
    assert body['features'] == []
    assert 'not evidence' in body['reason'], 'absence of a feature is not evidence of none'


def test_ann03e_only_the_declared_kinds_are_loaded(mini_db):
    """The GFF holds a Helix; this service does not serve secondary structure, so it must not appear."""
    with make_engine(mini_db['url']).connect() as c:
        kinds = {r[0] for r in c.execute(text('SELECT DISTINCT kind FROM uniprot_feature'))}
        snap = c.execute(text('SELECT kinds, feature_count, protein_comparable, protein_not_comparable '
                              "FROM feature_snapshot WHERE state = 'active'")).mappings().one()
    declared = snap['kinds'] if isinstance(snap['kinds'], list) else json.loads(snap['kinds'])
    assert 'Helix' not in kinds
    assert kinds <= set(declared), 'a loaded kind must be one the snapshot declares'
    assert snap['protein_comparable'] == 2 and snap['protein_not_comparable'] == 1
    assert snap['feature_count'] == 7        # six of P12345, one of O00001


def test_ann03f_a_tile_outside_the_protein_is_refused_not_annotated(api):
    c, _eng = api
    assert c.get('/v1/proteins/P12345/tiles/99/features').status_code == 404
    assert c.get('/v1/proteins/O00001/tiles/1/features').status_code == 404      # 20 aa: no tile at all
    assert c.get('/v1/proteins/Q00000/tiles/1/features').status_code == 404


def test_ann03g_the_second_load_of_the_same_release_changes_nothing(tmp_path):
    """ETL-02 for this step: idempotence, so nothing is deleted and re-inserted on a repeat run."""
    mini, url = _tree(tmp_path)
    _run(mini, url)
    again = _run(mini, url)
    t = again['tables']['uniprot_feature']
    assert t.get('inserted', 0) == 0 and t.get('updated', 0) == 0 and t.get('deleted', 0) == 0
    assert t['unchanged'] == 7


# --- ANN-04: the attribution, and the saved overlay --------------------------------------------------------------

def test_ann04_the_response_carries_the_uniprot_attribution(api):
    c, _eng = api
    body = c.get('/v1/proteins/P12345/tiles/1/features').json()
    sources = {s['source_id']: s for s in body['provenance']['data_sources']}
    assert FEATURE_SOURCE in sources, 'the overlay must name the source its features came from'
    assert sources[FEATURE_SOURCE]['attribution_text']
    assert sources[FEATURE_SOURCE]['version'].startswith(f'release {minidata.FEATURE_RELEASE}')


def test_ann04b_a_saved_analysis_stores_the_overlay_and_the_release(api):
    c, _eng = api
    pid = c.post('/v1/projects', json={'name': 'Feature overlay'}).json()['project_id']
    r = c.post(f'/v1/projects/{pid}/analyses', json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}})
    assert r.status_code == 201, r.text
    ft = c.get(f"/v1/analyses/{r.json()['analysis_id']}").json()['snapshot']['annotations']['features']
    assert ft['state'] == 'available'
    assert ft['feature_release'] == minidata.FEATURE_RELEASE and ft['reference_release'] == '2026_03'
    assert {f['kind'] for f in ft['features']} == {'Modified residue', 'Cross-link', 'Region', 'Domain'}
    assert ft['sources'] and ft['sources'][0]['attribution_text']


def test_ann04c_the_export_names_the_source_the_release_and_the_state(api):
    c, _eng = api
    pid = c.post('/v1/projects', json={'name': 'Feature export'}).json()['project_id']
    aid = c.post(f'/v1/projects/{pid}/analyses',
                 json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}}).json()['analysis_id']
    csv = c.get(f'/v1/analyses/{aid}/export?format=csv').text
    head = csv.split('position,', 1)[0]
    assert '# uniprot_features_state=available' in head
    assert f'# uniprot_feature_release={minidata.FEATURE_RELEASE}' in head
    assert '# uniprot_reference_release=2026_03' in head
    assert f'# attribution={FEATURE_SOURCE}:' in head
    js = c.get(f'/v1/analyses/{aid}/export?format=json').json()
    assert js['snapshot']['annotations']['features']['features'], 'the JSON export carries the features themselves'


def test_ann04d_an_export_of_a_not_comparable_protein_says_so_rather_than_nothing(api):
    """An export must not be readable as "no features at these residues" when the truth is "not comparable"."""
    c, _eng = api
    pid = c.post('/v1/projects', json={'name': 'Not comparable'}).json()['project_id']
    # tile 1 of P22222 sits on the domain boundary, so scoring it needs the override; the overlay is the point here
    r = c.post(f'/v1/projects/{pid}/analyses',
               json={'request': {'uniprot_id': 'P22222', 'tile_index': 1, 'override_domain': True}})
    assert r.status_code == 201, r.text
    aid = r.json()['analysis_id']
    head = c.get(f'/v1/analyses/{aid}/export?format=csv').text.split('position,', 1)[0]
    assert '# uniprot_features_state=sequence_not_comparable' in head
    assert '# uniprot_features_reason=' in head


def test_ann04e_a_typed_sequence_is_not_annotated_and_does_not_claim_to_be(api, mini):
    c, _eng = api
    seq = minidata.PROTEINS['P12345'][2][:28]
    pid = c.post('/v1/projects', json={'name': 'Typed'}).json()['project_id']
    r = c.post(f'/v1/projects/{pid}/analyses', json={'request': {'sequence': seq}})
    assert r.status_code == 201, r.text
    ft = c.get(f"/v1/analyses/{r.json()['analysis_id']}").json()['snapshot']['annotations']['features']
    assert ft['state'] == 'mapping_unavailable' and ft['features'] == []
    assert 'no verified UniProt mapping' in ft['reason']


def _second_snapshot(eng) -> str:
    """A newer feature release loaded beside the active one, with one feature moved and one added."""
    new_id = str(uuid.uuid4())
    with eng.begin() as c:
        src = c.execute(text("SELECT source_id, kinds, reference_release FROM feature_snapshot "
                             "WHERE state = 'active'")).mappings().one()
        c.execute(text('INSERT INTO feature_snapshot (snapshot_id, source_id, feature_release, reference_release, '
                       'kinds, state, loaded_at, feature_count, protein_comparable, protein_not_comparable, notes) '
                       "VALUES (:i, :s, '2027_01', :rr, :k, 'available', :t, 1, 2, 1, NULL)"),
                  {'i': new_id, 's': src['source_id'], 'rr': src['reference_release'],
                   'k': src['kinds'] if isinstance(src['kinds'], str) else '["Motif"]', 't': datetime.now(UTC)})
        c.execute(text('INSERT INTO uniprot_feature (snapshot_id, uniprot_acc, feature_index, kind, start_pos, '
                       "end_pos, note, evidence, source_id) VALUES (:i, 'P12345', 1, 'Motif', 3, 9, "
                       "'Added in the newer release', NULL, :s)"),
                  {'i': new_id, 's': src['source_id']})
    return new_id


def test_ann04f_a_saved_overlay_survives_a_newer_release_being_activated(api):
    """A-6 and FR-22 for this layer, the same rule DATA-04 asserts for ClinVar: what a new analysis sees changes,
    what a saved one shows does not."""
    c, eng = api
    pid = c.post('/v1/projects', json={'name': 'Before the new release'}).json()['project_id']
    aid = c.post(f'/v1/projects/{pid}/analyses',
                 json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}}).json()['analysis_id']
    before = c.get(f'/v1/analyses/{aid}').json()['snapshot']['annotations']['features']
    csv_before = c.get(f'/v1/analyses/{aid}/export?format=csv').text

    new_id = _second_snapshot(eng)
    served_before_activation = c.get('/v1/proteins/P12345/tiles/1/features').json()
    assert served_before_activation['feature_release'] == minidata.FEATURE_RELEASE, \
        'a loaded snapshot must not answer requests until it is activated'

    with eng.begin() as conn:
        conn.execute(text("UPDATE feature_snapshot SET state = 'available'"))
        conn.execute(text("UPDATE feature_snapshot SET state = 'active' WHERE snapshot_id = :i"), {'i': new_id})

    fresh = c.get('/v1/proteins/P12345/tiles/1/features').json()
    assert fresh['feature_release'] == '2027_01'
    assert [f['note'] for f in fresh['features']] == ['Added in the newer release']

    after = c.get(f'/v1/analyses/{aid}').json()['snapshot']['annotations']['features']
    assert after == before, 'the saved overlay must not change when a newer release is activated'
    assert c.get(f'/v1/analyses/{aid}/export?format=csv').text == csv_before
