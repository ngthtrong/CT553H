"""Per-epoch inner-validation MSE of the 60 matched fine-tuning runs (4 recipes x 3 seeds x 5 folds).

Reads only the text logs of the local campaign (EPOCH DONE lines); trains nothing and loads no model.
Run:  python -I research/epoch-validation-curves-2026-12-06/analyze.py
"""
from pathlib import Path
import collections, hashlib, json, re, statistics

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data' / 'README.md').exists())
OUT = TOPIC / 'research/kaggle-roadmap-2026-10-31/output/local'
CAMPAIGN = 'ef138c84579c842e'
LINE = re.compile(r'(tune-\S+) EPOCH DONE epoch=(\d+) validation_mse=([\d.]+) best_epoch=(\d+)')
KEY = re.compile(r'tune-(frozen|lora)-([BD])-(\d+)-(\d+)$')

runs, conflicts, files = collections.defaultdict(dict), 0, []
for log in sorted(OUT.glob('*/logs/*.log')) + sorted(OUT.glob('*/sessions/**/*.log')):
    text = log.read_text(encoding='utf-8', errors='replace')
    if 'EPOCH DONE' not in text:
        continue
    files.append(dict(path=str(log.relative_to(OUT)), sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    for m in LINE.finditer(text):
        e, v, b = int(m[2]), float(m[3]), int(m[4])
        old = runs[m[1]].get(e)
        if old and old[0] != v:
            conflicts += 1
        runs[m[1]][e] = (v, b)

recipes = collections.defaultdict(list)
for name, ep in runs.items():
    k = KEY.match(name)
    recipes[f'{k[1]}-{k[2]}'].append(dict(run=name, curve=[ep[e][0] for e in sorted(ep)], best_logged=ep[max(ep)][1]))
res = dict(source_files=files, conflicting_duplicate_epochs=conflicts, n_runs=len(runs), recipes={})
for r, items in sorted(recipes.items()):
    L = min(len(i['curve']) for i in items)
    excess = []
    for i in items:
        c = i['curve']; best = min(c)
        i['argmin_epoch'] = c.index(best) + 1
        excess.append([100 * (c[e] - best) / best for e in range(L)])
    q = lambda col, p: statistics.quantiles(col, n=4)[p]
    col = lambda e: [x[e] for x in excess]
    res['recipes'][r] = dict(
        n_runs=len(items), common_epochs=L,
        selected_epoch_median=statistics.median(i['argmin_epoch'] for i in items),
        selected_epoch_counts=dict(sorted(collections.Counter(i['argmin_epoch'] for i in items).items())),
        logged_best_matches_argmin=sum(i['best_logged'] == i['argmin_epoch'] for i in items),
        excess_pct_median=[round(statistics.median(col(e)), 3) for e in range(L)],
        excess_pct_q1=[round(q(col(e), 0), 3) for e in range(L)],
        excess_pct_q3=[round(q(col(e), 2), 3) for e in range(L)],
        mse_median=[round(statistics.median(i['curve'][e] for i in items), 5) for e in range(L)])
(HERE / 'results.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
print(json.dumps({k: {x: v[x] for x in ('n_runs','common_epochs','selected_epoch_median','selected_epoch_counts','logged_best_matches_argmin','excess_pct_median')} for k, v in res['recipes'].items()}, indent=1)); print('conflicts', conflicts, 'runs', len(runs))
