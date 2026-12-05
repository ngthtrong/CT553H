"""Where the residual sits, how it spreads over peptides, and what the seed spread says about it.

Run: .venv/bin/python -I research/error-structure-2026-12-02/analyze.py

Post-hoc and descriptive, on the saved full-PSI out-of-fold predictions of the four core recipes.
No model is loaded and nothing outside this directory is written.

Protocol, written before the numbers were computed:
  A. Bias map. Mean signed error (prediction minus measurement, the sign of the existing bias
     columns) in each of the 28 x 20 position x substituted-amino-acid groups, for LoRA-D, with
     marginals by position and by substituted amino acid. 95% intervals are protein-group
     bootstrap intervals; with 560 groups no multiplicity correction is applied, so the count of
     groups whose interval excludes zero is reported next to the number expected by chance (5%)
     and is not read as 560 tests. The share of the residual sum of squares that the 560 group means
     account for is reported with its in-sample expectation under no structure, (G-1)/N.
  B. Distribution of the within-peptide cell-level Spearman, which the thesis reports only as a
     mean, for all four recipes, with quantiles and the number of peptides below 0 and below 0.2,
     and its relation to how much the peptide's measured effects vary.
  C. Seed spread. The application shows the standard deviation of the three seed predictions of a
     cell as an uncertainty cue. Within each peptide, the Spearman between that spread and the
     absolute error of the three-seed mean, averaged over peptides (group bootstrap), plus the mean
     absolute error by quintile of the spread over all cells. The spread also correlates with the
     size of the prediction itself, so the same quantity is computed for |prediction| as the
     reference a cheaper cue would give. All three seeds share one outer partition, so the spread
     measures training randomness only.
MAE, Spearman and the bias of the stored recipes are recomputed and asserted against the record.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
REPO = next(p for p in HERE.parents if (p / 'CLAUDE.md').exists())
CAMPAIGN = TOPIC / 'research/kaggle-roadmap-2026-10-31/output/local/ef138c84579c842e'
DATA = TOPIC / 'data/processed/v3-fullpsi'
REVIEW = TOPIC / 'research/output-review-2026-11-06/results.json'
RECIPES = ['esm2_35m-frozen-B', 'esm2_35m-frozen-D', 'esm2_35m-lora-B', 'esm2_35m-lora-D']
AA = 'ACDEFGHIKLMNPQRSTVWY'
BOOT, SEED = 5000, 17
SOURCES = {}


def source(path):
    path = Path(path)
    key = path.relative_to(REPO).as_posix()
    if key not in SOURCES:
        with path.open('rb') as s:
            SOURCES[key] = {'bytes': path.stat().st_size, 'sha256': hashlib.file_digest(s, 'sha256').hexdigest()}
    return path


def macro(values, codes, n):
    return np.bincount(codes, weights=values, minlength=n) / np.bincount(codes, minlength=n)


def interval(x):
    lo, hi = np.nanpercentile(x, [2.5, 97.5])
    return [float(lo), float(hi)]


def draw_groups(rng, order, starts, ends, n_groups):
    return np.concatenate([order[starts[g]:ends[g]] for g in rng.integers(0, n_groups, size=n_groups)])


def within_peptide_spearman(a, b, codes, n):
    out = np.full(n, np.nan)
    for i in range(n):
        m = codes == i
        if np.ptp(a[m]) > 0 and np.ptp(b[m]) > 0:
            out[i] = spearmanr(a[m], b[m]).statistic
    return out


def within_peptide_partial(a, b, c, codes, n):
    """Spearman partial correlation of a and b given c, inside each peptide, from the three pairwise rhos."""
    out = np.full(n, np.nan)
    for i in range(n):
        m = codes == i
        if min(np.ptp(a[m]), np.ptp(b[m]), np.ptp(c[m])) > 0:
            ab, ac, bc = (spearmanr(a[m], b[m]).statistic, spearmanr(a[m], c[m]).statistic, spearmanr(b[m], c[m]).statistic)
            out[i] = (ab - ac * bc) / np.sqrt((1 - ac ** 2) * (1 - bc ** 2))
    return out


def main():
    review = json.loads(source(REVIEW).read_text(encoding='utf-8'))
    recorded = {(r['origin'], r['recipe']): r for r in review['recipes']}
    sat = pd.read_parquet(source(DATA / 'tables/saturation-cells.parquet')).set_index('cell_id').sort_index()
    assert len(sat) == 122412
    codes, peptides = pd.factorize(sat.peptide_id, sort=True)
    n = len(peptides)
    assert n == 235
    group_of = pd.factorize(sat.groupby('peptide_id', observed=True).group_id.first().reindex(peptides), sort=True)[0]
    n_groups = int(group_of.max()) + 1
    assert n_groups == 221
    order = np.argsort(group_of, kind='stable')
    starts = np.searchsorted(group_of[order], np.arange(n_groups), 'left')
    ends = np.searchsorted(group_of[order], np.arange(n_groups), 'right')
    rng = np.random.default_rng(SEED)
    draws = [draw_groups(rng, order, starts, ends, n_groups) for _ in range(BOOT)]

    y = sat.dpsi_mean.to_numpy(float)
    pos = sat.position_1based.to_numpy(int) - 1
    mut = np.array([AA.index(a) for a in sat.mut_aa])
    assert pos.min() == 0 and pos.max() == 27
    grid = pos * 20 + mut
    peptide_sd = np.array([y[codes == i].std() for i in range(n)])
    stratum = sat.groupby('peptide_id', observed=True).psi_stratum.first().reindex(peptides).to_numpy()

    out = {'analysis_kind': 'post_hoc_descriptive_reanalysis_of_saved_predictions',
           'scientific_status': 'development_not_gate_closure',
           'population': {'peptides': n, 'groups': n_groups, 'cells': int(len(sat))},
           'bootstrap': {'resamples': BOOT, 'unit': 'protein group', 'seed': SEED},
           'amino_acid_order': AA, 'recipes': {}}

    for recipe in RECIPES:
        frame = pd.read_parquet(source(CAMPAIGN / 'jobs/collect-core' / (recipe + '-oof.parquet')))
        assert sorted(frame.seed.unique()) == [17, 29, 43] and not frame.duplicated(['seed', 'cell_id']).any()
        wide = frame.pivot(index='cell_id', columns='seed', values='prediction').reindex(sat.index)
        assert wide.notna().all().all()
        seeds = wide.to_numpy(float)
        # same aggregation as the recorded ensemble, so tied or near-tied ranks resolve identically
        p = frame.groupby('cell_id').prediction.mean().reindex(sat.index).to_numpy(float)
        err = p - y
        ref = recorded['Local', recipe]['ensemble']['all']
        mae_pep = macro(np.abs(err), codes, n)
        rho = within_peptide_spearman(p, y, codes, n)
        assert abs(mae_pep.mean() - ref['mae']) < 1e-10, recipe
        assert abs(np.nanmean(rho) - ref["spearman"]) < 1e-9 and not np.isnan(rho).any(), recipe

        # ---- B: distribution of the within-peptide Spearman
        q = np.percentile(rho, [0, 10, 25, 50, 75, 90, 100])
        p1 = json.loads(source(TOPIC / 'research/regression-metrics-2026-12-02/results.json').read_text(encoding='utf-8'))
        assert abs(err.mean() - p1['recipes'][recipe]['bias_cell_micro']) < 1e-12, recipe
        rec = {'mae': float(mae_pep.mean()), 'spearman_per_peptide': {
            'mean': float(rho.mean()), 'quantiles': dict(zip(['min', 'p10', 'q1', 'median', 'q3', 'p90', 'max'], map(float, q))),
            'below_0': int((rho < 0).sum()), 'below_0_2': int((rho < 0.2).sum()), 'peptides': n,
            'values': [float(v) for v in rho],
            'vs_measured_peptide_sd_spearman': float(spearmanr(rho, peptide_sd).statistic),
            'by_stratum_mean': {s: float(rho[stratum == s].mean()) for s in ['le3', 'gt3_le4', 'gt4_le5', 'gt5']}}}

        # ---- C: seed spread against error
        sd = seeds.std(1)
        ae = np.abs(err)
        rho_sd = within_peptide_spearman(sd, ae, codes, n)
        rho_mag = within_peptide_spearman(np.abs(p), ae, codes, n)
        rho_sd_mag = within_peptide_spearman(sd, np.abs(p), codes, n)
        edges = np.quantile(sd, [0.2, 0.4, 0.6, 0.8])
        quint = np.digitize(sd, edges)
        pep_quint = np.zeros((n, 5, 2))
        for k in range(5):
            sel = quint == k
            pep_quint[:, k, 0] = np.bincount(codes[sel], weights=ae[sel], minlength=n)
            pep_quint[:, k, 1] = np.bincount(codes[sel], minlength=n)
        rho_part = within_peptide_partial(sd, ae, np.abs(p), codes, n)
        boot_sd, boot_mag, boot_part = [], [], []
        boot_q = np.empty((BOOT, 5))
        for b, idx in enumerate(draws):
            boot_sd.append(np.nanmean(rho_sd[idx]))
            boot_mag.append(np.nanmean(rho_mag[idx]))
            boot_part.append(np.nanmean(rho_part[idx]))
            s = pep_quint[idx].sum(0)
            boot_q[b] = s[:, 0] / s[:, 1]
        rec['seed_spread'] = {
            'peptides_defined': int((~np.isnan(rho_sd)).sum()),
            'spearman_spread_vs_abs_error': {'mean': float(np.nanmean(rho_sd)), 'ci95': interval(boot_sd)},
            'spearman_abs_prediction_vs_abs_error': {'mean': float(np.nanmean(rho_mag)), 'ci95': interval(boot_mag)},
            'partial_spearman_spread_vs_abs_error_given_abs_prediction': {'mean': float(np.nanmean(rho_part)), 'ci95': interval(boot_part)},
            'spearman_spread_vs_abs_prediction': float(np.nanmean(rho_sd_mag)),
            'mean_seed_sd': float(sd.mean()), 'median_seed_sd': float(np.median(sd)),
            'quintile_edges': [float(e) for e in edges],
            'mae_by_quintile': [{'quintile': k + 1, 'cells': int(pep_quint[:, k, 1].sum()),
                                 'mae': float(pep_quint[:, k, 0].sum() / pep_quint[:, k, 1].sum()),
                                 'ci95': interval(boot_q[:, k])} for k in range(5)]}
        # error of the three-seed mean against the mean error of a single seed
        single = np.abs(seeds - y[:, None]).mean(1)
        rec['seed_spread']['mean_abs_error_single_seed_vs_ensemble_cell_micro'] = [float(single.mean()), float(ae.mean())]

        # ---- A: bias map (LoRA-D carries the figure; all recipes keep their marginals)
        count = np.zeros((n, 560)); total = np.zeros((n, 560))
        np.add.at(count, (codes, grid), 1); np.add.at(total, (codes, grid), err)
        c, t = count.sum(0), total.sum(0)
        valid = c > 0
        mean_grid = np.where(valid, t / np.where(valid, c, 1), np.nan)
        overall = err.mean()
        ss_between = float(np.nansum(c * (mean_grid - overall) ** 2))
        ss_total = float(((err - overall) ** 2).sum())
        pos_total = total.reshape(n, 28, 20).sum(2); pos_count = count.reshape(n, 28, 20).sum(2)
        aa_total = total.reshape(n, 28, 20).sum(1); aa_count = count.reshape(n, 28, 20).sum(1)
        bg = np.empty((BOOT, 560)); bp = np.empty((BOOT, 28)); ba = np.empty((BOOT, 20)); bo = np.empty(BOOT)
        for b, idx in enumerate(draws):
            ct, cc = total[idx].sum(0), count[idx].sum(0)
            bo[b] = total[idx].sum() / count[idx].sum()
            bg[b] = np.where(cc > 0, ct / np.where(cc > 0, cc, 1), np.nan)
            bp[b] = pos_total[idx].sum(0) / pos_count[idx].sum(0)
            ba[b] = aa_total[idx].sum(0) / aa_count[idx].sum(0)
        ci_g = np.nanpercentile(bg, [2.5, 97.5], axis=0)
        excl0 = valid & ((ci_g[0] > 0) | (ci_g[1] < 0))
        # Relative to the recipe's own overall bias: a uniform offset is not structure.
        ci_gc = np.nanpercentile(bg - bo[:, None], [2.5, 97.5], axis=0)
        excl = valid & ((ci_gc[0] > 0) | (ci_gc[1] < 0))
        pm = pos_total.sum(0) / pos_count.sum(0); am = aa_total.sum(0) / aa_count.sum(0)
        pci = np.percentile(bp, [2.5, 97.5], axis=0); aci = np.percentile(ba, [2.5, 97.5], axis=0)
        pcc = np.percentile(bp - bo[:, None], [2.5, 97.5], axis=0); acc = np.percentile(ba - bo[:, None], [2.5, 97.5], axis=0)
        rec['bias_map'] = {
            'overall_bias_cell_micro': float(overall), 'groups_with_cells': int(valid.sum()),
            'cells_per_group': {'min': int(c[valid].min()), 'median': float(np.median(c[valid])), 'max': int(c[valid].max())},
            'groups_with_interval_excluding_zero': int(excl0.sum()),
            'groups_with_interval_excluding_overall_bias': int(excl.sum()),
            'expected_by_chance_at_5pct': float(0.05 * valid.sum()),
            'max_abs_group_bias': float(np.nanmax(np.abs(mean_grid))),
            'share_of_residual_ss_in_group_means': ss_between / ss_total,
            'in_sample_expectation_without_structure': float((valid.sum() - 1) / len(err)),
            'by_position': {'mean': [float(v) for v in pm], 'ci95': [[float(a), float(b)] for a, b in pci.T],
                            'positions_with_interval_excluding_zero': int(((pci[0] > 0) | (pci[1] < 0)).sum()),
                            'positions_with_interval_excluding_overall_bias': int(((pcc[0] > 0) | (pcc[1] < 0)).sum())},
            'by_amino_acid': {'mean': [float(v) for v in am], 'ci95': [[float(a), float(b)] for a, b in aci.T],
                              'amino_acids_with_interval_excluding_zero': int(((aci[0] > 0) | (aci[1] < 0)).sum()),
                              'amino_acids_with_interval_excluding_overall_bias': int(((acc[0] > 0) | (acc[1] < 0)).sum())}}
        if recipe == 'esm2_35m-lora-D':
            rec['bias_map']['grid_mean'] = [[None if np.isnan(mean_grid[i * 20 + j]) else float(mean_grid[i * 20 + j])
                                             for j in range(20)] for i in range(28)]
            rec['bias_map']['grid_excludes_overall_bias'] = [[bool(excl[i * 20 + j]) for j in range(20)] for i in range(28)]
        out['recipes'][recipe] = rec
    out['sources'] = SOURCES
    (HERE / 'results.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    for r, v in out['recipes'].items():
        s = v['seed_spread']; b = v['bias_map']; d = v['spearman_per_peptide']
        print(r, 'rho q', [round(x, 3) for x in d['quantiles'].values()], '<0', d['below_0'], '<.2', d['below_0_2'],
              'vsSD', round(d['vs_measured_peptide_sd_spearman'], 3))
        print('   seed rho', round(s['spearman_spread_vs_abs_error']['mean'], 3), s['spearman_spread_vs_abs_error']['ci95'],
              'mag', round(s['spearman_abs_prediction_vs_abs_error']['mean'], 3), 'sd~mag', round(s['spearman_spread_vs_abs_prediction'], 3),
              'mae q', [round(x['mae'], 3) for x in s['mae_by_quintile']])
        print('   bias', round(b['overall_bias_cell_micro'], 4), 'excl0', b['groups_with_interval_excluding_zero'], 'exclc', b['groups_with_interval_excluding_overall_bias'], '/', round(b['expected_by_chance_at_5pct']),
              'ss', round(b['share_of_residual_ss_in_group_means'], 4), 'null', round(b['in_sample_expectation_without_structure'], 4),
              'pos', b['by_position']['positions_with_interval_excluding_overall_bias'], 'aa', b['by_amino_acid']['amino_acids_with_interval_excluding_overall_bias'], 'partial', round(s['partial_spearman_spread_vs_abs_error_given_abs_prediction']['mean'],3))


main()
