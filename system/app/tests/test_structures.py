"""VIZ-05, VIZ-06: the predicted-structure store (plan-system 2.5).

The scientific risk of this section is the same one as 2.4, in a different costume: a residue number of a
predicted model means something only against the sequence the model was built on. If a model of another sequence
version were shown, every colour on it would sit on the wrong residue and look perfectly convincing. So the rule
these tests defend is that a model is served **only** when it is a full-length entry whose sequence is
byte-for-byte the one this service serves, and that every other case says which case it is.

The second rule is R-3: nothing leaves this computer unless the reader asked for it. `DF_ALPHAFOLD_FETCH` is off
by default, and the test proves the refusal happens before any request, not after one.

The colouring itself (VIZ-05) is asserted against the footprint in the frontend tests, where the numbers live;
here the API side is covered: the model that is served is the one whose sequence matches.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

import pytest

from tests.conftest import mk_client

# A minimal mmCIF: the parsing is 3Dmol's business, the bytes are this service's.
CIF = """data_AF-P12345-F1
#
loop_
_atom_site.group_PDB
_atom_site.id
_atom_site.auth_seq_id
_atom_site.B_iso_or_equiv
ATOM 1 1 95.12
ATOM 2 2 62.40
#
"""


def build_store(root: Path, *, accession: str, sequence: str, state: str = 'usable',
                reason: str | None = None, sequence_sha: str | None = None) -> Path:
    """A structure store on disk, as etl/fetch_alphafold.py writes one."""
    root.mkdir(parents=True, exist_ok=True)
    proteins: dict[str, dict] = {}
    if state == 'usable':
        name = f'AF-{accession}-F1-model_v6.cif.gz'
        blob = gzip.compress(CIF.encode(), mtime=0)
        (root / name).write_bytes(blob)
        proteins[accession] = {
            'state': 'usable', 'file': name, 'entry_id': f'AF-{accession}-F1', 'alphafold_version': 6,
            'model_created': '2025-08-01T00:00:00Z', 'global_plddt': 78.7,
            'fraction_plddt_very_low': 0.1, 'fraction_plddt_low': 0.1,
            'fraction_plddt_confident': 0.3, 'fraction_plddt_very_high': 0.5,
            'residues': len(sequence),
            'sequence_sha256': sequence_sha or hashlib.sha256(sequence.encode()).hexdigest(),
            'sha256_cif': hashlib.sha256(CIF.encode()).hexdigest(),
            'sha256_gz': hashlib.sha256(blob).hexdigest(),
            'bytes_cif': len(CIF), 'bytes_gz': len(blob),
            'retrieved_on': '2026-11-23T00:00:00+00:00',
            'source_url': f'https://alphafold.ebi.ac.uk/files/AF-{accession}-F1-model_v6.cif',
        }
    else:
        proteins[accession] = {'state': 'unusable', 'reason': reason, 'checked_on': '2026-11-23T00:00:00+00:00'}
    (root / 'manifest.json').write_text(json.dumps({
        'source': 'AlphaFold Protein Structure Database', 'license_name': 'CC BY 4.0',
        'reference_release': 'uniprot 2026_03', 'proteins': proteins}, indent=1))
    return root


def reference_sequence() -> str:
    """The sequence of P12345 in the miniature tree: what the service serves, and what a model must match."""
    from tests import minidata
    return minidata.PROTEINS['P12345'][2]


@pytest.fixture()
def client_with_store(mini, mini_db, dbcopy, tmp_path):
    """An instance whose structure store holds a usable model for P12345 and nothing else."""
    store = build_store(tmp_path / 'af', accession='P12345', sequence=reference_sequence())
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', alphafold_dir=store)
    with c:
        yield c, store


# --- the model that is served is the one whose sequence matches -------------------------------------------------

def test_viz05_a_matching_model_is_offered_with_its_version_and_confidence(client_with_store):
    c, _store = client_with_store
    body = c.get('/v1/proteins/P12345/structure').json()
    assert body['state'] == 'available' and body['reason'] is None
    assert body['entry_id'] == 'AF-P12345-F1' and body['alphafold_version'] == 6
    assert body['global_plddt'] == 78.7
    assert body['plddt_fractions']['very_high'] == 0.5
    assert body['reference_release'] == '2026_03'
    assert body['residues'] == len(reference_sequence())
    sources = {s['source_id']: s for s in body['provenance']['data_sources']}
    assert 'alphafold-db' in sources and 'CC BY 4.0' in sources['alphafold-db']['license_name']


def test_viz05b_the_file_is_the_prepared_bytes_and_names_its_source(client_with_store):
    c, store = client_with_store
    r = c.get('/v1/proteins/P12345/structure/file')
    assert r.status_code == 200
    assert 'AlphaFold' in r.headers['x-structure-attribution']
    # httpx decompresses the gzip; what arrives must be exactly what the store holds
    assert r.text == CIF
    assert gzip.decompress((store / 'AF-P12345-F1-model_v6.cif.gz').read_bytes()).decode() == r.text


def test_viz05c_a_model_of_another_sequence_is_not_served_at_all(mini, mini_db, dbcopy, tmp_path):
    """The case that matters. The manifest says `usable`, but it records a different sequence from the one this
    service serves, so the model must not be shown: its residue numbers would not be the tile's."""
    store = build_store(tmp_path / 'af', accession='P12345', sequence=reference_sequence(),
                        sequence_sha=hashlib.sha256(b'another sequence entirely').hexdigest())
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', alphafold_dir=store)
    with c:
        body = c.get('/v1/proteins/P12345/structure').json()
        assert body['state'] == 'sequence_not_comparable'
        assert 'no longer matches' in body['reason']
        assert body['entry_id'] is None
        assert c.get('/v1/proteins/P12345/structure/file').status_code == 404


@pytest.mark.parametrize(('reason', 'state', 'needle'), [
    ('absent_from_alphafold', 'absent_from_alphafold', 'no prediction'),
    ('partial_coverage', 'sequence_not_comparable', 'only part'),
    ('sequence_differs_from_reference', 'sequence_not_comparable', 'different sequence'),
    # the real store holds three of these: proteins of 4 600 to 6 900 residues that AlphaFold predicts in fragments
    ('no_canonical_entry_10_offered', 'sequence_not_comparable', 'overlapping fragments'),
])
def test_viz05d_each_recorded_reason_keeps_its_own_answer(mini, mini_db, dbcopy, tmp_path, reason, state, needle):
    store = build_store(tmp_path / 'af', accession='P12345', sequence=reference_sequence(),
                        state='unusable', reason=reason)
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', alphafold_dir=store)
    with c:
        body = c.get('/v1/proteins/P12345/structure').json()
    assert body['state'] == state
    assert needle in body['reason']


def test_viz05e_a_protein_not_in_the_store_says_so_rather_than_claiming_none_exists(client_with_store):
    """P22222 was never prepared. That is not the same as "AlphaFold has no model", and the answer must not
    pretend it is."""
    c, _store = client_with_store
    body = c.get('/v1/proteins/P22222/structure').json()
    assert body['state'] == 'not_prepared'
    assert 'DF_ALPHAFOLD_FETCH' in body['reason']
    assert c.get('/v1/proteins/P22222/structure/file').status_code == 404


def test_viz05f_an_unknown_accession_is_refused_not_answered(client_with_store):
    c, _store = client_with_store
    r = c.get('/v1/proteins/Q00000/structure')
    assert r.status_code == 404 and r.json()['code'] == 'UNKNOWN_ACCESSION'


def test_viz05g_without_a_store_the_deployment_says_so(mini, mini_db, dbcopy, tmp_path):
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', alphafold_dir=tmp_path / 'nothing-here')
    with c:
        body = c.get('/v1/proteins/P12345/structure').json()
    assert body['state'] == 'source_unavailable'


def test_viz05h_the_manifest_cannot_point_outside_the_store(mini, mini_db, dbcopy, tmp_path):
    """The manifest is a file on disk; it names a file **inside** the store and nothing else."""
    store = build_store(tmp_path / 'af', accession='P12345', sequence=reference_sequence())
    secret = tmp_path / 'secret.txt'
    secret.write_text('not a structure')
    manifest = json.loads((store / 'manifest.json').read_text())
    manifest['proteins']['P12345']['file'] = f'../{secret.name}'
    (store / 'manifest.json').write_text(json.dumps(manifest))
    c, _app = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws', alphafold_dir=store)
    with c:
        assert c.get('/v1/proteins/P12345/structure').json()['state'] != 'available'
        assert c.get('/v1/proteins/P12345/structure/file').status_code == 404


# --- VIZ-06: nothing leaves this computer unless it was asked for -----------------------------------------------

def test_viz06_fetching_is_off_by_default(mini, mini_db, dbcopy, tmp_path):
    from api.config import Settings
    assert Settings(database_url='sqlite://').alphafold_fetch is False


def test_viz06b_no_request_is_made_while_answering(client_with_store, monkeypatch):
    """Any outbound call fails the test, so the evidence is that none happens — not that one succeeded quietly."""
    import urllib.request

    def forbidden(*a, **k):                                   # pragma: no cover - the test fails if it runs
        raise AssertionError('the service must not reach the network while answering a structure request')

    monkeypatch.setattr(urllib.request, 'urlopen', forbidden)
    c, _store = client_with_store
    assert c.get('/v1/proteins/P12345/structure').status_code == 200
    assert c.get('/v1/proteins/P12345/structure/file').status_code == 200
    assert c.get('/v1/proteins/P22222/structure').json()['state'] == 'not_prepared'


def test_viz06c_the_fetch_path_sends_the_accession_and_nothing_else(monkeypatch):
    """When the reader does switch fetching on, the request carries one accession, a generic client name, and no
    trace of who is running it (R-3)."""
    import urllib.request

    from api import structures

    seen: list[tuple[str, dict]] = []

    class FakeResponse:
        def __init__(self, payload: bytes) -> None:
            self._p = payload

        def read(self, _n: int | None = None) -> bytes:
            return self._p

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        seen.append((req.full_url, dict(req.headers)))
        if '/api/prediction/' in req.full_url:
            return FakeResponse(json.dumps([{'entryId': 'AF-P12345-F1', 'uniprotStart': 1, 'uniprotEnd': 3,
                                             'uniprotSequence': 'ACD',
                                             'cifUrl': 'https://alphafold.ebi.ac.uk/files/AF-P12345-F1-model_v6.cif',
                                             'latestVersion': 6}]).encode())
        return FakeResponse(CIF.encode())

    monkeypatch.setattr(urllib.request, 'urlopen', fake_urlopen)
    cif, entry = structures.fetch('P12345', base_url=structures.API_BASE, timeout=5)
    assert cif == CIF.encode() and entry['entryId'] == 'AF-P12345-F1'
    assert [u for u, _ in seen] == [
        f'{structures.API_BASE}/P12345',
        'https://alphafold.ebi.ac.uk/files/AF-P12345-F1-model_v6.cif',
    ]
    for url, headers in seen:
        assert 'P12345' in url
        agent = {k.lower(): v for k, v in headers.items()}.get('User-agent'.lower(), '')
        assert agent == structures.USER_AGENT and '@' not in agent


def test_viz06d_the_fetch_path_refuses_anything_that_is_not_an_accession():
    from api import structures
    for bad in ('../etc/passwd', 'https://example.org/x', 'P12345/../..', '', 'notanaccession'):
        with pytest.raises(ValueError):
            structures.fetch(bad, base_url=structures.API_BASE, timeout=1)


def test_viz06e_a_model_offered_from_an_unexpected_host_is_refused(monkeypatch):
    """The accession is checked, but the URL still comes from the answer. It must point at AlphaFold's own files."""
    import urllib.request

    from api import structures

    class FakeResponse:
        def __init__(self, payload: bytes) -> None:
            self._p = payload

        def read(self, _n: int | None = None) -> bytes:
            return self._p

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        return FakeResponse(json.dumps([{'entryId': 'AF-P12345-F1', 'uniprotStart': 1, 'uniprotEnd': 3,
                                         'uniprotSequence': 'ACD',
                                         'cifUrl': 'https://elsewhere.example/AF-P12345-F1.cif',
                                         'latestVersion': 6}]).encode())

    monkeypatch.setattr(urllib.request, 'urlopen', fake_urlopen)
    with pytest.raises(ValueError):
        structures.fetch('P12345', base_url=structures.API_BASE, timeout=5)


# --- ETL-03 for this source: the licence gate covers the structure store too ------------------------------------

def _tree_with_structures(tmp_path, *, redistribution_ok: bool):
    """The miniature tree with a structure manifest registered as a source, like the real `sources.yaml`."""
    import yaml

    from tests import minidata
    from tests.conftest import fresh_db_url
    from tests.test_etl import migrate
    mini = minidata.build(tmp_path / 'tree')
    store = build_store(mini['topic'] / 'data' / 'raw' / 'alphafold-test', accession='P12345',
                        sequence=reference_sequence())
    doc = yaml.safe_load(mini['sources'].read_text())
    doc['sources'].append({
        'source_id': 'alphafold-test', 'name': 'AlphaFold test snapshot', 'version': 'v6 test',
        'citation': 'Jumper et al. 2021', 'url': None, 'license_name': 'CC BY 4.0',
        'license_class': 'open' if redistribution_ok else 'internal_only',
        'redistribution_ok': redistribution_ok, 'attribution_text': 'AlphaFold test attribution',
        'retrieved_on': '2026-11-23',
        'files': [{'role': 'structure_manifest', 'path': 'raw/alphafold-test/manifest.json',
                   'sha256': hashlib.sha256((store / 'manifest.json').read_bytes()).hexdigest()}]})
    mini['sources'].write_text(yaml.safe_dump(doc, sort_keys=False))
    url = fresh_db_url(tmp_path)
    migrate(url)
    return mini, url, store


def test_viz05i_the_structure_source_goes_through_the_licence_gate(tmp_path):
    """A structure snapshot that may not be redistributed stops the run, exactly as every other source does."""
    from etl import load as etl
    mini, url, _store = _tree_with_structures(tmp_path, redistribution_ok=False)
    with pytest.raises(etl.LicenceBlock):
        etl.run(url, mini['topic'], mini['sources'], mini['params'], 'all', mini['model_dir'])


def test_viz05j_a_registered_structure_snapshot_is_hashed_and_listed_as_a_source(tmp_path):
    """When it may be served, the ETL verifies the manifest hash and writes the row the viewer takes its
    attribution from. No structure row enters any table: the models stay files."""
    from sqlalchemy import text as sql

    from db.session import make_engine
    from etl import load as etl
    mini, url, store = _tree_with_structures(tmp_path, redistribution_ok=True)
    report = etl.run(url, mini['topic'], mini['sources'], mini['params'], 'all', mini['model_dir'])
    hashed = {Path(x['file']).name for x in report['inputs_verified']}
    assert 'manifest.json' in hashed, 'the manifest must be hashed by the gate like every other input'
    with make_engine(url).connect() as c:
        row = c.execute(sql("SELECT attribution_text, license_name FROM data_source "
                            "WHERE source_id = 'alphafold-test'")).one()
    assert row[0] == 'AlphaFold test attribution' and row[1] == 'CC BY 4.0'

    # and the viewer's attribution comes from that row, not from a copy in the code
    c2, _app = mk_client(mini, url, workspace_dir=tmp_path / 'ws2', alphafold_dir=store)
    with c2:
        body = c2.get('/v1/proteins/P12345/structure').json()
    assert body['state'] == 'available'
    assert [s['source_id'] for s in body['provenance']['data_sources'] if s['source_id'].startswith('alphafold')] \
        == ['alphafold-test']


def test_viz05k_a_tampered_manifest_stops_the_run(tmp_path):
    """The manifest pins every model's hash, so the manifest itself must be pinned: ETL-01."""
    from etl import load as etl
    mini, url, store = _tree_with_structures(tmp_path, redistribution_ok=True)
    (store / 'manifest.json').write_text('{"proteins": {}}')
    with pytest.raises(etl.HashMismatch):
        etl.run(url, mini['topic'], mini['sources'], mini['params'], 'all', mini['model_dir'])
