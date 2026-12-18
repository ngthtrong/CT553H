# Thesis Defense Speaker Script — CT553H (Simple English, B2 or Lower)

- **Topic:** Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application
- **Student:** Nguyen Thanh Trong · **Supervisor:** Ho Quang Thai, Ph.D.
- **Target time:** ~16 minutes (including ~3 minutes of live demo)

## Overview & Time Plan

| Part | Main Topic                                 | Slides                       | Time  |
| ---- | ------------------------------------------ | ---------------------------- | ----- |
| 1    | Problem & Why It Matters                   | Slides 1–4                  | ~2:15 |
| 2    | Past Work & Proposal                       | Slides 5–6                  | ~1:30 |
| 3    | Training Pipeline A–B–C *(main focus)* | Slides 7–10                 | ~4:00 |
| 4    | Results, Two Default Models & Web App      | Slides 11–15                | ~4:25 |
| —   | Live App Demo                              | Switch screen after Slide 15 | ~3:00 |
| 5    | Conclusions, References & Backup           | Slides 16–20                | ~0:55 |

> **3 quick notes before speaking:**
>
> - **Slide 3:** Say **"single mutation (changing just 1 amino acid)"**, not "single-cell mutation".
> - **Slide 4:** Mention *synthetic biology* and *targeted protein degradation (TPD)* only as the bigger picture, then move quickly to the huge number of combinations and keep the clear scope (only predicting ΔPSI in the GPS assay, not drug design or medical diagnosis).
> - **Slide 20:** Open this slide **only** if the committee asks about protein language model (pLM) size or how our model compares to PAP or Degformer.

---

## Part 1 — Problem & Why It Matters

### Slide 1 — Title Slide `(0:20)`

*Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application*

Good morning, respected members of the committee. My name is **Nguyen Thanh Trong**, a Software Engineering student. I did my graduation thesis under the supervision of **Dr. Ho Quang Thai**.

Today, I will present my topic: **"Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application."**

In short, my thesis has two connected parts. First, I build and carefully test a model that predicts how a single amino-acid change affects a protein breakdown signal. Second, I build a complete web app so users can look up and study these predictions clearly and safely.

---

### Slide 2 — Presentation Overview `(0:20)`

*Presentation overview*

My talk has **4 clear parts**:

1. **Problem and motivation (Slides 3–4):** What biological problem we are solving, and why lab tests alone are not enough.
2. **Prior work and proposal (Slides 5–6):** What past studies have done, what is still missing, and what training method I propose.
3. **Main focus — Training pipeline from overview to details (Slides 7–10):** A close look at the three stages **A, B, and C**, from raw lab data to the final model.
4. **Results, web app, and conclusion (Slides 11–16):** Three main test results, why the app has two default models, an overview of the web tool, a 3-minute live demo, and my final conclusions.

Let me start with the first part.

---

### Slide 3 — Biological Problem & Scope `(0:55)`

*One amino-acid change can alter a degradation signal*

To make this easy to follow, let me start from the basic biology.

Our bodies are made of trillions of cells. Inside each cell, **proteins** do many key jobs, such as running chemical reactions, carrying materials, and sending signals. However, proteins do not last forever. When a protein finishes its job or gets damaged, the cell must break it down at the right time to stay balanced.

A **degron** is a short sequence on a protein that works like an **"expiry label."** As shown on the top right, the cell's clean-up system (ubiquitin–proteasome) reads this label and breaks the protein down.

This thesis looks at a **single mutation** — changing **1 amino acid** in a 28-amino-acid peptide. Even one change can make a degron weaker, stronger, or disappear.

To measure this, the **GPS assay** gives a **PSI score** from **1** (unstable, breaks down fast) to **6** (very stable). Given the original sequence and one change (bottom right), my model predicts:

- **ΔPSI = PSI(mutant) − PSI(original)** *(positive means more stable; negative means less stable)*.

To be clear on scope: the model predicts **only ΔPSI in the GPS assay** — not the specific E3 enzyme, not full-protein lifetime in the body, and not medical or clinical results.

---

### Slide 4 — Why This Is Necessary `(0:45)`

*Why this is necessary: substitutions outnumber what any assay can measure*

Now that the problem is clear, the next question is: *why do we need to predict ΔPSI?*

At the top of the slide is **why degron stability data is useful**:

- **Synthetic biology:** Build degron "switches" to control protein levels in cells.
- **TPD drugs (PROTACs & molecular glues):** Find E3 binding areas and flag drug-resistance sites early.
- *(As the orange box reminds us, this thesis only predicts ΔPSI — it does not design drugs.)*

We **must** use a computer model because there are too many combinations:

- **Left (general rule):** One 28-amino-acid peptide already has **28 × 19 = 532** single mutations. Across thousands of proteins, the total space is huge.
- **Right gray box (lab reality):** Even the largest dataset (Zhang et al., 2023) fully measured only **235 peptides**, plus **1,410** tested with just 1 of 19 changes per spot — most other peptides have **no data at all**.

The gap is not about measuring one peptide poorly. It is that lab experiments simply cannot keep up with so many combinations. This leads to our main question: *for a peptide that has never been measured, which mutations should a lab try first?*

---

## Part 2 — Past Work & Proposal

### Slide 5 — Prior Work: What Exists, What Is Missing, What This Thesis Adds `(0:50)`

*Prior work: what exists, what is missing, what this thesis adds*

To answer that question, I selected **5 key studies**, each with one clear role:

1. **Zhang et al. (2023):** Our GPS label source (28-amino-acid peptides and PSI scores).
2. **Voutsinos et al. (2026) · PAP:** Nearest model — a CNN predicting peptide levels, then subtracting mutant minus original.
3. **Zheng et al. (2024) · MetaDegron:** Nearby task — predicts *which E3 ligase* binds, not ΔPSI.
4. **Degformer (2026):** Closest Transformer architecture (not peer-reviewed), but its released checkpoint leaked our test data into training.
5. **Bernett et al. (2024):** Warns that random splits in biology inflate scores because similar sequences land in both train and test.

**What is missing:** Past studies use different targets, so we cannot compare them directly; none does a matched **LoRA vs. frozen** test on ΔPSI; and this task needs a strict anti-leak design.

**What this thesis adds:** One ΔPSI regression task, a fair LoRA vs. frozen comparison on the same data/folds/seeds, protein-group folds, a locked test set, and honest reporting of failure cases.

---

### Slide 6 — Proposal: Before and After `(0:40)`

*Proposal: a wider label range, an adapted encoder, a locked test*

Here is my proposal compared **Before → After** against the early project baseline:

- **Labels:** Expand from `WT PSI ≤ 4` to the **full WT PSI range** (**235 peptides**, **122,412 cells**).
- **Model:** Move from 180-feature **Ridge** to **ESM-2 35M + LoRA**, keeping Ridge (`±5` context) as a fixed reference.
- **Evaluation:** Replace the 91-peptide benchmark with **protein-group folds (MMseqs2)** on **W**, plus held-out source **T** scored once.
- **Output:** Add **calibrated 3-class probabilities** alongside raw ΔPSI.

This comes down to **3 simple rules**: *(1) cover the full label range*, *(2) adapt with a fair control*, and *(3) lock the test* — which match our three result slides.

---

## Part 3 — Training Pipeline A–B–C *(Main Focus)*

### Slide 7 — Overview of the Training Pipeline `(0:25)`

*Methodology: the whole training pipeline in three parts*

> *Entering the main focus (~4 minutes for Slides 7–10).*

The full pipeline has **7 stops** across **3 stages (A, B, C)**, detailed in the next three slides:

- **A — Data (stops 1–4):** Turn GPS reads into PSI and ΔPSI, group proteins, and build 5 outer folds.
- **B — Nested development on W (stop 5):** Run 3 seeds × 5 folds comparing Ridge, frozen ESM-2, and LoRA to get out-of-fold (OOF) predictions.
- **C — Final training (stops 6–7):** Lock the plan, retrain on all of W, calibrate, and package the model.

Notice the **dashed orange track**: **held-out source T** (1,410 peptides) splits off and stays locked from stop 4 — never entering training or calibration, and scored **only once at the end**.

---

### Slide 8 — Part A: Data Collection and Processing `(1:10)`

*A · Data collection and processing*

Stage A turns raw lab reads into clean labels and leak-free splits in 4 steps:

- **Step 1 — GPS assay:** Public data from Zhang et al. (2023) and UniProt (versions and hashes pinned). Peptide–GFP cells are sorted into **6 brightness bins** across two halves (`half a/b`). For example, **`L5D`** shifts into bins 4–6, meaning it makes the peptide more stable.
- **Step 2 — PSI & QC:** Compute `PSI = Σ(bin × reads) / Σ(reads)`, keeping cells with **≥ 10 reads** (median ~327) and ≥ 10 synonymous cells per half for the baseline. Crucially, **no peptide is dropped because of its original WT PSI**.
- **Step 3 — ΔPSI labels:** Subtract original from mutant PSI and average both halves → a **28 × 19 matrix** (532 cells). On example peptide **`A6NMZ7`**, **`L5D`** is **+1.73**; strong events are **≥ +1** and **≤ −1**.
- **Step 4 — Anti-leak folds:** **MMseqs2** clusters **221 protein groups** into **5 fixed outer folds** (47 peptides each), so no protein group appears in both train and test. The line at `WT PSI = 4` splits **arm B** (`≤ 4`) from **arm D** (full range).

**Output — two sets with no shared protein groups:** **W** (235 peptides, 122,412 cells, 221 groups) and **T** (1,410 peptides, 39,234 cells, 730 groups — examined briefly before, so this is **post-hoc transfer**).

---

### Slide 9 — Part B: Nested Development on W `(1:15)`

*B · Nested development on W*

Stage B is the core training loop on W, split into two halves:

**Top half — LoRA-D architecture:**

- **Sequence-only input:** Takes only `WT` and `mut` strings (red "no" icon: measured PSI, read counts, and fold IDs are never inputs).
- **ESM-2 35M + LoRA:** Freeze all 12 base layers (~33.8M parameters) to prevent overfitting, and add small **LoRA** adapters (*rank 8, α = 16*) to *query* and *value*.
- **Difference & Head:** Subtract `mut − WT`, combine **1,020 values** (480 at the mutated spot + 480 peptide mean + 60 basic sequence features), and pass through a small MLP (`1020 → 64 → 1`). Only **249,729 parameters (0.74%)** are trained.

**Bottom half — Nested evaluation & controls:**

- Run **3 seeds (17, 29, 43) × 5 outer folds = 15 runs** *(all 3 seeds share one outer fold split)*. Inside each run, the 4 training folds split into `inner train / val` to compare **arm B** and **arm D** on the same `val` and `test`.
- Compare against two controls: **9 frozen pLMs + Ridge** (540 fits) and a **matched frozen vs. LoRA control** with identical data, folds, seeds, and head.
- Pick stopping epochs by `val` MSE (median **epoch 2** for LoRA, **epoch 1** for frozen), retrain on 4 folds, and score `test` → giving **OOF predictions for all 122,412 cells of W**.

---

### Slide 10 — Part C: Final Training and the Locked Test `(1:10)`

*C · Final training and the locked test*

To build one final serving model and score T, Stage C follows 6 steps:

1. **Lock the protocol:** Fix the plan, MAE metric, two comparisons, and **arm D** choice (matching full-range Ridge) with hash `aa4fc2b7` before any prediction on T.
2. **Retrain on 100% of W:** Train fresh **LoRA-D** and **frozen-D** across 3 seeds, fixed to **2 epochs per seed** (~12.8 min/epoch on one RTX 5060 Laptop GPU).
3. **Average 3 seeds:** Each checkpoint is only **~0.97 MB**; inference averages raw ΔPSI across all 3 seeds.
4. **Calibrate 3 classes:** Fit a 3-class logistic model for strong drop (`≤ −1`), neutral, and strong rise (`≥ +1`) — **fit only on W's OOF predictions**, never touching T.
5. **Package & matching check:** Save the model card with hashes; **parity passes** between web and research code (max diff **3.0 × 10⁻⁶**).
6. **Score T once:** Unlock T (1,410 peptides, 39,234 cells) for two locked tests: **LoRA-D vs. frozen-D** and **LoRA-D vs. Ridge W5-D**.

---

## Part 4 — Experimental Results & Web Application

### Slide 11 — Result 1: Wider Labels and LoRA Lower Error on W `(1:00)`

*Result 1 · Full-range training and LoRA lower development error*

Now let us look at what actually lowers prediction error on the development set **W**. On these charts, **further to the left means lower error**.

- **Why LoRA clearly helps (chart a):** Notice how both orange **LoRA** dots sit far to the left of the blue **Frozen** dots. Even a single LoRA seed (the gray `×` marks) already beats the frozen average. You can also see why we average 3 seeds: the orange ensemble dot moves noticeably further left than any single seed on its own.
- **Why the gain is real (chart b):** Both blue confidence bars stay completely to the left of the dashed zero line. That tells us adapting the encoder with LoRA gives a steady, reliable gain over the exact same frozen model — not random luck. Compared to always predicting "no change," LoRA-D cuts about **16.5%** of the error.
- **What matters most overall:** Widening training labels to the full WT PSI range helps the frozen and Ridge models clearly. Across the full study, **wider label coverage and LoRA adaptation** improve accuracy far more than simply switching to a larger frozen model.
- **Honest limits:** Notice on chart (a) that LoRA-B and LoRA-D sit almost at the same point — so wider labels do not always improve LoRA further on W. Also, for the most stable peptides (`WT PSI > 5`), no model beats predicting zero, and LoRA's extra accuracy comes at a steep CPU time cost (**39.1 seconds** vs. **20.2 milliseconds** for calibrated Ridge).

---

### Slide 12 — Result 2: Held-Out Source T — Both Comparisons Won, One Group Lost `(1:10)`

*Result 2 · Held-out source: both contrasts won, one stratum lost*

The next question is whether LoRA's advantage still holds on the **1,410 peptides of held-out source T**, scored only once after retraining on W.

- **Overall transfer works (top charts):** On the top-left bar chart, **LoRA-D** is clearly the shortest bar. What stands out is that **Frozen-D and Ridge W5-D barely beat the gray "Zero predictor" bar**, while LoRA-D pulls away from it (cutting about **13.8%** of its error). On the top-right, both locked comparison intervals sit completely left of zero, showing the lead transfers beyond W.
- **A warning on probabilities (middle-right box):** LoRA-D ranks strong hits well (`AUROC > 0.90`) and lowers overall probability error (Brier). However, its calibration error on positive hits (ECE) actually gets slightly worse. This reminds us not to rely on one summary number to assume probabilities are well calibrated.
- **Why the model fails on very stable peptides (bottom charts):** Look at the crossing pattern in panel (a). As original stability increases from left (`≤ 3`) to right (`> 5`), the **gray Zero predictor line drops sharply**, because typical mutation changes are smaller in the most stable group. Meanwhile, every learned model gets worse — and at **`WT PSI > 5`**, LoRA-D crosses above the gray line. Panel (b) confirms this reversal with the orange bar sitting fully above zero: predicting "no change" genuinely beats LoRA-D here.
- **Open limits:** A planned check ruled out sequence similarity to training peptides as the cause of LoRA's win, yet we still do not know why it flips above PSI 5. Also, because T was viewed in earlier work, this is **post-hoc transfer**, not a fully untouched external test.

---

### Slide 13 — Result 3: Same Selection Budget, More True Hits `(0:50)`

*Result 3 · One selection budget, more measured hits*

Lower error is useful in theory, but what does it actually give a biology lab with a fixed budget? These two curves answer that using a past-data replay on W.

- **How to read the curves:** The horizontal axis is how many mutations per peptide a lab can afford to test, from 1 up to all 532. At the two ends, every method naturally meets — if you test almost nothing or almost everything, ranking does not matter. **The real value is in the middle budgets** (around 5 to 100 picks per peptide), where labs actually work. Across that whole middle region, the **LoRA curves stay clearly on top**, ahead of Ridge and Frozen, and far above the gray random line.
- **What that means in practice:** Take a realistic budget of **10 picks per peptide** (**2,350 picks** total). Random picking gets under 10% right. Ridge lifts that to about 46%. **LoRA-D pushes it past 53% (1,260 true hits)** — finding **173 extra true stabilizing mutations** for the exact same amount of lab work.
- **Keep the limit clear:** This is still a replay on past data, not a new lab trial. It counts mutation picks rather than real lab costs, and the probability errors we noted earlier mean top-ranked picks still need caution.

---

### Slide 14 — Why Two Models Are Registered as Defaults `(0:45)`

*Why two models are registered as defaults*

If LoRA-D is more accurate, why keep both models as defaults? It is a practical engineering trade-off:

- **Calibrated ridge (`m3-ext4.0-platt-v1`, restricted benchmark — public default):** Very fast (**20.2 ms/tile** p95), matches research code within **10⁻⁹**, has tested Platt calibration (Brier **0.1272 → 0.0925**), and its own **domain gate** (**AUROC 0.9111**).
- **LoRA-D (local default):** Lowest error on W (`0.3650`) and T (`0.3470`), passing 9/9 parity tests (`≤ 3.0 × 10⁻⁶`). Not the public default yet because CPU inference takes **39.1 s/tile** (**1,938× slower**, way over the 300 ms goal) and needs its own full-PSI domain gate.

This is a **configuration choice based on evidence** — it does not rank the models or change any research result.

---

### Slide 15 — Application Overview: The *Degron Footprint* Tool `(0:40 + ~3:00 demo)`

*Application overview · the Degron Footprint tool*

The **Degron Footprint** web app has **4 main feature groups** on the left:

1. **Predict & rank:** Score a 28-mer or UniProt tile (28 × 19 matrix, footprint, 3D AlphaFold); full proteins run as durable background jobs.
2. **Evidence first:** Two-tier domain gate and warnings always appear before scores, with measured overlays, ClinVar, UniProt, CSV/TSV comparison, and a DOME card.
3. **Workspace:** Projects, unchanging snapshots, 2-model comparison, and CSV or printable HTML/PDF reports with full source details.
4. **Two models, two modes:** Pick/compare Ridge and LoRA-D; supports accounts (roles, quotas) or single-user mode *(public setup tested locally only, not deployed online)*.

On the right is the **Docker Compose** stack (React/nginx, FastAPI, separate worker on a **PostgreSQL 16** queue, hash-checked ETL) — a locally tested software tool, not biological proof.

> **→ Switch to the web app screen:** Walk through the **[Live App Demo](#live-app-demo)** (~3 minutes) at the bottom of this file, then return to **Slide 16**.

---

## Part 5 — Conclusions, References & Backup

### Slide 16 — Conclusions `(0:45)`

*Conclusions: what the evidence supports and where it stops*

> *Keep this slide on screen during Q&A.*

Let me honestly summarize the thesis in 3 columns:

- **What the evidence supports:** Covering the full WT PSI range beats just adding protein clusters; LoRA lowers error vs. frozen controls on both W and T; under one budget it finds more true hits; and the web app passed local acceptance tests.
- **What it does not prove:** Not a fully independent test (T was viewed before); loses to predicting zero above `WT PSI > 5`; 3 seeds share one outer fold split; no new wet-lab or clinical proof, and the public setup is not deployed online.
- **Next steps:** Test on brand-new labels, run forward-looking lab checks on top candidates, and deploy the public setup to measure real performance.

---

### Slide 17 & 18 — References `(0:05)`

*References (1/2) & References (2/2)*

Here are the 17 main references cited in the slides so the committee can check any source during Q&A. *(Move to Slide 19)*

---

### Slide 19 — Thank You `(0:05)`

*Thank you*

Thank you very much to the committee and Dr. Ho Quang Thai for listening. I am happy to answer your questions.

> *Step back to **Slide 16** so the conclusion summary stays visible during Q&A.*

---

### Slide 20 — Backup: Representation & Published Models *(RQ2)*

*Backup · Representation (RQ2): bigger frozen encoders and published predictors do not win*

> *Open ONLY if asked: **"Why not use ESM-2 650M?"** or **"How does it compare to PAP / Degformer?"***

- **9 frozen pLMs + Ridge (left & top card):** The axis spans only **0.400–0.407 PSI** — all 9 sit very close (**0.3995** ESM-2 8M to **0.4056** ESM-2 650M/ProtT5). Bigger frozen models do not lower error, and W5 helps only 3 of 9. Nested selection across 36 candidates reaches **0.3945**, still far behind LoRA-D (**0.3650**). *(Frozen features only; LoRA on bigger encoders was not run.)*
- **Published models (91-peptide benchmark, AUROC):** My **Ridge** scores **0.8082**, beating frozen **ΔPAP** (**0.7693**, +0.0389). **Degformer's** released checkpoint hits **0.9248**, but **88.12%** of the cells (and all 91 original peptides) leaked into its training file; retrained cleanly, it drops to **0.7500** (**0.0582** below Ridge).

---

## Live App Demo

*Target time: ~3:00 (5 stages, zero cold-model waiting on stage)*

> **Why this 5-stage flow?** It links directly to **Slide 8** (`A6NMZ7` `L5D = +1.73`), **Slide 14** (`LoRA-D` vs. `Ridge`), and **Slide 15** (durable worker + clear source tracking), showing the 5 strongest features of the app smoothly:
>
> 1. **98-tile map with clear domain status** (icons + text, not color alone) on `COL6A6` (`A6NMZ7`).
> 2. **"Evidence before numbers" UX + 28 × 19 matrix + overlays & 3-seed spread** (matching `L5D` and 3 ClinVar variants).
> 3. **Local 3D AlphaFold structure viewer** colored by Footprint, rotatable live, and switchable to `pLDDT` confidence.
> 4. **Saved unchanging snapshot & live 2-model comparison** (`LoRA-D` vs. `Ridge`, instant run).
> 5. **Durable whole-protein job on `PTEN`** (domain gate automatically refuses 2 of 17 out-of-domain windows) + **DOME model card**.

### Stage Timing Guide

| Time             | Stage                                    | Key Highlight                                                                       |
| ---------------- | ---------------------------------------- | ----------------------------------------------------------------------------------- |
| `0:00 – 0:10` | Opening boundary                         | State software limits in the very first sentence                                    |
| `0:10 – 0:45` | 1. Search `A6NMZ7` → tile 28          | Clear 98-tile domain map; instant LoRA-D result via cache                           |
| `0:45 – 1:45` | 2. Matrix, Overlays, Seed SD & 3D        | Warning before scores; `L5D` links to Slide 8; spin 3D model by Footprint / pLDDT |
| `1:45 – 2:25` | 3. Save snapshot & Compare 2 models      | Unchanging snapshot; direct LoRA-D vs. Ridge view (links to Slide 14)               |
| `2:25 – 2:55` | 4. Open whole-protein job `PTEN`       | Separate worker + 2-lane Footprint + 2 of 17 windows refused by domain gate         |
| `2:55 – 3:10` | 5. Quick Model Card *(if time allows)* | DOME summary, weights SHA-256, exports → back to Slide 16                          |

---

### Opening Boundary `(0:00 – 0:10)`

**Action:** Start on the home page `http://127.0.0.1:8080` (signed in, light theme, English or Vietnamese chosen upfront).

**Spoken line:**
Before I click anything, let me repeat one key boundary: *Degron Footprint* is a software tool built on a development benchmark for research lookup and ranking — it is not biological proof or a medical diagnostic tool.

---

### Stage 1 — Search `A6NMZ7` & Domain Tile Map `(0:10 – 0:45)`

**Action:**

1. Click **New analysis** → **Choose a protein**.
2. Type **`A6NMZ7`** → select **COL6A6 (`A6NMZ7`)** to open its 98-tile map.
3. Point briefly at dark green / hatched / dotted boxes → click **tile 28** (`residues 622–649`).
4. Click **Predict this tile** → when *"This model is slow"* pops up, click **Start anyway** *(loads right away from the warmed cache)*.

**Spoken line:**
Let me search for protein **`A6NMZ7` (COL6A6)** — 2,263 residues split into 98 windows of 28 amino acids. Notice that the tile map does not rely on color alone. Every domain status uses both a **pattern and clear text**: solid green means *in domain*, hatched means *outside domain*, and dotted means *unreliable measurement* or *unknown*.

I select **tile 28** (residues 622–649, measured PSI 1.88) — the exact example peptide from Slide 8. My local app defaults to **LoRA-D**. Because LoRA is slow on CPU, the app warns the user first. I click **Start anyway**, and the result opens right away because I warmed the cache before the talk.

---

### Stage 2 — Evidence First, 28 × 19 Matrix & 3D AlphaFold `(0:45 – 1:45)`

**Action:**

1. Point from top to bottom on the header strip: **Domain** → **Warning** → **Evidence**.
2. Turn on two overlay checkboxes: **`Measured ΔPSI`** and **`ClinVar variants`**.
3. Scroll slightly to the matrix → click cell **`L5D`** (row **`5 L`**, column **`D`**) to open the detail card on the right.
4. Switch the view toggle: **`Probability P(ΔPSI ≥ 1)`** → **`Seed spread`** → back to **`Probability P(ΔPSI ≥ 1)`**.
5. Scroll to **Predicted structure** → click **Show the predicted structure** → drag to rotate the 3D model → click **`Colour by pLDDT`**.

**Spoken line:**
This result page follows one strict rule: **"evidence comes before numbers."** First you see the domain status, then a clear **Warning** stating *this tile was in the training set, so these scores are not out-of-sample*, and only then the evidence label and the 28 × 19 matrix.

Beside the matrix is the **Footprint** column, averaging all 19 changes at each spot so sensitive positions stand out immediately. When I turn on **`Measured ΔPSI`** and **`ClinVar variants`** (this tile has 3 ClinVar VUS variants — labeled clearly as training reference and not a diagnosis) and click **`L5D`**, the side card shows the probability, raw score, rank, and matches the **+1.73** measured value from Slide 8.

Users can also switch to **Seed spread** to see how much the 3 LoRA-D seeds disagree — clearly noted as seed spread, not a confidence interval.

Right below the matrix is a **local 3D AlphaFold viewer** (`AF-A6NMZ7-F1`, loaded from local disk without sending data online). It zooms straight onto the 28 residues of tile 28 and colors them using the **exact same Footprint scale** as the matrix. Spinning it shows the 3D shape of the degron region. Switching to **Colour by pLDDT** reminds users that regions below 70 are unreliable, preventing over-reading.

---

### Stage 3 — Saved Snapshot & Comparing Two Models `(1:45 – 2:25)`

**Action:**

1. Scroll back up → click **Save to project** → choose **`Demo bảo vệ 15/12`** → click **Save**.
2. On the **Saved analysis** page, point to the blue *"Saved snapshot"* banner and the 5 tabs.
3. Click the **`Other model`** tab → click **Compare with another model** *(against `m3-ext4.0-platt-v1`, runs almost instantly; or open the saved comparison link)*.
4. Scroll briefly past **Spearman ρ / top-10% Jaccard**, the **scatter plot**, the **difference heatmap (`B − A`)**, and the **Largest disagreements** table.

**Spoken line:**
Quick previews do not clutter the database. Only when a user clicks **Save to project** does the app store an **unchanging snapshot** — locking the exact model version, domain gate, and annotations from today so reopening it later never recomputes different numbers.

On this saved page, besides comparing against uploaded lab CSV/TSV files or viewing candidates, I can show Slide 14 live using the **`Other model`** tab: comparing **LoRA-D** directly with **calibrated Ridge (`m3-ext4.0-platt-v1`)**. Because Ridge takes only about 20 milliseconds, the comparison appears right away. It displays a scatter plot, a difference heatmap, rank agreement (Spearman), and the largest disagreements — with a clear note that this is **descriptive only**, showing where they agree or differ without saying which model is right.

---

### Stage 4 — Whole-Protein Durable Job: `PTEN` `(2:25 – 2:55)`

**Action:**

1. In the top breadcrumb, click **`Demo bảo vệ 15/12`**.
2. Open the **`Jobs`** tab → open the finished **`PTEN` (`P60484`)** job (run with calibrated Ridge).
3. Point to **Protein coverage**, then scroll to **Footprint along the protein**.

**Spoken line:**
That covers one 28-residue tile — now, what about a full protein with hundreds of residues? The app runs it as a **durable background job** on a separate worker reading from a PostgreSQL queue. Even if you close the browser or restart the container, the job keeps its progress.

Here is a full scan of **`PTEN`** (403 residues, 17 windows of 28 residues moving by 23; the last tail 397–403 is shorter than one full window), completed in about 4 seconds using calibrated Ridge. The key safety feature is its **`Partial`** status: **15 in-domain windows** succeeded, while **2 out-of-domain windows were automatically refused by the domain gate** and drawn as **dashed gray boxes** on the two-lane Footprint chart. The 5 overlapping residues stay separate across the two lanes and are never averaged, and clicking any window opens its full 28 × 19 matrix.

---

### Stage 5 — Quick Transparency Wrap-Up *(2:55 – 3:10, if time allows)*

**Action:**

1. Click **Model & evidence** in the top navigation → briefly show **Weights SHA-256** and the **DOME summary**.
2. Switch back to the slides → **Slide 16 — Conclusions**.

**Spoken line:**
Finally, every score can be traced on the **Model & evidence** page through a **DOME model card**, weight **SHA-256** hashes, calibration details, and known limits. Results can also be exported to CSV or printable HTML/PDF reports with full source details, and the interface supports both Vietnamese and English as well as light and dark themes.

Now let me return to **Slide 16** to conclude my presentation.

---

### Pre-Defense Checklist

1. **Start the local Docker stack:** `make -C system/app docker-up`, verify all 4 containers are healthy (`docker ps`), app at `http://127.0.0.1:8080`.
2. **Load demo data & warm the cache** *(re-run after every `api` container restart)*:

   ```bash
   cd system/demo-video && DEMO_EMAIL=<email> DEMO_PASSWORD=<password> node live-check.mjs prepare
   ```

   *(Pass `DEMO_LANG=en` when testing with `node live-check.mjs walk` in English.)*
3. **Quick check of the 2 visual highlights before the session:**

   - Open `A6NMZ7` tile 28 → click **Show the predicted structure** to make sure WebGL/3Dmol renders smoothly on the projector.
   - Click **Compare with another model** (`m3-ext4.0-platt-v1`) once on the saved analysis so a ready comparison link exists if needed.
4. **Stage browser window:** ~1440 × 900, **Light** theme, chosen language (**EN** or **VI**), already signed in, no extra tabs, and click **Skip the guide** once so the onboarding card does not cover the input page.
5. **Golden rule on stage:** **Never** score an uncached tile or run a whole-protein job with LoRA-D live (~52 s per cold tile). If the cache is lost, skip *Predict* in Stage 1 and open the already-saved `A6NMZ7` tile 28 analysis inside **`Demo bảo vệ 15/12`**.

### Quick Answers to On-Screen Questions

- **The screen says "about 53.8 s per tile", while the slide says 39.1 s?** The screen shows live timing measured on this exact computer; 39.1 s is the benchmark recorded in the thesis report. Both show LoRA-D is two orders of magnitude slower than Ridge, which is why long protein jobs use Ridge.
- **"Unscorable windows: none", yet PTEN has 2 refused windows?** "Unscorable windows" only counts windows with non-standard amino-acid letters. The 2 refused windows were stopped by the **domain gate** because they sit outside the training domain, shown as dashed boxes in the Footprint chart.
- **Why does a training tile show a warning?** So users do not mistake a good score on a training peptide for out-of-sample accuracy. The core design rule is always showing evidence limits before numbers.
- **Is the web app deployed online yet?** No — it runs on a local Docker stack. The public setup (accounts, roles, quotas, admin console) is built and tested locally, but not deployed to a public server yet.
