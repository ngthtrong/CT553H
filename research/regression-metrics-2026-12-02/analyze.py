"""Post-hoc regression diagnostics on the saved full-PSI OOF predictions.

Run: .venv/bin/python -I research/regression-metrics-2026-12-02/analyze.py

Descriptive only. Nothing here is a new test, a gate or an acceptance criterion:
it re-reads predictions that were produced earlier and reports regression
behaviour that the existing tables leave out (shrinkage of the predicted scale,
and how far the error is from the measurement noise of the labels themselves).
No model is deserialized and no file outside this directory is written.

Three quantities are new to the record:

  1. Calibration of the regression output: the ordinary least squares fit of the
     measured effect on the predicted effect, over cells. A slope below one means
     the predictions are compressed towards zero.
  2. The measurement floor of the endpoint, from the two experimental halves of
     each cell that the label averages. The halves are an upper bound on what any
     predictor of the mean label can achieve, under the stated assumptions.
  3. Binned predicted-versus-measured summaries for the thesis figure, so the
     figure is reproducible from this JSON without reading campaign artefacts.

Point estimates of MAE, RMSE and Spearman are recomputed here and asserted
against the recorded campaign results, so the new numbers sit on verified inputs.
"""
from pathlib import Path, PureWindowsPath
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
REPO = next(p for p in HERE.parents if (p / 'CLAUDE.md').exists())
ROAD = TOPIC / 'research/kaggle-roadmap-2026-10-31'
CAMPAIGN = ROAD / 'output/local/ef138c84579c842e'
DATA = TOPIC / 'data/processed/v3-fullpsi'
REVIEW = TOPIC / 'research/output-review-2026-11-06/results.json'

RECIPES = ['esm2_35m-frozen-B', 'esm2_35m-frozen-D', 'esm2_35m-lora-B', 'esm2_35m-lora-D']
BOOTSTRAP = 5000
BOOTSTRAP_SEED = 17
SOURCES = {}


def source(path):
    """Register a read-only input and return it, so results.json carries its hash."""
    path = Path(path)
    key = path.relative_to(REPO).as_posix()
    if key not in SOURCES:
        with path.open('rb') as stream:
            SOURCES[key] = {'bytes': path.stat().st_size,
                            'sha256': hashlib.file_digest(stream, 'sha256').hexdigest()}
    return path


def macro(values, peptide_codes, n_peptides):
    """Mean over peptides of the within-peptide mean."""
    total = np.bincount(peptide_codes, weights=values, minlength=n_peptides)
    count = np.bincount(peptide_codes, minlength=n_peptides)
    return total / count


def group_bootstrap(rng, group_of_peptide, n_groups):
    """Indices of the peptides of a resampled set of protein groups."""
    order = np.argsort(group_of_peptide, kind='stable')
    sorted_groups = group_of_peptide[order]
    starts = np.searchsorted(sorted_groups, np.arange(n_groups), side='left')
    ends = np.searchsorted(sorted_groups, np.arange(n_groups), side='right')
    draw = rng.integers(0, n_groups, size=n_groups)
    return np.concatenate([order[starts[g]:ends[g]] for g in draw])


def interval(samples):
    lo, hi = np.percentile(samples, [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    review = json.loads(source(REVIEW).read_text(encoding='utf-8'))
    recorded = {(r['origin'], r['recipe']): r for r in review['recipes']}

    sat = pd.read_parquet(source(DATA / 'tables/saturation-cells.parquet'))
    sat = sat.set_index('cell_id').sort_index()
    assert len(sat) == 122412
    # The published label is the mean of the two experimental halves.
    assert np.allclose(sat.dpsi_mean, (sat.dpsi_a + sat.dpsi_b) / 2, atol=1e-12)

    peptide_codes, peptides = pd.factorize(sat.peptide_id, sort=True)
    n_peptides = len(peptides)
    assert n_peptides == 235
    peptide_group = sat.groupby('peptide_id', observed=True).group_id.first().reindex(peptides)
    group_of_peptide, groups = pd.factorize(peptide_group, sort=True)
    n_groups = len(groups)
    assert n_groups == 221
    stratum_of_peptide = sat.groupby('peptide_id', observed=True).psi_stratum.first().reindex(peptides).to_numpy()

    y = sat.dpsi_mean.to_numpy(dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = [group_bootstrap(rng, group_of_peptide, n_groups) for _ in range(BOOTSTRAP)]

    zero_peptide = macro(np.abs(y), peptide_codes, n_peptides)
    zero_mae = float(zero_peptide.mean())

    out = {
        'generated_for': 'thesis chapter 4 regression diagnostics',
        'analysis_kind': 'post_hoc_descriptive_reanalysis_of_saved_predictions',
        'scientific_status': 'development_not_gate_closure',
        'not_a_new_test': ('These are descriptive diagnostics on predictions that were already '
                           'scored. They introduce no new model, no new label source and no gate.'),
        'population': {'peptides': n_peptides, 'groups': n_groups, 'cells': int(len(sat))},
        'bootstrap': {'resamples': BOOTSTRAP, 'unit': 'protein group', 'seed': BOOTSTRAP_SEED},
        'zero_predictor': {'peptide_macro_mae': zero_mae},
        'recipes': {},
    }

    # ---------------------------------------------------------------- recipes
    for recipe in RECIPES:
        frame = pd.read_parquet(source(CAMPAIGN / 'jobs/collect-core' / (recipe + '-oof.parquet')))
        assert sorted(frame.seed.unique()) == [17, 29, 43]
        assert not frame.duplicated(['seed', 'cell_id']).any()
        ensemble = frame.groupby('cell_id').prediction.mean().reindex(sat.index)
        assert ensemble.notna().all()
        p = ensemble.to_numpy(dtype=float)

        mae_peptide = macro(np.abs(p - y), peptide_codes, n_peptides)
        rmse_peptide = np.sqrt(macro((p - y) ** 2, peptide_codes, n_peptides))
        rho_peptide = np.array([spearmanr(p[peptide_codes == i], y[peptide_codes == i]).statistic
                                for i in range(n_peptides)])

        # Recorded values must agree, otherwise the diagnostics below are not about
        # the model the thesis reports.
        ref = recorded['Local', recipe]['ensemble']['all']
        assert abs(mae_peptide.mean() - ref['mae']) < 1e-10, recipe
        assert abs(rmse_peptide.mean() - ref['rmse']) < 1e-10, recipe
        assert abs(rho_peptide.mean() - ref['spearman']) < 1e-9, recipe

        # Regression calibration: measured = intercept + slope * predicted, over cells.
        n, sx, sy = len(p), p.sum(), y.sum()
        sxx, sxy = (p * p).sum(), (p * y).sum()
        slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        intercept = (sy - slope * sx) / n

        # Sufficient statistics per peptide let the group bootstrap re-fit cheaply.
        stat = np.column_stack([
            np.bincount(peptide_codes, minlength=n_peptides),
            np.bincount(peptide_codes, weights=p, minlength=n_peptides),
            np.bincount(peptide_codes, weights=y, minlength=n_peptides),
            np.bincount(peptide_codes, weights=p * p, minlength=n_peptides),
            np.bincount(peptide_codes, weights=p * y, minlength=n_peptides)])

        slopes, maes, skills = [], [], []
        for idx in draws:
            bn, bx, by, bxx, bxy = stat[idx].sum(axis=0)
            slopes.append((bn * bxy - bx * by) / (bn * bxx - bx * bx))
            m = mae_peptide[idx].mean()
            maes.append(m)
            skills.append(1 - m / zero_peptide[idx].mean())

        by_stratum = {}
        for name in ['le3', 'gt3_le4', 'gt4_le5', 'gt5']:
            keep = stratum_of_peptide == name
            cells = np.isin(peptide_codes, np.flatnonzero(keep))
            by_stratum[name] = {
                'peptides': int(keep.sum()),
                'mae': float(mae_peptide[keep].mean()),
                'zero_mae': float(zero_peptide[keep].mean()),
                'bias_cell_micro': float((p[cells] - y[cells]).mean()),
                'predicted_mean': float(p[cells].mean()),
                'measured_mean': float(y[cells].mean())}

        out['recipes'][recipe] = {
            'mae': float(mae_peptide.mean()), 'mae_ci95': interval(maes),
            'rmse': float(rmse_peptide.mean()),
            'spearman': float(rho_peptide.mean()),
            'spearman_median': float(np.median(rho_peptide)),
            'spearman_min': float(rho_peptide.min()),
            'peptides_with_negative_spearman': int((rho_peptide < 0).sum()),
            'skill_vs_zero': float(1 - mae_peptide.mean() / zero_mae),
            'skill_vs_zero_ci95': interval(skills),
            'peptides_beaten_by_zero': int((mae_peptide > zero_peptide).sum()),
            'bias_cell_micro': float((p - y).mean()),
            'calibration_slope': float(slope), 'calibration_slope_ci95': interval(slopes),
            'calibration_intercept': float(intercept),
            'predicted_sd': float(p.std(ddof=0)), 'measured_sd': float(y.std(ddof=0)),
            'by_stratum': by_stratum}

        if recipe == 'esm2_35m-lora-D':
            lora_d = p

    # ------------------------------------------------------ measurement floor
    # The label averages two experimental halves. Their disagreement measures the
    # noise of one half; the mean of two halves is the quantity a model predicts.
    a, b = sat.dpsi_a.to_numpy(dtype=float), sat.dpsi_b.to_numpy(dtype=float)
    half_mae = macro(np.abs(a - b), peptide_codes, n_peptides)
    half_rho = np.array([spearmanr(a[peptide_codes == i], b[peptide_codes == i]).statistic
                         for i in range(n_peptides)])
    rho_half = float(half_rho.mean())
    floor_samples = [half_mae[idx].mean() / 2 for idx in draws]

    # The same floor within each measured effect class, so the bars of the thesis
    # figure can be read against the noise of the cells they actually cover. The
    # classes are defined by the noisy label itself, so selecting on it also
    # selects on the error: these per-class floors are upper-biased estimates of
    # the noise of an unselected cell of comparable size.
    by_effect = {}
    for name, keep in [('neutral', np.abs(y) < 1), ('positive_ge1', y >= 1), ('negative_le-1', y <= -1)]:
        codes = peptide_codes[keep]
        present, local = np.unique(codes, return_inverse=True)
        per_peptide = np.bincount(local, weights=np.abs(a - b)[keep]) / np.bincount(local)
        by_effect[name] = {'cells': int(keep.sum()), 'peptides': int(len(present)),
                           'half_vs_half_peptide_macro_mae': float(per_peptide.mean()),
                           'implied_mae_floor': float(per_peptide.mean() / 2)}

    out['measurement_floor'] = {
        'half_vs_half_peptide_macro_mae': float(half_mae.mean()),
        'half_vs_half_peptide_macro_spearman': rho_half,
        'implied_mae_floor_for_the_mean_label': float(half_mae.mean() / 2),
        'implied_mae_floor_ci95': interval(floor_samples),
        'spearman_brown_reliability_of_the_mean': float(2 * rho_half / (1 + rho_half)),
        # Reliability is the squared correlation between the averaged label and the true
        # effect, so the highest correlation any predictor of the true effect can reach
        # with the averaged label is its square root. Applying the correction to a macro
        # mean of rank correlations is an approximation.
        'correlation_ceiling_for_the_mean_label': float(np.sqrt(2 * rho_half / (1 + rho_half))),
        'by_effect_class': by_effect,
        'selection_caveat': ('The per-class floors condition on the measured label, which contains '
                             'the very noise being estimated, so they overstate the noise of an '
                             'unselected cell of the same true effect size.'),
        'assumptions': ('The two halves are treated as exchangeable measurements of the same '
                        'quantity with equal and independent error. Under that assumption the '
                        'error of their mean has half the average absolute size of their '
                        'disagreement, so MAE(a,b)/2 is the expected error of a perfect predictor '
                        'of the true effect. Correlated handling or library artefacts between the '
                        'halves would make this floor optimistic; it is an empirical reference '
                        'under one assumption, not a proven bound.'),
        'interpretation_limit': ('The floor concerns the label, not biology. A model reaching it '
                                 'would only match the reproducibility of this assay.')}

    # ------------------------------------------------------------ figure data
    edges_x = np.linspace(-1.0, 2.0, 61)
    edges_y = np.linspace(-1.5, 3.5, 61)
    counts, _, _ = np.histogram2d(lora_d, y, bins=[edges_x, edges_y])
    bins = np.linspace(-0.75, 1.75, 11)
    conditional = {}
    for recipe in RECIPES:
        p = pd.read_parquet(CAMPAIGN / 'jobs/collect-core' / (recipe + '-oof.parquet')) \
            .groupby('cell_id').prediction.mean().reindex(sat.index).to_numpy(dtype=float)
        which = np.digitize(p, bins) - 1
        rows = []
        for k in range(len(bins) - 1):
            sel = which == k
            if sel.sum() >= 50:
                rows.append({'predicted_mid': float((bins[k] + bins[k + 1]) / 2),
                             'cells': int(sel.sum()),
                             'measured_mean': float(y[sel].mean()),
                             'predicted_mean': float(p[sel].mean())})
        conditional[recipe] = rows
    out['figure_data'] = {
        'hexbin_recipe': 'esm2_35m-lora-D',
        'hexbin_x_edges': edges_x.tolist(), 'hexbin_y_edges': edges_y.tolist(),
        'hexbin_counts': counts.astype(int).tolist(),
        'hexbin_cells_inside': int(counts.sum()), 'hexbin_cells_total': int(len(y)),
        'conditional_bins': conditional}

    out['sources'] = SOURCES
    (HERE / 'results.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
    print('wrote results.json')
    for recipe in RECIPES:
        r = out['recipes'][recipe]
        print(f"  {recipe:20s} MAE {r['mae']:.4f} skill {r['skill_vs_zero']:+.4f} "
              f"slope {r['calibration_slope']:.4f} {r['calibration_slope_ci95']} "
              f"rho {r['spearman']:.4f} zero-beats {r['peptides_beaten_by_zero']}")
    f = out['measurement_floor']
    print(f"  floor: half-half MAE {f['half_vs_half_peptide_macro_mae']:.4f} -> "
          f"{f['implied_mae_floor_for_the_mean_label']:.4f} {f['implied_mae_floor_ci95']}, "
          f"half rho {f['half_vs_half_peptide_macro_spearman']:.4f} -> "
          f"SB {f['spearman_brown_reliability_of_the_mean']:.4f}")


if __name__ == '__main__':
    main()
