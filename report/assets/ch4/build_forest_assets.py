"""Forest plots of the paired MAE differences that answer RQ1 and RQ2-RQ3.

Every value is read from a locked result file (the full-PSI development analysis and the local
campaign review); nothing is recomputed. Each interval is the one the analysis fixed for that
contrast: the adjusted interval when the contrast belongs to an adjusted family, the 95% interval
otherwise. The script fails loudly if a contrast is missing, so a stale figure cannot be printed.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
V3 = json.loads((TOPIC / 'research/kaggle-roadmap-2026-10-31/output-analysis.json').read_text())
CAMP = json.loads((TOPIC / 'research/output-review-2026-11-06/results.json').read_text())

BLUE, ORANGE, GREEN, GRAY = '#0072B2', '#D55E00', '#009E73', '#666666'
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman'],
                     'font.size': 11.5, 'axes.spines.top': False, 'axes.spines.right': False,
                     'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.facecolor': 'white'})


def v3(a, b):
    found = [c for c in V3['contrasts'].values()
             if c['a'] == a and c['b'] == b and c['metric'] == 'mae' and c['stratum'] is None]
    assert len(found) == 1, (a, b)
    c = found[0]
    interval = c['ci_adjusted'] if c['multiplicity'] > 1 else c['ci95']
    return c['delta'], interval


def camp(a, b):
    key = f'{a} minus {b}; mae'
    c = CAMP['contrasts'][key]
    interval = c['ci_adjusted'] if c.get('multiplicity', 1) > 1 else c['ci95']
    return c['delta'], interval


def signed(x, digits=4):
    return f'{x:+.{digits}f}'.replace('-', '\u2212')


def forest(rows, name, xlabel, xlim, height):
    """rows: list of (label, delta, interval, colour); a None row draws a group gap.
    The estimate and its interval are printed to the right of each row, so the figure carries
    the numbers that a table would have carried."""
    fig, ax = plt.subplots(figsize=(6.6, height))
    y = 0
    ticks, labels = [], []
    for label, delta, interval, colour in rows:
        if label is None:
            y += 0.6
            continue
        ax.errorbar([delta], [y], xerr=[[delta - interval[0]], [interval[1] - delta]], fmt='o',
                    color=colour, capsize=4, markersize=6, linewidth=1.5)
        ax.annotate(f'{signed(delta)} [{signed(interval[0])}, {signed(interval[1])}]',
                    xy=(1.03, y), xycoords=('axes fraction', 'data'), va='center', fontsize=10.5)
        ticks.append(y)
        labels.append(label)
        y += 1
    ax.axvline(0, color=GRAY, linestyle='--', linewidth=1)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    fig.savefig(HERE / f'{name}.pdf', bbox_inches='tight')
    fig.savefig(HERE / f'{name}.png', dpi=200, bbox_inches='tight')
    plt.close(fig)


XLABEL = 'Change in MAE (PSI); below zero favours the first-named method'

# RQ1: what the training range and the use of the labels change.
r1 = []
for label, a, b in [('Ridge: full range minus restricted range', 'ordered-w5-D', 'ordered-w5-B'),
                    ('Ridge: balanced minus restricted range', 'ordered-w5-E', 'ordered-w5-B'),
                    ('Ridge: quality-weighted minus unweighted', 'sat-quality-D', 'sat-only-D')]:
    d, ci = v3(a, b)
    r1.append((label, d, ci, BLUE))
r1.append((None, 0, None, None))
for label, a, b in [('Frozen ESM-2 35M: full range minus restricted',
                     'local:esm2_35m-frozen-D', 'local:esm2_35m-frozen-B'),
                    ('LoRA: full range minus restricted',
                     'local:esm2_35m-lora-D', 'local:esm2_35m-lora-B')]:
    d, ci = camp(a, b)
    r1.append((label, d, ci, ORANGE))
forest(r1, 'fig-forest-rq1', XLABEL, (-0.05, 0.015), 3.6)

# RQ2 and RQ3: representation, head and pre-training.
r2 = []
d, ci = v3('esm2_35m-cnn-D', 'esm2_35m-pointwise-D')
r2.append(('Frozen ESM-2 35M: CNN minus pointwise head', d, ci, BLUE))
d, ci = camp('local:nested-family-selection', 'kaggle:ordered-w5-D')
r2.append(('Nested family selection minus ridge', d, ci, BLUE))
r2.append((None, 0, None, None))
for label, enc in [('ESM-2 8M', 'esm2_8m'), ('ESM-2 35M', 'esm2_35m'), ('ESM-2 150M', 'esm2_150m'),
                   ('ESM-2 650M', 'esm2_650m'), ('ESM-1b 650M', 'esm1b_650m'),
                   ('ESM-1v 650M', 'esm1v_650m_1'), ('ESM C 300M', 'esmc_300m'),
                   ('ProtT5 encoder', 'prott5_encoder'), ('Ankh base', 'ankh_base')]:
    d, ci = camp(f'local:{enc}-context-D', f'local:{enc}-only-D')
    r2.append((f'{label}: context minus window only', d, ci, ORANGE))
r2.append((None, 0, None, None))
d, ci = v3('cnn-transfer-dpsi_rep1-D', 'cnn-transfer-scratch-D')
r2.append(('One-hot CNN: scanning pre-training minus scratch', d, ci, GREEN))
forest(r2, 'fig-forest-rq23', XLABEL, (-0.03, 0.012), 5.6)
print('wrote fig-forest-rq1 and fig-forest-rq23')
