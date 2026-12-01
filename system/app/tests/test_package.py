"""DATA-06…08: the project package (plan-system 3.6).

DATA-06 exports a project that holds everything a project can hold — a saved analysis with its cells, a job, a
committed dataset with its file, and both kinds of comparison — then imports it into a **fresh database and a fresh
workspace**, and compares the numbers that came out with the numbers that went in.

DATA-07 damages the package in the ways that matter (a flipped byte, a missing entry, a renamed entry, a path that
tries to escape, something that is not a zip at all) and requires each one to be refused with nothing created.

DATA-08 presents a package written on another database schema and requires a message that names both revisions.
"""
from __future__ import annotations

import io
import json
import zipfile

import pytest

from api import package
from tests.conftest import copy_db, mk_client

SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'
CSV = ['peptide_id,wt_sequence,position,wt_aa,mut_aa,observed_value,replicate_id,missing_reason',
       f'p1,{SEQ},1,D,A,0.5,r1,', f'p1,{SEQ},1,D,A,0.7,r2,', f'p1,{SEQ},2,I,A,0.2,r1,',
       f'p1,{SEQ},3,M,A,,r1,below detection']


@pytest.fixture()
def source(mini, dbcopy, tmp_path):
    """An instance holding one full project, and a second empty instance to import into."""
    c, _ = mk_client(mini, dbcopy, workspace_dir=tmp_path / 'ws-a')
    with c:
        yield c, mini, tmp_path


def fill(c) -> dict:
    """Build a project with an analysis, a job, a committed dataset and the two kinds of comparison."""
    pid = c.post('/v1/projects', json={'name': 'Package source', 'description': 'everything a project holds'}) \
        .json()['project_id']

    a1 = c.post(f'/v1/projects/{pid}/analyses',
                json={'request': {'uniprot_id': 'P12345', 'tile_index': 1}}).json()['analysis_id']
    a2 = c.post(f'/v1/projects/{pid}/analyses',
                json={'request': {'sequence': SEQ}}).json()['analysis_id']

    job = c.post(f'/v1/projects/{pid}/jobs',
                 json={'mode': 'peptides', 'peptides': [{'input_id': 'pep-a', 'sequence': SEQ}]}).json()['job_id']

    files = {'file': ('obs.csv', '\n'.join(CSV).encode(), 'text/csv')}
    meta = {'name': 'Follow-up GPS', 'assay': 'GPS', 'units': 'PSI', 'endpoint': 'delta_psi',
            'source': 'Lab book 12', 'reference_description': 'P12345 tile 1',
            'compatibility': 'zhang_gps_dpsi'}
    r = c.post(f'/v1/projects/{pid}/datasets', files=files, data={'metadata': json.dumps(meta)})
    assert r.status_code == 201, r.text
    did = r.json()['dataset_id']
    assert c.post(f'/v1/datasets/{did}', json={'action': 'commit', 'acknowledge_warnings': True}) \
        .status_code == 200

    rc = c.post(f'/v1/analyses/{a1}/comparisons', json={'dataset_id': did, 'aggregation': 'mean'})
    assert rc.status_code == 201, rc.text
    cmp_id = rc.json()['comparison_id']
    mc = c.post('/v1/analyses/compare', json={'analysis_a': a1, 'analysis_b': a2, 'save': True})
    model_cmp = mc.json().get('comparison_id') if mc.status_code in (200, 201) else None
    return {'project_id': pid, 'analyses': [a1, a2], 'job_id': job, 'dataset_id': did,
            'comparison_id': cmp_id, 'model_comparison_id': model_cmp}


def cells_of(c, analysis_id: str) -> list[tuple]:
    data = c.get(f'/v1/analyses/{analysis_id}').json()['result']['cells']
    return sorted((x['position'], x['mut_aa'], round(x['score_dpsi_raw'], 12),
                   round(x['p_dpsi_ge_1_calibrated'], 12), x['rank_in_tile'], x['top10pct_in_tile'])
                  for x in data)


def import_into(mini, tmp_path, blob: bytes, name: str, mini_db):
    """A second instance on a clean copy of the loaded reference database and an empty workspace."""
    target = tmp_path / name
    target.mkdir(parents=True, exist_ok=True)
    url = copy_db(mini_db, target)
    c, _ = mk_client(mini, url, workspace_dir=tmp_path / f'ws-{name}')
    return c, url


# --- DATA-06 ------------------------------------------------------------------------------------------------------

def test_data06_export_then_import_on_a_clean_instance_gives_the_same_numbers(source, mini_db):
    c, mini, tmp_path = source
    made = fill(c)
    before = {a: cells_of(c, a) for a in made['analyses']}
    provenance_before = {a: c.get(f'/v1/analyses/{a}').json()['result']['provenance'] for a in made['analyses']}

    blob = c.get(f"/v1/projects/{made['project_id']}/package").content
    assert blob[:2] == b'PK'

    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        manifest = json.loads(z.read('manifest.json'))
        names = set(z.namelist())
    assert manifest['format_version'] == package.FORMAT_VERSION
    assert manifest['counts']['analyses'] == 2 and manifest['counts']['datasets'] == 1
    assert manifest['counts']['observations'] == 4 and manifest['counts']['files'] == 1
    assert set(manifest['entries']) <= names
    # no weights travel, and the models are named so the receiving instance can check them
    assert not any(n.endswith(('.npz', '.pt', '.safetensors')) for n in names), names
    assert manifest['models'] and all(len(m) == 2 for m in manifest['models'])

    c2, _ = import_into(mini, tmp_path, blob, 'b', mini_db)
    with c2:
        r = c2.post('/v1/projects/package', files={'file': ('p.zip', blob, 'application/zip')})
        assert r.status_code == 201, r.text
        rep = r.json()
        assert rep['imported']['analyses'] == 2
        assert rep['imported']['datasets'] == 1 and rep['imported']['observations'] == 4
        assert rep['imported']['files'] == 1
        assert rep['imported']['comparisons'] == 1
        assert rep['skipped'] == [], rep['skipped']
        assert rep['package']['source_project_name'] == 'Package source'

        new_pid = rep['project']['project_id']
        assert new_pid != made['project_id'], 'the import must create a new project, never reuse the id'
        listed = c2.get(f'/v1/projects/{new_pid}/analyses').json()['items']
        assert len(listed) == 2

        # the numbers, matched by tile identity rather than by id
        def key(meta):
            t = meta['tile']
            return (t.get('uniprot_id'), t.get('tile_index'), t['sequence'])
        by_key = {}
        for item in listed:
            full = c2.get(f"/v1/analyses/{item['analysis_id']}").json()
            by_key[key(full['result'])] = (cells_of(c2, item['analysis_id']), full['result']['provenance'])
        for a in made['analyses']:
            original = c.get(f'/v1/analyses/{a}').json()['result']
            cells, prov = by_key[key(original)]
            assert cells == before[a], 'a cell of the imported analysis differs from the exported one'
            for f in ('model_id', 'weights_sha256', 'event_definition', 'evidence_label', 'code_version'):
                assert prov[f] == provenance_before[a][f], f'provenance field {f} changed on import'

        # the dataset file came across byte for byte, so a comparison can be recomputed
        ds = c2.get(f'/v1/projects/{new_pid}/datasets').json()['items']
        assert len(ds) == 1 and ds[0]['state'] == 'committed'
        assert ds[0]['sha256'] == c.get(f"/v1/datasets/{made['dataset_id']}").json()['sha256']


def test_data06b_a_staged_dataset_does_not_travel(source, mini_db):
    c, mini, tmp_path = source
    pid = c.post('/v1/projects', json={'name': 'Staged only'}).json()['project_id']
    meta = {'name': 'Not committed', 'assay': 'GPS', 'units': 'PSI', 'endpoint': 'delta_psi',
            'source': 'Lab', 'reference_description': 'P12345 tile 1', 'compatibility': 'zhang_gps_dpsi'}
    r = c.post(f'/v1/projects/{pid}/datasets', files={'file': ('o.csv', '\n'.join(CSV).encode(), 'text/csv')},
               data={'metadata': json.dumps(meta)})
    assert r.status_code == 201
    blob = c.get(f'/v1/projects/{pid}/package').content
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        assert json.loads(z.read('manifest.json'))['counts']['datasets'] == 0
        assert json.loads(z.read('datasets.json')) == []


def test_data06c_an_imported_project_keeps_the_order_of_its_datasets_and_comparisons(source, mini_db):
    """Migration 0013. `restore` stamps every dataset and comparison with the one import time, so `created_at` cannot
    order them in the new project; `seq` follows the package order, which is the save order of the source. Four
    datasets and comparisons: a random order would pass by chance once in 24 for each listing."""
    from tests.test_agreement import _dataset
    c, mini, tmp_path = source
    pid = c.post('/v1/projects', json={'name': 'Ordered'}).json()['project_id']
    a = c.post(f'/v1/projects/{pid}/analyses', json={'request': {'sequence': SEQ}}).json()
    cells = sorted(a['result']['cells'], key=lambda x: x['rank_in_tile'])[:10]
    names = [f'run {i}' for i in range(1, 5)]
    for i, name in enumerate(names):
        did = _dataset(c, pid, cells, 0.01 * i, name)
        r = c.post(f"/v1/analyses/{a['analysis_id']}/comparisons", json={'dataset_id': did, 'aggregation': 'mean'})
        assert r.status_code == 201, r.text
    assert [p['dataset_name'] for p in c.get(f'/v1/projects/{pid}/agreement').json()['points']] == names
    blob = c.get(f'/v1/projects/{pid}/package').content

    c2, _ = import_into(mini, tmp_path, blob, 'ordered', mini_db)
    with c2:
        r = c2.post('/v1/projects/package', files={'file': ('p.zip', blob, 'application/zip')})
        assert r.status_code == 201, r.text
        new_pid = r.json()['project']['project_id']
        points = c2.get(f'/v1/projects/{new_pid}/agreement').json()['points']
        assert len({p['created_at'] for p in points}) == 1, 'restore no longer stamps one time; revisit this test'
        assert [p['dataset_name'] for p in points] == names
        listed = c2.get(f'/v1/projects/{new_pid}/datasets').json()['items']
        assert [x['metadata']['name'] for x in listed] == names[::-1]


# --- DATA-07 ------------------------------------------------------------------------------------------------------

def _rebuild(blob: bytes, *, drop: str | None = None, rename: tuple[str, str] | None = None,
             flip: str | None = None, manifest_patch: dict | None = None) -> bytes:
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        items = {n: z.read(n) for n in z.namelist()}
    if drop:
        items.pop(drop, None)
    if rename:
        items[rename[1]] = items.pop(rename[0])
    if flip:
        items[flip] = items[flip] + b' '
    if manifest_patch:
        m = json.loads(items['manifest.json'])
        m.update(manifest_patch)
        items['manifest.json'] = json.dumps(m).encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in items.items():
            z.writestr(n, b)
    return out.getvalue()


@pytest.fixture()
def good_package(source):
    c, mini, tmp_path = source
    made = fill(c)
    return c.get(f"/v1/projects/{made['project_id']}/package").content, c, mini, tmp_path


@pytest.mark.parametrize('name,mutate,expect', [
    ('not a zip', lambda b: b'this is not a zip at all', 'not a readable package'),
    ('no manifest', lambda b: _rebuild(b, drop='manifest.json'), 'no manifest.json'),
    ('changed entry', lambda b: _rebuild(b, flip='analyses.json'), 'does not match the SHA-256'),
    ('missing entry', lambda b: _rebuild(b, drop='project.json'), 'does not contain it'),
    ('renamed entry', lambda b: _rebuild(b, rename=('analyses.json', 'elsewhere.json')), 'does not contain it'),
    ('unknown entry listed', lambda b: _rebuild(b, manifest_patch={
        'entries': {'evil.sh': {'sha256': '0' * 64, 'bytes': 1}}}), 'does not read'),
    ('escaping entry', lambda b: _rebuild(b, manifest_patch={
        'entries': {'../outside.json': {'sha256': '0' * 64, 'bytes': 1}}}), 'does not read'),
    ('empty manifest', lambda b: _rebuild(b, manifest_patch={'entries': {}}), 'lists no entries'),
    ('other format version', lambda b: _rebuild(b, manifest_patch={'format_version': 99}), 'format version'),
])
def test_data07_a_damaged_package_is_refused_and_creates_nothing(good_package, mini_db, name, mutate, expect):
    blob, _c, mini, tmp_path = good_package
    c2, url = import_into(mini, tmp_path, blob, f'd-{abs(hash(name)) % 10000}', mini_db)
    with c2:
        before = c2.get('/v1/projects').json()['total']
        r = c2.post('/v1/projects/package', files={'file': ('p.zip', mutate(blob), 'application/zip')})
        assert r.status_code == 422, (name, r.status_code, r.text[:200])
        body = r.json()
        assert body['code'] == 'INVALID_PACKAGE', (name, body)
        assert expect in body['message'], (name, body['message'])
        assert c2.get('/v1/projects').json()['total'] == before, f'{name}: a refused package created a project'


# --- DATA-08 ------------------------------------------------------------------------------------------------------

def test_data08_another_schema_revision_is_refused_with_both_revisions_named(good_package, mini_db):
    blob, _c, mini, tmp_path = good_package
    old = _rebuild(blob, manifest_patch={'schema_revision': '0001_initial_schema'})
    c2, _ = import_into(mini, tmp_path, blob, 'schema', mini_db)
    with c2:
        r = c2.post('/v1/projects/package', files={'file': ('p.zip', old, 'application/zip')})
        assert r.status_code == 422, r.text
        msg = r.json()['message']
        assert '0001_initial_schema' in msg, 'the message must name the revision the package was written on'
        assert 'this instance runs' in msg, 'the message must also name the revision this instance runs'
        assert c2.get('/v1/projects').json()['total'] == 0, 'a refused package must create nothing'


def test_data08b_the_manifest_records_the_schema_and_the_code_version(good_package):
    blob, c, _mini, _tmp = good_package
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        m = json.loads(z.read('manifest.json'))
    assert m['schema_revision'], 'the package must say which schema it was written on'
    assert m['code_version'], 'the package must say which code wrote it'
    assert 'No model weights' in m['note']
