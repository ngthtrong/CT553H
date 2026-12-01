"""The model card under the four DOME headings (plan-system H-4, 29 Nov 2026).

DOME — Data, Optimization, Model, Evaluation — is the ELIXIR recommendation for reporting supervised machine learning
in biology (Walsh et al., Nature Methods 18, 2021, 1122-1127). This module regroups what the registry already holds
about a model under those headings. It reads the `model_version` row, its `metrics` and `calibration` objects and its
sources; it computes nothing, re-runs nothing and infers nothing. A field the record does not hold is the string
`not recorded`, so a reader can tell "absent from the record" from "zero" or "none".

The registry rows come from two generations of ETL (the ridge/npz card of 22 Oct and the LoRA-D card of 17 Nov), and
their `metrics` use different keys. Each item below therefore lists the keys it may be read from, in order.
"""
from __future__ import annotations

from typing import Any

NOT_RECORDED = 'not recorded'


def _fmt(v: Any) -> str:
    if v is None or v == '' or v == [] or v == {}:
        return NOT_RECORDED
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, float):
        return f'{v:.4g}'
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            return '[' + ', '.join(_fmt(x) for x in v) + ']'
        parts = [_fmt(x) for x in v]
        # sentences already end with a full stop; anything else is a list of phrases
        return ' '.join(parts) if all(x.rstrip().endswith(('.', '!', '?')) for x in parts) else '; '.join(parts)
    if isinstance(v, dict):
        return '; '.join(f'{k} {_fmt(x)}' for k, x in v.items())
    return str(v)


def _first(d: dict, *keys: str) -> Any:
    for k in keys:
        if k in d and d[k] not in (None, '', [], {}):
            return d[k]
    return None


def _item(label: str, value: Any) -> dict:
    return {'label': label, 'value': _fmt(value)}


def _size(metrics: dict) -> Any:
    den = metrics.get('denominators')
    if isinstance(den, dict) and den:
        return den
    parts = {k.removeprefix('n_test_'): metrics[k] for k in ('n_test_cells', 'n_test_peptides', 'n_test_clusters') if k in metrics}
    return parts or None


def build_dome(m: Any, trained_on: list[dict]) -> dict:
    """`m` is a `model_version` row; `trained_on` the source references the card already lists."""
    metrics: dict = dict(m.metrics or {})
    calibration: dict = dict(m.calibration or {})
    sources = [f"{x.get('name', '')} ({x.get('version', '')}; {x.get('license_name', '')})" for x in trained_on]
    return {
        'data': [
            _item('Sources', sources),
            _item('Domain of the training data', m.domain_description),
            _item('Evaluation population', _first(metrics, 'evaluation', 'evidence')),
            _item('Evaluation size', _size(metrics)),
        ],
        'optimization': [
            _item('Model kind', m.kind),
            _item('Input features', m.feature_spec),
            _item('Training seeds', _first(metrics, 'seeds')),
            _item('Calibration method', _first(calibration, 'method')),
            _item('Calibration fitted on', _first(calibration, 'fit')),
        ],
        'model': [
            _item('Output', m.event_definition),
            _item('Role', m.role),
            _item('Status', m.status),
            _item('Weights SHA-256', m.weights_sha256),
            _item('Frozen at', m.frozen_at.isoformat() if getattr(m, 'frozen_at', None) else None),
        ],
        'evaluation': [
            _item('Evidence', m.evidence_label),
            _item('Primary endpoint', _first(metrics, 'primary_endpoint')),
            # Only a statement that compares the model with a trivial predictor. `p0_verdict_ridge` of the ridge card is a
            # learning-curve verdict (does more data help), not a baseline comparison, so it is deliberately not read.
            _item('Comparison with a simple baseline', _first(metrics, 'zero_baseline_note')),
            _item('Recorded limitations', _first(metrics, 'limitations')),
        ],
    }
