"""How much of the inner validation data has WT PSI above 4 (descriptive, no model, no training).

Reads the pinned full-PSI package (hash checked) and counts, for each seed, the peptide-fold pairs
that serve as inner validation and the share of them whose measured WT PSI exceeds 4. The restricted
training arm (B) trains on WT PSI at most 4 but selects hyperparameters on full-range inner
validation, so this share is its exposure to high-PSI labels during model selection.
Run from the repository root with:  .venv/bin/python -I research/inner-validation-exposure-2026-12-06/analyze.py
"""
from pathlib import Path
import hashlib, io, json, zipfile
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'CLAUDE.md').exists())
PKG = ROOT / 'data/processed/packages/degron-data-v3-fullpsi.zip'
EXPECTED = (ROOT / 'research/kaggle-roadmap-2026-10-31/dataset-build.json')
sha = hashlib.sha256(PKG.read_bytes()).hexdigest()
build = json.loads(EXPECTED.read_text(encoding='utf-8'))
recorded = json.dumps(build)
assert sha in recorded, 'package hash differs from dataset-build.json'
z = zipfile.ZipFile(PKG)
read = lambda name: pd.read_parquet(io.BytesIO(z.read('degron-data-v3-fullpsi/' + name)))
outer = read('splits/wide-outer.parquet')                      # 235 saturation peptides, group, outer fold
pep = read('tables/peptides.parquet')[['peptide_id', 'psi_wt_sat']]
outer = outer.merge(pep, on='peptide_id', how='left')
assert len(outer) == 235 and outer.psi_wt_sat.notna().all()
rows = []
for seed in (17, 29, 43):
    inner = read(f'splits/inner-seed{seed}.parquet')
    val = inner[inner.role == 'validation'][['group_id', 'outer_fold']].drop_duplicates()
    # a peptide is inner validation in fold f when its group has role validation in that outer fold
    pairs = outer[['peptide_id', 'group_id', 'psi_wt_sat']].merge(val, on='group_id')
    n, high = len(pairs), int((pairs.psi_wt_sat > 4).sum())
    rows.append({'seed': seed, 'validation_peptide_fold_pairs': n, 'pairs_with_wt_psi_above_4': high,
                 'share': round(high / n, 4)})
shares = [r['share'] for r in rows]
out = {'package_sha256': sha, 'threshold': 4.0, 'per_seed': rows,
       'share_min_percent': round(100 * min(shares)), 'share_max_percent': round(100 * max(shares)),
       'note': 'descriptive; inner validation of the restricted arm covers the full WT-PSI range'}
(HERE / 'results.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
print(json.dumps(out, indent=2))
