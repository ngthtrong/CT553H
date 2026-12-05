"""Position-level footprint agreement on the saved full-PSI OOF predictions.

Run: .venv/bin/python -I research/footprint-position-2026-12-02/analyze.py

The application shows, beside the 28 x 20 effect matrix, a footprint track: the
mean of the nineteen substitutions at each position. Chapter 4 evaluated cells,
never that track. This script scores the track against the same quantity computed
from the measured labels, for the four matched core recipes.

Protocol, written before the numbers were computed. Nothing was tuned afterwards.
  * Unit: one peptide and its 28 positions. Footprint value of a position = mean over
    its observed substitutions. A position needs >= 10 observed cells; a peptide needs
    >= 20 such positions.
  * Primary metric: per-peptide Spearman between the predicted raw-effect footprint
    (mean predicted DeltaPSI) and the measured one, averaged over peptides, with a
    95% interval from 5 000 protein-group resamples.
  * Secondary: the same for the probability footprint the application shows by default
    (mean calibrated P(DeltaPSI >= 1) against the measured fraction of positive cells,
    peptides with a non-constant measured fraction only); and top-3 recovery, the number
    of the three measured most stabilising positions that are among the three predicted
    ones (expected 3 x 3 / 28 = 0.32 by chance).
  * Reference without a model: a positional prior, the mean measured DeltaPSI at each
    position index over the peptides of the other outer folds. It carries the effect of
    position along the window (for example the ends) and nothing about the sequence.
  * Measurement ceiling: the footprints of the two experimental halves of the label
    compared with each other, Spearman-Brown corrected to the averaged label and square
    rooted to a correlation ceiling, as in regression-metrics-2026-12-02.
  * Matrix figure: the three peptides whose LoRA-D peptide-macro MAE is nearest to the
    10th, 50th and 90th percentile, taken over the peptides that the footprint evaluation
    scores. The rule uses MAE, not the footprint, so the examples are not chosen to flatter
    it. (A first run took the percentiles over all 235 peptides; its median example had an
    undefined footprint correlation and cannot illustrate the footprint, so the eligibility
    condition was added before any figure was drawn.)

Descriptive and post hoc with respect to the data, which were examined earlier. No new
model, label source or gate; no file outside this directory is written.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
REPO = next(p for p in HERE.parents if (p / 'CLAUDE.md').exists())
CAMPAIGN = TOPIC / 'research/kaggle-roadmap-2026-10-31/output/local/ef138c84579c842e'
DATA = TOPIC / 'data/processed/v3-fullpsi'
REVIEW = TOPIC / 'research/output-review-2026-11-06/results.json'

RECIPES = ['esm2_35m-frozen-B', 'esm2_35m-frozen-D', 'esm2_35m-lora-B', 'esm2_35m-lora-D']
MIN_CELLS, MIN_POSITIONS, BOOTSTRAP, SEED = 10, 20, 5000, 17
AA = list('ACDEFGHIKLMNPQRSTVWY')
SOURCES = {}


def source(path):
    path = Path(path)
    key = path.relative_to(REPO).as_posix()
    if key not in SOURCES:
        with path.open('rb') as stream:
            SOURCES[key] = {'bytes': path.stat().st_size,
                            'sha256': hashlib.file_digest(stream, 'sha256').hexdigest()}
    return path


def spearman(x, y):
    keep = np.isfinite(x) & np.isfinite(y)
    if keep.sum() < MIN_POSITIONS or np.ptp(x[keep]) == 0 or np.ptp(y[keep]) == 0:
        return np.nan
    return float(spearmanr(x[keep], y[keep]).statistic)


def top3(values):
    """Positions of the three largest values; ties go to the lower position."""
    filled = np.where(np.isfinite(values), values, -np.inf)
    return set(np.lexsort((np.arange(len(filled)), -filled))[:3].tolist())


def footprint(frame, column, peptides):
    """(peptide x 28) mean of `column` per position; NaN where < MIN_CELLS observed."""
    grouped = frame.groupby(['peptide_id', 'position_1based'])[column]
    mean = grouped.mean().unstack().reindex(index=peptides, columns=range(1, 29))
    count = grouped.size().unstack().reindex(index=peptides, columns=range(1, 29))
    return mean.where(count >= MIN_CELLS).to_numpy(dtype=float)


def interval(samples):
    lo, hi = np.nanpercentile(samples, [2.5, 97.5])
    return [float(lo), float(hi)]


def macro_ci(draws, values):
    """Mean over peptides with its protein-group bootstrap interval; NaN peptides are skipped."""
    est = float(np.nanmean(values))
    boot = [np.nanmean(values[idx]) for idx in draws]
    return {'mean': est, 'ci95': interval(boot), 'peptides': int(np.isfinite(values).sum())}


def paired_ci(draws, a, b):
    both = np.isfinite(a) & np.isfinite(b)
    d = np.where(both, a - b, np.nan)
    est = float(np.nanmean(d))
    boot = [np.nanmean(d[idx]) for idx in draws]
    return {'delta': est, 'ci95': interval(boot), 'peptides': int(both.sum())}


def main():
    review = json.loads(source(REVIEW).read_text(encoding='utf-8'))
    recorded = {r['recipe']: r for r in review['recipes'] if r['origin'] == 'Local'}

    sat = pd.read_parquet(source(DATA / 'tables/saturation-cells.parquet')).set_index('cell_id').sort_index()
    assert len(sat) == 122412
    assert np.allclose(sat.dpsi_mean, (sat.dpsi_a + sat.dpsi_b) / 2, atol=1e-12)
    peptides = np.sort(sat.peptide_id.unique())
    n = len(peptides)
    assert n == 235
    group = sat.groupby('peptide_id').group_id.first().reindex(peptides)
    gcodes, groups = pd.factorize(group, sort=True)
    fold = pd.read_parquet(source(CAMPAIGN / 'jobs/calibrate-core/esm2_35m-lora-D/calibrated-oof.parquet'),
                           columns=['peptide_id', 'outer_fold']).drop_duplicates('peptide_id') \
        .set_index('peptide_id').outer_fold.reindex(peptides).to_numpy()
    assert np.isfinite(fold).all()

    # Resampling unit: protein group, all peptides of a sampled group kept.
    rng = np.random.default_rng(SEED)
    order = np.argsort(gcodes, kind='stable')
    starts = np.searchsorted(gcodes[order], np.arange(len(groups)), 'left')
    ends = np.searchsorted(gcodes[order], np.arange(len(groups)), 'right')
    draws = [np.concatenate([order[starts[g]:ends[g]] for g in rng.integers(0, len(groups), len(groups))])
             for _ in range(BOOTSTRAP)]

    measured = footprint(sat, 'dpsi_mean', peptides)
    positive = sat.assign(pos=(sat.dpsi_mean >= 1).astype(float))
    measured_pos = footprint(positive, 'pos', peptides)
    # Peptides with missing cells lose positions that fall below MIN_CELLS; spearman() drops a
    # peptide whose usable positions fall below MIN_POSITIONS, and the count is reported.
    positions_per_peptide = np.isfinite(measured).sum(1)
    peptides_short = int((positions_per_peptide < 28).sum())
    peptides_excluded = int((positions_per_peptide < MIN_POSITIONS).sum())
    scored = positions_per_peptide >= MIN_POSITIONS

    # Reference without a model: position-index mean over peptides of the other outer folds.
    by_pos = sat.assign(fold=sat.peptide_id.map(dict(zip(peptides, fold))))
    prior = np.full((n, 28), np.nan)
    for f in np.unique(fold):
        table = by_pos[by_pos.fold != f].groupby('position_1based').dpsi_mean.mean().reindex(range(1, 29))
        prior[fold == f] = table.to_numpy()

    # Measurement ceiling from the two experimental halves.
    half_a, half_b = footprint(sat, 'dpsi_a', peptides), footprint(sat, 'dpsi_b', peptides)
    half_rho = np.array([spearman(half_a[i], half_b[i]) for i in range(n)])
    rho_h = float(np.nanmean(half_rho))
    reliability = 2 * rho_h / (1 + rho_h)

    out = {
        'analysis_kind': 'post_hoc_descriptive_reanalysis_of_saved_predictions',
        'scientific_status': 'development_not_gate_closure',
        'population': {'peptides': n, 'groups': int(len(groups)), 'cells': int(len(sat)),
                       'peptides_with_fewer_than_28_usable_positions': peptides_short,
                       'peptides_below_the_minimum_and_excluded': peptides_excluded},
        'definitions': {'min_cells_per_position': MIN_CELLS, 'min_positions_per_peptide': MIN_POSITIONS,
                        'bootstrap': {'resamples': BOOTSTRAP, 'unit': 'protein group', 'seed': SEED},
                        'chance_top3_overlap': 9 / 28},
        'recipes': {}}

    pos_rho = np.array([spearman(prior[i], measured[i]) for i in range(n)])
    top = np.array([len(top3(prior[i]) & top3(measured[i])) if scored[i] else np.nan
                    for i in range(n)], dtype=float)
    out['positional_prior'] = {'spearman': macro_ci(draws, pos_rho),
                               'top3_overlap': macro_ci(draws, top),
                               'top3_at_least_one': float((top[scored] >= 1).mean())}
    out['measurement_ceiling'] = {
        'half_vs_half_footprint_spearman': rho_h,
        'spearman_brown_reliability': float(reliability),
        'correlation_ceiling': float(np.sqrt(reliability)),
        'peptides': int(np.isfinite(half_rho).sum()),
        'assumptions': 'Halves exchangeable with equal independent error; the correction applied to a '
                       'macro mean of rank correlations is an approximation.'}

    per_peptide = {}
    for recipe in RECIPES:
        oof = pd.read_parquet(source(CAMPAIGN / 'jobs/collect-core' / (recipe + '-oof.parquet')))
        pred = oof.groupby('cell_id').prediction.mean().reindex(sat.index)
        mae = (pred - sat.dpsi_mean).abs().groupby(sat.peptide_id).mean().reindex(peptides)
        assert abs(mae.mean() - recorded[recipe]['ensemble']['all']['mae']) < 1e-10, recipe

        cal = pd.read_parquet(source(CAMPAIGN / 'jobs/calibrate-core' / recipe / 'calibrated-oof.parquet'),
                              columns=['cell_id', 'p_plus'])
        pplus = cal.groupby('cell_id').p_plus.mean().reindex(sat.index)
        assert pplus.notna().all()

        frame = sat[['peptide_id', 'position_1based']].assign(pred=pred, pplus=pplus)
        fp, fpp = footprint(frame, 'pred', peptides), footprint(frame, 'pplus', peptides)

        rho = np.array([spearman(fp[i], measured[i]) for i in range(n)])
        # The probability footprint is only defined against peptides that have positive cells.
        rho_p = np.array([spearman(fpp[i], measured_pos[i]) for i in range(n)])
        overlap = np.array([len(top3(fp[i]) & top3(measured[i])) if scored[i] else np.nan
                            for i in range(n)], dtype=float)
        per_peptide[recipe] = {'rho': rho, 'rho_p': rho_p, 'overlap': overlap, 'mae': mae.to_numpy()}
        out['recipes'][recipe] = {
            'spearman_raw': macro_ci(draws, rho),
            'spearman_probability': macro_ci(draws, rho_p),
            'top3_overlap': macro_ci(draws, overlap),
            'top3_at_least_one': float((overlap[scored] >= 1).mean()),
            'peptides_negative_spearman_raw': int((rho < 0).sum()),
            'vs_positional_prior_raw': paired_ci(draws, rho, pos_rho),
            'predicted_footprint_sd_mean': float(np.nanmean(np.nanstd(fp, axis=1))),
            'measured_footprint_sd_mean': float(np.nanmean(np.nanstd(measured, axis=1)))}
        if recipe == 'esm2_35m-lora-D':
            lora_matrix = pred

    out['contrasts_raw'] = {
        'lora_D_minus_frozen_D': paired_ci(draws, per_peptide['esm2_35m-lora-D']['rho'], per_peptide['esm2_35m-frozen-D']['rho']),
        'lora_B_minus_frozen_B': paired_ci(draws, per_peptide['esm2_35m-lora-B']['rho'], per_peptide['esm2_35m-frozen-B']['rho'])}

    # Examples for the matrix figure: nearest to fixed percentiles of the LoRA-D MAE.
    # Only peptides that the footprint evaluation itself scores are eligible, since a peptide with
    # an undefined footprint correlation cannot illustrate it. The rule still uses MAE only.
    mae_d = per_peptide['esm2_35m-lora-D']['mae']
    eligible = np.isfinite(per_peptide['esm2_35m-lora-D']['rho'])
    examples = []
    for q in (10, 50, 90):
        target = np.percentile(mae_d[eligible], q)
        i = int(np.argmin(np.where(eligible, np.abs(mae_d - target), np.inf)))
        pid = peptides[i]
        cells = sat[sat.peptide_id == pid]
        obs = np.full((20, 28), np.nan)
        prd = np.full((20, 28), np.nan)
        for cid, row in cells.iterrows():
            obs[AA.index(row.mut_aa), int(row.position_1based) - 1] = row.dpsi_mean
            prd[AA.index(row.mut_aa), int(row.position_1based) - 1] = lora_matrix[cid]
        examples.append({
            'percentile': q, 'peptide_id': pid, 'accession': cells.accession.iloc[0],
            'psi_stratum': cells.psi_stratum.iloc[0], 'wt_sequence': cells.wt_sequence.iloc[0],
            'lora_d_mae': float(mae_d[i]), 'lora_d_footprint_spearman': float(per_peptide['esm2_35m-lora-D']['rho'][i]),
            'measured_matrix': [[None if np.isnan(v) else float(v) for v in r] for r in obs],
            'predicted_matrix': [[None if np.isnan(v) else float(v) for v in r] for r in prd],
            'measured_footprint': [None if np.isnan(v) else float(v) for v in measured[i]],
            'predicted_footprint': [None if np.isnan(v) else float(v) for v in
                                    footprint(sat[['peptide_id', 'position_1based']].assign(pred=lora_matrix),
                                              'pred', peptides)[i]]})
    out['matrix_examples'] = {'amino_acid_order': AA, 'eligible_peptides': int(eligible.sum()),
                              'rule': 'nearest LoRA-D peptide MAE to the 10th, 50th, 90th percentile over the '
                                      'peptides with a defined footprint correlation', 'examples': examples}
    out['sources'] = SOURCES
    (HERE / 'results.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')

    print('wrote results.json')
    print(f"  prior   rho {out['positional_prior']['spearman']['mean']:.4f} top3 {out['positional_prior']['top3_overlap']['mean']:.3f}")
    print(f"  ceiling half {rho_h:.4f} -> {out['measurement_ceiling']['correlation_ceiling']:.4f}")
    for r, v in out['recipes'].items():
        print(f"  {r:20s} rho {v['spearman_raw']['mean']:.4f} {v['spearman_raw']['ci95']} "
              f"rho_p {v['spearman_probability']['mean']:.4f} (n={v['spearman_probability']['peptides']}) "
              f"top3 {v['top3_overlap']['mean']:.3f} >=1: {v['top3_at_least_one']:.3f} "
              f"vsPrior {v['vs_positional_prior_raw']['delta']:+.4f} {v['vs_positional_prior_raw']['ci95']}")
    for e in examples:
        print('  example', e['percentile'], e['peptide_id'], 'MAE', round(e['lora_d_mae'], 3), 'rho', round(e['lora_d_footprint_spearman'], 3))


if __name__ == '__main__':
    main()
