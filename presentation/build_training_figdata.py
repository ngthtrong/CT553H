#!/usr/bin/env python3
"""Collect the real numbers behind the illustrated training diagrams (read only).

    /home/ngthtrong/CT553H/.venv/bin/python -I presentation/build_training_figdata.py

Sources (nothing is trained, no model is loaded):
  - data/processed/v3-fullpsi/{tables,splits}        development set W, folds, example peptide, read bins
  - research/kaggle-roadmap-2026-10-31/output/local/*/logs   training logs (EPOCH DONE, batch loss, seconds)
  - research/epoch-validation-curves-2026-12-06/results.json  inner-validation MSE by epoch (60 runs)
  - research/lora-refit-transfer-2026-11-16/model-card.json    final refit model card
  - ESM-2 35M safetensors header (tensor shapes only) for the parameter counts
Writes presentation/assets/slides/training-figure-data.json
"""
from __future__ import annotations

import json
import re
import struct
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "assets" / "slides" / "training-figure-data.json"
DATA = ROOT / "data" / "processed" / "v3-fullpsi"
RES = ROOT / "research"
CAMP = RES / "kaggle-roadmap-2026-10-31" / "output" / "local"
AA = "ACDEFGHIKLMNPQRSTVWY"

out: dict = {}

# ---------------------------------------------------------------- A: data
pep = pd.read_parquet(DATA / "tables" / "peptides.parquet")
sat = pd.read_parquet(DATA / "tables" / "saturation-cells.parquet")
wide = pd.read_parquet(DATA / "splits" / "wide-outer.parquet")
obs = pd.read_parquet(DATA / "tables" / "observations.parquet")
W = pep[pep.has_saturation == True].copy()  # noqa: E712
assert len(W) == 235 and len(sat) == 122412

ex_id = "A6NMZ7_COL6A6_28"
ep = sat[sat.peptide_id == ex_id]
seq = ep.wt_sequence.iloc[0]
mat = np.full((28, 20), np.nan)
for r in ep.itertuples():
    mat[r.position_1based - 1, AA.index(r.mut_aa)] = r.dpsi_mean
top = ep.loc[ep.dpsi_mean.abs().idxmax()]
bins = obs[(obs.cell_id == top.cell_id)].sort_values("replicate_id")
out["example"] = {
    "peptide_id": ex_id, "sequence": seq, "psi_wt": float(ep.psi_wt_sat.iloc[0]), "stratum": str(ep.psi_stratum.iloc[0]),
    "aa_order": AA, "matrix": [[None if np.isnan(v) else round(float(v), 4) for v in row] for row in mat],
    "n_cells": int(len(ep)),
    "cell": {"position": int(top.position_1based), "wt": top.wt_aa, "mut": top.mut_aa, "dpsi_mean": float(top.dpsi_mean),
             "dpsi_a": float(top.dpsi_a), "dpsi_b": float(top.dpsi_b), "psi_mut_a": float(top.psi_mut_a), "psi_mut_b": float(top.psi_mut_b),
             "bins": {r.replicate_id: [float(getattr(r, f"nb{i}")) for i in range(1, 7)] for r in bins.itertuples()},
             "psi_wt_a": float(bins.psi_wt.iloc[0]) if len(bins) else None},
}
edges = np.arange(1.5, 6.01, 0.25)
hist, _ = np.histogram(W.psi_wt_sat, bins=edges)
out["psi_wt_hist"] = {"edges": edges.round(2).tolist(), "counts": hist.tolist(),
                      "strata": {k: int(v) for k, v in W.psi_stratum.value_counts().items()}}
wf = wide.set_index("peptide_id").outer_fold
sat["outer_fold"] = sat.peptide_id.map(wf)
out["folds"] = [{"fold": int(f), "peptides": int((wide.outer_fold == f).sum()), "groups": int(wide[wide.outer_fold == f].group_id.nunique()),
                 "cells": int((sat.outer_fold == f).sum())} for f in range(5)]
out["cells_per_peptide_median"] = float(sat.groupby("peptide_id").size().median())
out["reads_median"] = float(sat.reads_a.median())
out["n_observation_rows"] = int(len(obs))
# inner split, seed 17, outer fold 0
inner = pd.read_parquet(DATA / "splits" / "inner-seed17.parquet")
role = inner[inner.outer_fold == 0].set_index("group_id").role
sat["role"] = sat.group_id.map(role)
r = sat.role.value_counts()
armB = sat[(sat.role == "train") & (sat.psi_wt_sat <= 4)]
out["inner_split_seed17_fold0"] = {
    "cells": {k: int(r.get(k, 0)) for k in ["train", "validation", "test"]},
    "train_cells_arm_B": int(len(armB)), "train_cells_arm_D": int((sat.role == "train").sum()),
    "groups": {k: int(sat[sat.role == k].group_id.nunique()) for k in ["train", "validation", "test"]},
}

# ---------------------------------------------------------------- B/C: logs
LINE = re.compile(r"^(\d\d:\d\d:\d\d) (\S+) (inner|refit) epoch=(\d+)/(\d+) batch=(\d+)/(\d+) loss=([0-9.eE+-]+)")
DONE = re.compile(r"EPOCH DONE epoch=(\d+) validation_mse=([-0-9.eE+]+) best_epoch=(\d+) seconds=([0-9.]+)")


def parse(path: Path) -> dict:
    trace, done = [], []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(ln)
        if m:
            _, _, phase, ep, eps, b, nb, loss = m.groups()
            trace.append({"phase": phase, "epoch": int(ep), "epochs": int(eps), "batch": int(b), "batches": int(nb), "loss": float(loss)})
            continue
        m = DONE.search(ln)
        if m:
            done.append({"epoch": int(m.group(1)), "validation_mse": float(m.group(2)), "best_epoch": int(m.group(3)), "seconds": float(m.group(4))})
    return {"trace": trace, "epochs": done}


logs = {}
for name, rel in [("lora_D_17_0", "ef138c84579c842e/logs/tune-lora-D-17-0.log"), ("frozen_D_17_0", "e7097449883a51d8/logs/tune-frozen-D-17-0.log")]:
    p = CAMP / rel
    if p.exists():
        logs[name] = parse(p)
for seed in (17, 29, 43):
    for mode in ("lora", "frozen"):
        p = CAMP / "aa4fc2b7ce29abf9" / "logs" / f"refit-{mode}-D-{seed}.log"
        if p.exists():
            logs[f"refit_{mode}_D_{seed}"] = parse(p)
out["logs"] = logs

ev = json.loads((RES / "epoch-validation-curves-2026-12-06" / "results.json").read_text())
out["epoch_curves"] = {k: {kk: v[kk] for kk in ("n_runs", "common_epochs", "selected_epoch_median", "selected_epoch_counts", "mse_median",
                                                  "excess_pct_median", "excess_pct_q1", "excess_pct_q3")} for k, v in ev["recipes"].items()}

mc = json.loads((RES / "lora-refit-transfer-2026-11-16" / "model-card.json").read_text())
out["model_card"] = {"campaign": mc["campaign"], "base_model": mc["base_model"], "base_revision": mc["base_revision"], "adapter": mc["adapter"],
                     "models": [{"seed": m["seed"], "epochs": m["epochs"], "bytes": m["bytes"], "sha256": m["sha256"]} for m in mc["models"]],
                     "calibrator_sha256": mc["calibrator"]["sha256"], "parity": mc["parity"]["tests"], "atol": mc["parity"]["atol"]}

# parameter counts from the safetensors header (shapes only)
st = next((CAMP.parent / "weights" / "esm2_35m").glob("*/model.safetensors"))
with open(st, "rb") as fh:
    n = struct.unpack("<Q", fh.read(8))[0]
    header = json.loads(fh.read(n))
base = sum(int(np.prod(v["shape"])) for k, v in header.items() if k != "__metadata__")
base_enc = sum(int(np.prod(v["shape"])) for k, v in header.items() if k != "__metadata__" and not k.startswith("lm_head"))
d, layers, r_ = 480, 12, 8
lora = layers * 2 * (r_ * d + d * r_)
head = (2 * d + 60) * 64 + 64 + 64 + 1
out["params"] = {"checkpoint_total": base, "encoder": base_enc, "hidden": d, "layers": layers, "lora": lora, "head": head,
                 "trainable": lora + head, "trainable_pct_of_encoder": round(100 * (lora + head) / base_enc, 3)}

# class mix of the label in W (three-class calibrator)
y = sat.dpsi_mean
out["class_mix"] = {"neg": int((y <= -1).sum()), "neutral": int(((y > -1) & (y < 1)).sum()), "pos": int((y >= 1).sum()), "n": int(len(y))}


# reads per cell (QC threshold 10), log10 histogram
lr = np.log10(sat.reads_a.to_numpy(float))
re_ = np.arange(1.0, 3.9, 0.15)
rh, _ = np.histogram(lr, bins=re_)
out["reads_hist"] = {"edges": re_.round(2).tolist(), "counts": rh.tolist(), "median": float(sat.reads_a.median()), "min": float(sat.reads_a.min())}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("wrote", OUT, OUT.stat().st_size, "bytes")
print("folds", out["folds"])
print("inner", out["inner_split_seed17_fold0"])
print("params", out["params"])
print("class_mix", out["class_mix"])
print("example cell", out["example"]["cell"])
print("logs", {k: (len(v["trace"]), v["epochs"][:3]) for k, v in logs.items()})
