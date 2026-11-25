"""GOLD: scientific golden samples — tiles whose answer is fixed by the rules, not by the numbers (plan-system H-6).

These invariants are asserted elsewhere as part of larger functional tests. They are gathered here, small and
readable, because they are the claims a reader of the thesis has to be able to check: a tile the model trained on is
said so, a tile outside the domain is refused, a wild-type cell has no score, and the labels precede the numbers.
A refactor that quietly weakened one of them would still pass the functional tests around it.

The fixtures are the synthetic `minidata` tree (see its docstring), where P12345 tile 1 is an in-domain training
peptide, tile 2 is measured out of domain, tile 3 and 4 are unreliable, and tile 5 is unknown.
"""
from __future__ import annotations

import pytest

from degron_footprint.constants import N_SUBSTITUTIONS

PROTEIN = 'P12345'


def predict(client, **body):
    return client.post('/v1/predict', json=body)


# --- GOLD-01: a tile the answering model trained on says so -----------------------------------------------------

def test_gold01_training_peptide_is_named_as_such(client):
    r = predict(client, uniprot_id=PROTEIN, tile_index=1)
    assert r.status_code == 200
    codes = [w['code'] for w in r.json()['warnings']]
    assert 'TRAINING_PEPTIDE' in codes, 'a tile from the training set must not look like an out-of-sample estimate'
    text = next(w['message'] for w in r.json()['warnings'] if w['code'] == 'TRAINING_PEPTIDE')
    assert 'out-of-sample' in text


def test_gold01b_a_tile_outside_the_training_set_is_not_warned(client):
    r = predict(client, uniprot_id=PROTEIN, tile_index=3)      # unreliable, but not a training peptide
    assert r.status_code == 200
    assert 'TRAINING_PEPTIDE' not in [w['code'] for w in r.json()['warnings']]


# --- GOLD-02: a tile the gate places outside the domain is refused ----------------------------------------------

def test_gold02_out_of_domain_is_refused_by_default(client):
    r = predict(client, uniprot_id=PROTEIN, tile_index=2)
    assert r.status_code == 422
    body = r.json()
    assert body['code'] == 'OUT_OF_DOMAIN'
    assert 'cells' not in body, 'a refused tile must carry no scores at all'
    assert 'Score anyway' in body['message'], 'the refusal names the action, not an API field'


def test_gold02b_an_override_is_scored_but_marked_unsupported(client):
    r = predict(client, uniprot_id=PROTEIN, tile_index=2, override_domain=True)
    assert r.status_code == 200
    data = r.json()
    codes = [w['code'] for w in data['warnings']]
    assert 'OUT_OF_DOMAIN_OVERRIDDEN' in codes
    assert len(data['cells']) == N_SUBSTITUTIONS
    text = next(w['message'] for w in data['warnings'] if w['code'] == 'OUT_OF_DOMAIN_OVERRIDDEN')
    assert 'unsupported' in text


@pytest.mark.parametrize('tile,status', [(3, 'measured_unreliable'), (4, 'measured_unreliable')])
def test_gold02c_an_unreliable_measurement_is_scored_with_a_warning_never_silently(client, tile, status):
    r = predict(client, uniprot_id=PROTEIN, tile_index=tile)
    assert r.status_code == 200
    data = r.json()
    assert data['domain']['status'] == status
    assert 'DOMAIN_UNRELIABLE' in [w['code'] for w in data['warnings']], \
        f'tile {tile} ({status}) must say that its measurement cannot be relied on'


def test_gold02d_a_predicted_domain_is_never_presented_as_a_measured_one(client):
    """Tile 5 of P12345 is not in the GPS screen. Since the R3 gate was integrated it gets a *predicted* status —
    the minidata docstring still calls it "unknown", which was true before the gate. Either way the invariant is
    the same: a status the gate inferred must say so, and must carry no measured PSI."""
    data = predict(client, uniprot_id=PROTEIN, tile_index=5).json()
    status = data['domain']['status']
    assert status.startswith('predicted_') or status == 'unknown', status
    if status.startswith('predicted_'):
        assert 'PREDICTED_DOMAIN' in [w['code'] for w in data['warnings']]
        assert data['domain']['psi_wt_measured'] is None, 'a predicted domain must not report a measured PSI'
        assert data['domain']['gate_model_id'], 'a predicted domain names the gate that decided it'
    else:
        assert 'DOMAIN_UNKNOWN' in [w['code'] for w in data['warnings']]


# --- GOLD-03: a wild-type cell has no score ---------------------------------------------------------------------

def test_gold03_the_matrix_holds_only_non_wild_type_substitutions(client):
    data = predict(client, uniprot_id=PROTEIN, tile_index=1).json()
    seq = data['tile']['sequence']
    assert len(data['cells']) == N_SUBSTITUTIONS == 532
    for c in data['cells']:
        assert c['mut_aa'] != c['wt_aa'], f'position {c["position"]} has a wild-type cell with a score'
        assert c['wt_aa'] == seq[c['position'] - 1], 'the cell disagrees with the tile sequence'
    # 28 positions × 19 substitutions, each position complete and each pair unique
    assert len({(c['position'], c['mut_aa']) for c in data['cells']}) == N_SUBSTITUTIONS
    per_position = {}
    for c in data['cells']:
        per_position[c['position']] = per_position.get(c['position'], 0) + 1
    assert set(per_position) == set(range(1, 29))
    assert set(per_position.values()) == {19}


# --- GOLD-04: the labels of a result are never absent -----------------------------------------------------------

def test_gold04_every_scored_result_carries_its_domain_event_and_evidence(client):
    for tile in (1, 3, 5):
        data = predict(client, uniprot_id=PROTEIN, tile_index=tile).json()
        prov = data['provenance']
        assert data['domain']['status'] and data['domain']['message']
        assert prov['event_definition'], 'a probability without its event is not interpretable'
        assert prov['evidence_label'] and 'not external validation' in prov['evidence_label']
        assert prov['weights_sha256'] and prov['model_id'] and prov['code_version']
        assert any('not' in d.lower() for d in prov['disclaimers']), 'the scope disclaimer is missing'


def test_gold04b_the_raw_score_and_the_probability_stay_separate(client):
    data = predict(client, uniprot_id=PROTEIN, tile_index=1).json()
    for c in data['cells'][:50]:
        assert 0.0 <= c['p_dpsi_ge_1_calibrated'] <= 1.0, 'a calibrated probability outside [0, 1]'
        assert c['score_dpsi_raw'] != c['p_dpsi_ge_1_calibrated'] or c['score_dpsi_raw'] in (0.0, 1.0)
    assert 'P(DeltaPSI >= 1' in data['provenance']['event_definition'], \
        'the stored event definition must keep its own spelling (UX-13); only the interface rewrites it'
