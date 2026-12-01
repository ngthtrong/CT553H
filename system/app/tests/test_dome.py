"""DOME-01…03: the model card regrouped under Data, Optimization, Model, Evaluation (plan-system H-4, 29 Nov 2026).

The summary is built from what the registry already records and must never invent a value: a field the record does
not hold reads `not recorded`. The two generations of model card in this deployment (the ridge/npz card and the LoRA-D
card) use different metric keys, so both shapes are exercised.
"""
from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace

from api.dome import NOT_RECORDED, build_dome

from .contract import check

GROUPS = ('data', 'optimization', 'model', 'evaluation')


def _row(**kw):
    base = dict(
        model_id='x-1', role='effect', kind='ridge_platt', status='frozen', feature_spec='spec',
        weights_sha256='a' * 64, event_definition='P(DeltaPSI >= 1.0)', domain_description='28-mer tiles',
        evidence_label='development OOF benchmark, not external validation', metrics={}, calibration=None,
        frozen_at=datetime(2026, 10, 22, tzinfo=UTC),
    )
    base.update(kw)
    return SimpleNamespace(**base)


def _values(dome: dict) -> dict[str, str]:
    return {i['label']: i['value'] for g in GROUPS for i in dome[g]}


def test_dome01_served_on_the_card_in_four_groups(client):
    card = client.get('/v1/models/test-model-v1').json()
    check('ModelCard', card)
    dome = card['dome']
    check('DomeSummary', dome)
    assert set(dome) == set(GROUPS)
    for g in GROUPS:
        assert dome[g], g
        for item in dome[g]:
            check('DomeItem', item)
            assert item['label'].strip() and item['value'].strip()
    v = _values(dome)
    # copied from the record, not recomputed
    assert v['Weights SHA-256'] == card['weights_sha256']
    assert v['Output'] == card['event_definition']
    assert v['Evidence'] == card['evidence_label']
    assert v['Domain of the training data'] == card['domain_description']


def test_dome02_reads_both_generations_of_metric_keys():
    ridge = build_dome(_row(metrics={
        'evidence': 'OOF on W', 'n_test_cells': 100, 'n_test_peptides': 10, 'n_test_clusters': 5, 'seeds': [17, 29, 43],
        'p0_verdict_ridge': 'ridge beats p0',
    }, calibration={'method': 'platt'}), [{'name': 'Zhang 2023', 'version': 'v2', 'license_name': 'CC BY 4.0'}])
    v = _values(ridge)
    assert v['Evaluation population'] == 'OOF on W'
    assert v['Evaluation size'] == 'cells 100; peptides 10; clusters 5'
    assert v['Training seeds'] == '[17, 29, 43]'
    # p0_verdict_ridge is a learning-curve verdict, not a baseline comparison: it must not be relabelled as one
    assert v['Comparison with a simple baseline'] == NOT_RECORDED
    assert v['Calibration method'] == 'platt'
    assert v['Sources'] == 'Zhang 2023 (v2; CC BY 4.0)'

    lora = build_dome(_row(kind='torch_lora', metrics={
        'evaluation': 'posthoc transfer', 'denominators': {'cells': 39234, 'groups': 730}, 'primary_endpoint': 'MAE',
        'zero_baseline_note': 'zero is better at gt5', 'limitations': ['T was examined', 'no global correction'],
    }, calibration={'method': 'multinomial', 'fit': 'OOF W only'}), [])
    v = _values(lora)
    assert v['Evaluation population'] == 'posthoc transfer'
    assert v['Evaluation size'] == 'cells 39234; groups 730'
    assert v['Primary endpoint'] == 'MAE'
    assert v['Comparison with a simple baseline'] == 'zero is better at gt5'       # a negative result stays in
    assert v['Recorded limitations'] == 'T was examined; no global correction'
    sentences = _values(build_dome(_row(metrics={'limitations': ['T was examined.', 'No correction.']}), []))
    assert sentences['Recorded limitations'] == 'T was examined. No correction.'
    assert v['Calibration fitted on'] == 'OOF W only'


def test_dome03_a_missing_field_is_not_recorded_never_guessed():
    v = _values(build_dome(_row(metrics={}, calibration=None, frozen_at=None, feature_spec=''), []))
    for label in ('Sources', 'Evaluation population', 'Evaluation size', 'Training seeds', 'Calibration method',
                  'Calibration fitted on', 'Frozen at', 'Primary endpoint', 'Comparison with a simple baseline',
                  'Recorded limitations', 'Input features'):
        assert v[label] == NOT_RECORDED, label
    # what the row does hold is still reported
    assert v['Weights SHA-256'] == 'a' * 64
    # a zero is a value, not an absence
    assert _values(build_dome(_row(metrics={'seeds': 0}), []))['Training seeds'] == '0'
