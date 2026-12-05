# Test Plan

**Kế hoạch kiểm thử v0.2 (29/10/2026), bổ sung ca v0.3 trong 18–29/11/2026.** Phạm vi gồm UC-01…19, FR-01…89 và NFR-01…26 trong [srs.md](srs.md). Các ca tài khoản và phân quyền ở §6.3 áp dụng cho chế độ `accounts`, bao gồm cấu hình local chuẩn và profile `public`. Stack Docker local dùng schema `0013`. Chế độ `local` dành cho dev/test. Kiểm cấu hình `public` trên máy local đã chạy ngày 30/11. Triển khai công khai D11 vẫn tạm hoãn. Các biên bản có ngày ghi ca đã chạy, ca bỏ qua và giới hạn từng lượt. FR-20, kiểm share-token cũ và nghiệm thu host bên ngoài nằm ngoài kế hoạch nghiệm thu hiện tại. [Nghiệm thu 02/12](app/acceptance-system-2026-12-02.md) · [Kiểm tay 05/12](app/manual-checks-2026-12-05.md)

## 1. Functions under test

Single-tile predictions/ranking/export; protein and annotation lookup; domain and provenance; persistent projects/history; peptide/protein jobs; CSV/TSV import and assay-aware comparison. Reference ETL, migrations, worker, API and React screens are included. Scientific model evaluation remains separate in the thesis experiments; a passing software test does not establish biological or clinical validity.

## 2. Approach

| Group | Approach |
|---|---|
| UT / PB | Deterministic examples and generated invariants: cells, coordinates, calibrators, input and ranking |
| RG | Independent feature reconstruction and back-to-back agreement against frozen runner artefacts |
| API | Schema validation plus operation-specific behaviour; planned operations tested only after implementation |
| ETL | Hash/licence gate, idempotence, mapping and immutable reference-version support |
| E2E | Browser main/error flows for UC-01…10, including close/reopen |
| DOM / ANN | Gate estimator boundaries and annotation mapping/provenance |
| BATCH / IMP / HIST | Durable-job, import/comparison and project-history integration cases |
| NF / SEC / A11Y / DEP | Local responsiveness/resources, payload safety, accessible workflows and clean local installation |

The CLI's independent feature path and frozen verification artefacts remain useful numerical evidence. They share label definitions and weights, so numerical agreement does not certify scientific correctness.

## 3. Pass/fail and suspension

Numerical limits: <1e-9 for JSON, <5e-9 for ten-digit CSV. Same frozen inputs/configuration give identical score arrays; new IDs/timestamps may differ. Functional assertions include persisted state, counts, exclusions, warnings and exact error codes. Skipped/not-run cases are not passes.

Record actual OS/CPU/RAM, Python/Node/database/browser versions, reference/model hashes, job/import sizes and date. Proposed p95 targets require at least 200 single-tile/list requests and 20 browser render runs; report batch duration/progress delay/peak memory separately. No cloud-host criterion applies.

Stop downstream scoring tests on RG, reference-integrity or mapping failure. Restart after fixing/rebuilding a disposable test database. Never reset a real project workspace to rerun tests. Job restart/cancel tests use isolated data and simulate worker interruption deliberately.

## 4. Local environments

| ID | Purpose |
|---|---|
| E-DEV | Actual development computer; baseline SQLite unit/API tests and local browser |
| E-LOCAL | One local React/FastAPI/worker/PostgreSQL instance with workspace files; required integration/acceptance configuration |
| E-CLEAN | Clean local checkout, documented preparation/install, isolated database and file root |
| E-BROWSER | Chromium plus Firefox/WebKit; desktop primary, 360 px responsive table fallback |

Containers may reproduce E-LOCAL on the same computer. They are not a separate hosted product. No VPS/free-tier/HTTPS deployment test is required.

## 5. Baseline and retained cases

These IDs retain their function; listed expectations are targets, not fresh results.

| ID | Requirements | Expected outcome |
|---|---|---|
| UT-01, UT-02 | FR-04 | Independent 180-feature vectors and boundary zero-padding match known values |
| UT-03 | FR-05 | Calibrator output matches frozen reference |
| UT-04 | FR-08 | Permutation 1…532, deterministic ties, top-10% count 54 |
| UT-05 | FR-16 | Full 28-residue windows at step 23, correct n/start/end, no padded windows |
| UT-07 | FR-01 | Case/outer whitespace normalised; invalid internal characters rejected |
| UT-08 | FR-12 | Nine-column CSV and provenance, stable numeric formatting |
| UT-09 | FR-22, NFR-06 | Wrong model hash prevents readiness/scoring |
| PB-01 | FR-01, FR-04 | Valid tile gives 532 finite cells, probabilities in [0,1] |
| PB-02 | FR-03 | Invalid input yields a coded error and no scored item |
| PB-03 | NFR-05 | Same input/configuration → identical scores, ignoring request IDs/times |
| PB-04, PB-05 | FR-08, FR-05 | Stable ranks and monotone Platt calibration |
| RG-01 | FR-04, FR-05, NFR-04 | Service matches independent runner on frozen verification data |
| RG-02 | FR-12, NFR-04 | Exported score values meet the CSV tolerance |
| RG-03, RG-04 | NFR-06, FR-04 | Packaged hash and UniProt-to-tile scoring agree with frozen sources |
| API-01, API-02 | FR-01, FR-02, FR-14 | Sequence and accession/tile paths return 532 cells and provenance |
| API-10…API-19 | FR-03, FR-09, FR-10 | Malformed bodies/fields/length/alphabet/accession/index/model/domain fail explicitly; target gate tested in DOM-01 |
| API-20, API-21 | FR-15, FR-16 | Search and tile list are bounded, mapped and correctly positioned |
| API-22, API-23 | FR-17, FR-18 | Reference observations and ClinVar remain separate from predictions |
| API-24, API-25 | FR-19, FR-21, FR-22 | Model/source cards retain evidence, licences and excluded-source reasons |
| API-26, API-27 | NFR-07 | Body/concurrency/rate limits are endpoint-specific and explicit |
| API-30, API-31 | FR-12, FR-13 | CSV/JSON exports contain all scores/provenance |
| ETL-01, ETL-02 | Data requirements | Pinned hashes verified; second identical reference load changes zero rows |
| ETL-03 | NFR-13 | Blocked reference sources cannot enter served/model tables; project imports stay separate |
| ETL-04, ETL-05 | FR-16, FR-09 | Coordinate/WT agreement and correct gate estimator/source; mismatches reported |
| E2E-01…E2E-04 | UC-01…04 | Predict, rank/filter, export, search/select tile with main and invalid-input flows |
| E2E-05 | FR-17 | Training overlay labelled as training; imported layer labels dataset/revision |
| E2E-06 | FR-18, NFR-14 | ClinVar attribution/review/version/disclaimer beside annotations |
| E2E-07 | FR-19, FR-21 | Model, data and excluded-source information visible |
| E2E-08, E2E-09 | FR-03, FR-10 | Invalid input and warned out-of-domain override handled correctly |
| E2E-10 | FR-23 | Failed export leaves result available for retry |
| E2E-12 | FR-05, FR-11, FR-14 | Event/domain/evidence warnings visible before results and in exports |

UT-06's old direct screen-PSI threshold expectation is superseded by DOM-01. UT-10, API-40…44 and the former SEC-04 token case are legacy share tests, not v0.2 acceptance. No historic test ID is reused for a different feature. **E2E-11 (22 Nov 2026)** stays on the same feature, FR-20: it now asserts the *absence* of the share-link offer in the interface and that a legacy `/shared/:runId` link created through `POST /v1/runs` still opens (`frontend/tests/flows.test.tsx`, `frontend/e2e/flows.spec.ts`, `frontend/e2e/real.spec.ts`).

## 6. New first-release cases — all pending

| ID | Requirements / UC | Scenario and expected result |
|---|---|---|
| DOM-01 | FR-09…11, UC-01/08 | Boundary fixtures for frozen R3 measured/predicted gates, unknown/unreliable/borderline and override; screen estimator is not compared directly with intrinsic 4.0; snapshot includes gate provenance |
| ANN-01 | FR-18, FR-35, FR-34 | Exact ClinVar/UniProt/GPS mapping; release/WT mismatch, ambiguous mapping, unavailable source and genuine no-match remain distinct; attribution/version/conflicts preserved in saved/exported results |
| ANN-02 | FR-65 | A UniProt feature source that may not be redistributed stops the run before a feature row is written; the layer is optional, and an instance without it refuses the overlay instead of showing an empty one |
| ANN-03 | FR-65 | Feature coordinates are the release's own, mapped into the tile and clipped only for display; a feature straddling two tiles appears in both; a protein whose sequence changed between the releases loads nothing and reports "not comparable", distinct from a tile with no feature; only the declared kinds are loaded; a repeat load changes nothing |
| ANN-04 | FR-66 | The UniProt attribution and both releases appear beside the toggle while the layer is on, in the response, in the saved analysis and in the CSV/JSON export, including when the state is "not comparable"; activating a newer feature release leaves a saved analysis and its export byte-identical |
| BATCH-01 | FR-24, FR-36 | Empty, valid, duplicate-ID, mixed-invalid and oversized lists/FASTA; preview counts correct, limits reject explicitly, input IDs remain traceable |
| BATCH-02 | FR-04, FR-27 | Every successful batch tile matches single-tile scoring; updating current weights/sources during execution does not change pinned job configuration |
| BATCH-03 | FR-10, FR-26 | Valid, refused and invalid items coexist; terminal state/counts match outcomes; successful results survive item failure and cancellation |
| BATCH-04 | FR-16, FR-25 | Protein lengths 27/28/50/51, termini, overlapping coordinates and non-standard residues; manifest exposes uncovered intervals and distinct tile contexts; no padding/averaging |
| BATCH-05 | FR-26, NFR-19 | Interrupt/restart worker while running, repeat cancellation, cancel then delete project; recover leases with no duplicate completed run or late write to deleted project |
| BATCH-06 | FR-34 | Multi-page job export contains all inputs, tile mapping, successes/refusals/failures and pinned provenance; totals reconcile |
| IMP-01 | FR-28, FR-36, NFR-08 | CSV/TSV schema, missing/nonfinite values, WT/coordinate errors, size/count limits, path/formula text; validation safe, row-specific, no execution |
| IMP-02 | FR-28, NFR-10/13 | Blocking errors prevent commit; warnings acknowledged; expired preview explicit; committed revision immutable; no change to reference tables/weights |
| IMP-03 | FR-17, FR-29 | Match exact WT/position/mutant and supplied mapping; retain missing/unmatched rows, conflicting duplicates and replicates; no silent zero fill/averaging |
| IMP-04 | FR-30, FR-34 | Compatible GPS ΔPSI residuals/MAE/Spearman verified on hand-calculated fixtures; report n/aggregation; constant/insufficient pairs and other endpoints show no misleading metric; export units and dataset revision |
| HIST-01 | FR-31, NFR-09 | Create/rename/list project; unsaved preview absent from storage/logs; explicit save/submit/commit present in local project |
| HIST-02 | FR-14, FR-22, FR-27, FR-32, NFR-10 | Save then restart browser/API/worker; reopen exact snapshots; update active model/ClinVar and confirm old run unchanged; rerun creates new linked entry |
| HIST-03 | FR-33, NFR-10 | Dependency summary before delete, cancellation/dependent comparison and file cleanup, failed cleanup retry; reference/model data and other projects unaffected |

### 6.1 System completion cases — plan-system.md wave 1 (added 18 Nov 2026)

| ID | plan-system | Scenario and expected result | Where |
|---|---|---|---|
| MSEL-01 | 1.1 | `GET /v1/models` reports `serving`, `not_serving_reason`, `expected_tile_seconds` (null before a measurement, then the in-process mean; fallback: median of recent job items) | `tests/test_api.py::test_msel01_*`, `tests/test_jobs.py::test_batch08_*` |
| MSEL-02 | 1.1 | Choosing a model on New analysis puts only its id in `?model=`, asks before a slow model (≈ N tiles × M s), and the provenance names it; "Run with another model" scores again as a new prediction | `frontend/tests/model-select.test.tsx`, `frontend/e2e/flows.spec.ts` (MSEL-02 mock) |
| MSEL-03 | 1.1 | A model that does not serve (candidate, retired, missing weights) is listed with its reason and cannot be chosen | `tests/test_api.py::test_api16_models`, `frontend/tests/model-select.test.tsx` |
| MSEL-04 | 1.1 | Real backend: one tile scored with both models from the UI without editing `.env`; the saved snapshot pins the chosen model | `frontend/e2e/real.spec.ts` (Docker, both defaults) |
| CACHE-01 | 1.2 | A cache hit is bit-identical to a fresh computation (NFR-05); domain/warnings are recomputed, never cached | `tests/test_cache.py` |
| CACHE-02 | 1.2 | Another sequence, model id, weights hash, calibrator or code version is a miss | `tests/test_cache.py` |
| CACHE-03 | 1.2 | Cache statistics in the log are counts only: no sequence, no key | `tests/test_cache.py` |
| CACHE-04 | 1.2 | Default mode is memory; nothing is written to disk unless `DF_PREDICTION_CACHE=disk` | `tests/test_cache.py` |
| UNC-01 | 1.3 | Served `score_seed_sd` equals `np.std(ddof=0)` of the parity fixture's per-seed arrays exactly; min/max too | `tests/test_seed_spread.py` (realdata) |
| UNC-02 | 1.3 | The npz model returns null spread and the UI offers no Seed spread view | `tests/test_seed_spread.py`, `frontend/tests/seed-spread.test.tsx` |
| UNC-03 | 1.3 | The spread is in the API result, saved snapshot, `analysis_cell`, share-link rebuild and CSV export after the nine FR-12 columns | `tests/test_seed_spread.py` |
| UNC-04 | 1.3 | axe in both themes on the Seed spread view; the limitation label precedes the numbers | `frontend/e2e/flows.spec.ts` |
| BATCH-08 | 1.7 | `eta_seconds` = mean measured time of the last finished items × open items; null below 3 measured items and once terminal; refused items have no duration | `tests/test_jobs.py::test_batch08_*`, `frontend/tests/job-eta.test.tsx` |
| BATCH-09 | 1.7 | The browser notification is opt-in (permission asked only on the user's tick), shown once at the terminal state, text without sequence or input id | `frontend/tests/job-eta.test.tsx` |
| DOM-02 | 1.5 | A typed sequence equal to a training tile is warned `TRAINING_PEPTIDE` with each model, from that model's own training set | `tests/test_lora.py::test_training_peptide_warned_*`, `tests/test_api.py::test_api18_*` |
| DOM-03 | 1.6 | Gate policy option A + B (decision of 22 Nov 2026): inside the training domain the warning list is identical with and without the per-model caveat; each of the six out-of-domain statuses appends `TRANSFER_WEAK_OUTSIDE_DOMAIN` last; without the flag no status produces it, and the caveat list holds model ids, not kinds. No score, rank or gate decision changes | `tests/test_unit.py::test_dom03_*` (9 cases) |
| SUG-01 | 2.6 | Candidates are reproducible for the same inputs and ordered by number of reasons, then probability, rank, position | `tests/test_suggestions.py` |
| SUG-02 | 2.6 | Every candidate has at least one reason with its number (models disagree \|ΔP\| ≥ 0.2; top 10 % with seed SD ≥ 75th percentile; ClinVar variant of the snapshot); label before the list; CSV export | `tests/test_suggestions.py`, `frontend/tests/candidates.test.tsx`, `frontend/e2e/workspace.spec.ts` (CMP mock + axe) |
| SUG-03 | 2.6 | A tile scored outside the domain (override) gives no candidate unless `include_out_of_domain` | `tests/test_suggestions.py` |
| BATCH-10 | 3.3 | Several proteins in one job: residue limit on the total (413), duplicate ids refused, an unresolvable protein is one refused item and the others are scored, manifest has the protein of every row, footprint per protein | `tests/test_jobs.py::test_batch10_*`, `frontend/tests/multi-protein.test.tsx` |
| BATCH-11 | 4.5 | Small jobs are claimed first, at most 2 running items per job, 3 concurrent workers never process an item twice (one analysis per item, attempts 1), cancellation with several workers | `tests/test_jobs.py::test_batch11_*` |
| CLI-01 | 3.4 | CLI output equals the API (< 1e-9) through `--api` and `--offline` | `tests/test_cli.py` |
| CLI-02 | 3.4 | The CLI log (stderr) has counts and ids, never a sequence | `tests/test_cli.py` |
| CLI-03 | 3.4 | `docs/notebooks/degron-footprint-client.ipynb` runs from start to end against a live app | `tests/test_cli.py` |
| OPS-04 | 4.2 | Admin status follows the workers (heartbeat; stopped and silent workers are not alive) and the queue | `tests/test_admin.py` |
| OPS-05 | 4.2 | Admin status has no sequence, input id or imported value | `tests/test_admin.py` |
| OPS-06 | 4.2 | Clients outside `DF_ADMIN_ALLOWED_NETWORKS` get 403 `LOCAL_ONLY` | `tests/test_admin.py`, `frontend/tests/admin.test.tsx` |
| UX-01 | 4.6 | Image regression of the main screens: 6 screens × light/dark × 1440/360 px on Chromium against stored baselines, with a mock API so the pixels are stable. A baseline is replaced only on purpose, in the same change that altered the screen, and the change says why | `frontend/e2e/visual.spec.ts` (+ `visual.spec.ts-snapshots/`, 24 images) |
| UX-02 | 4.6 | Manual accessibility pass **by a person** on UC-01…10: keyboard only (K1–K12), a screen reader (S1–S6, NVDA or Orca) and non-colour cues (C1–C4), each row filled with the result, the person and the date. Repeated after a layout change | `system/app/a11y-manual-<date>.md` |
| UX-03 | 5.1 | Glossary popovers open/close with the keyboard, are described by their button, keep the focus | `frontend/tests/glossary.test.tsx`, `frontend/e2e/workspace.spec.ts` (UX-04 first visit) |
| UX-04 | 5.1 | The 4-step guide shows on the first visit only, is skippable, remembered by one flag; axe | `frontend/tests/glossary.test.tsx`, `frontend/e2e/workspace.spec.ts` |
| UX-10 | 5.4 | Presentation mode (Alt+Shift+P) keeps the domain banner, warnings and evidence label, hides secondary tables, enlarges the matrix; axe | `frontend/tests/presentation.test.tsx`, `frontend/e2e/flows.spec.ts` |
| CMP-06 | 4.4 | The agreement series has one point per saved comparison in time order with n, MAE, Spearman equal to the stored comparison; a clearly worse point is flagged with the caveat | `tests/test_agreement.py`, `frontend/tests/agreement.test.tsx` |
| CMP-07 | 4.4 | A flag triggers nothing: same default model, no new analysis or job, no action button | `tests/test_agreement.py`, `frontend/tests/agreement.test.tsx` |
| UX-05 | 5.2 | Single-key shortcuts (v, t, /, ?) do nothing while typing, and can be turned off in the shortcut list (WCAG 2.1.4) | `frontend/tests/shortcuts.test.tsx` |
| UX-06 | 5.2 | Ranking filter, sort and pins are remembered per saved analysis or reference tile; localStorage holds ids and options only, never a sequence; typed previews are not remembered | `frontend/tests/shortcuts.test.tsx` |
| UX-11 | 7.4 | Each fixed interface problem has before/after evidence: the cell inspector pins to the same shortlist as the ranking table, and a cell picked on the matrix no longer scrolls the page to its ranking row (a row picked in the table still does) | `frontend/tests/flows.test.tsx` (UX-11), `system/app/docs/ui-review-2026-11-22/` (before) and `.../after/` |
| UX-12 | 7.4 | axe reports no serious or critical violation on the screens of the review scope, in both themes, after each fix round | `frontend/e2e/visual.spec.ts`, `frontend/e2e/workspace.spec.ts` (A11Y-01), `system/app/docs/ui-review-2026-11-22/axe.json` |
| UX-13 | 7.4 | The interface never shows the stored ASCII form of a scientific label: `P(ΔPSI ≥ 1)` and "out-of-fold" on screen, while exports, snapshots and provenance files keep the stored `P(DeltaPSI >= 1.0)` and `OOF` strings unchanged | `frontend/tests/flows.test.tsx`, `frontend/tests/components.test.tsx` (CSV assertion keeps the stored form) |
| PERF-01/02 | 1.4 | One LoRA-D tile timed per configuration (batch, threads, merged LoRA) on the parity fixture; every configuration within 1e-5 of the fixture | `tests/measure_lora_speed.py` → `tests/results/lora-speed.json` |
| CMP-01 | 2.2 | Spearman/Pearson of raw scores, Spearman of probabilities, mean absolute differences, top-10 % overlap and Jaccard equal numpy; disagreements sorted by \|ΔP\|, reproducible | `tests/test_model_compare.py` |
| CMP-02 | 2.2 | Two analyses of different sequences, the same analysis twice, missing or extra fields are refused (422); unknown ids 404 | `tests/test_model_compare.py`, `frontend/tests/model-comparison.test.tsx` |
| CMP-03 | 2.2 | Saved comparison reopens identically; CSV/JSON export carries both analyses' ids, weights hashes, calibrators and evidence labels; deleting an analysis lists and then removes its comparisons | `tests/test_model_compare.py`, `frontend/e2e/real.spec.ts` (CMP real), `frontend/e2e/workspace.spec.ts` (CMP mock + axe + 360 px) |
| VIZ-01 | 2.1 | `GET /v1/jobs/{id}/footprint`: every per-position value equals the mean of the 19 saved cells of that tile (< 1e-9) | `tests/test_jobs.py::test_viz01_viz02_*`, `frontend/tests/protein-footprint.test.tsx` |
| VIZ-02 | 2.1 | Overlapping windows stay separate: the 5 shared residues appear in both tiles with their own values; 409 for peptide or unfinished jobs; unscored tiles have no positions | `tests/test_jobs.py::test_viz*`, `frontend/tests/protein-footprint.test.tsx` (alternate lanes) |
| VIZ-03 | 2.1 | Job page after a whole-protein job: limitation label before the chart, 17 tiles for PTEN, table links open a tile; axe light and dark | `frontend/e2e/workspace.spec.ts` |
| VIZ-04 | 2.1 | 360 px: the footprint scrolls inside its box, no horizontal page scroll | `frontend/e2e/narrow.spec.ts` |
| VIZ-05 | 2.5 | The predicted model is coloured by this tile's footprint and by nothing else: every residue of the tile takes the colour of its own footprint value in protein coordinates (an off-by-one would colour the neighbour), the raw view uses the matrix's diverging scale and limit, residues outside the tile stay grey, and the pLDDT bands follow AlphaFold's own thresholds. On the API side a model is served **only** when it is a full-length entry whose sequence is byte-for-byte the served one; a model of another sequence, a partial model, a protein predicted in fragments, a protein AlphaFold does not hold, a protein not prepared here and a deployment with no store each keep their own answer, and a manifest may not name a file outside the store | `tests/test_structures.py`, `frontend/tests/structure.test.tsx`, `frontend/e2e/real.spec.ts` (VIZ real) |
| VIZ-06 | 2.5 | Nothing leaves this computer unless it was asked for: `DF_ALPHAFOLD_FETCH` is off by default, no request is made while a structure request is answered (any outbound call fails the test), nothing at all is requested until the reader opens the viewer, and the fetch path sends one accession with a generic client name, refuses anything that is not an accession and refuses a model offered from another host. The page states that the model is a prediction and that below pLDDT 70 it is not reliable, before it is opened. The served CSP keeps `script-src 'self'` with no `unsafe-eval` and no `wasm-unsafe-eval`, and the viewer renders under it with no violation | `tests/test_structures.py`, `frontend/tests/structure.test.tsx`, `frontend/tests/security-headers.test.ts`, `frontend/e2e/real.spec.ts` (VIZ real) |
| UX-16 | 10.6 | The long explanations of the result page are folded behind the same "?" the glossary uses: the sentence is **not visible** by default, opens with Enter and closes with Escape returning the focus, and is still in the document. What must be read before the numbers is **not** folded — domain status, warnings, evidence label, the limit above the ranking, the ClinVar/UniProt attribution duties and the provenance block all stay visible. A banner badge is a word of its own: "Warning This tile…", never "WarningThis" | `frontend/tests/text-density.test.tsx` |
| UX-14 | 10.1 | Each box of the tile map carries the glyph its legend promises (● ▨ ◌ ○) and the glyph is `aria-hidden`, because the button's own name already states the status | `frontend/tests/components.test.tsx` |
| UX-15 | 10.3; 29 Nov 2026 | The cell card is a key–value list that names the substitution, the position in the tile and the residue in the protein, the probability, the raw score, the rank as a share of the tile, the mean of its own position, whether it is in the top 10 %, the measured ΔPSI, the seed spread (label before the number), ClinVar and UniProt. **Selecting** a cell looks up ClinVar, UniProt and the measured ΔPSI of the tile without switching a layer on or drawing anything; before a selection the card says "select the cell to look it up" rather than implying the residue carries nothing. The selected cell stays in the card while the pointer moves over another cell, which gets its own one-line summary | `frontend/tests/text-density.test.tsx`, `frontend/tests/components.test.tsx` |
| UX-07 | FR-70 | Every sentence the code passes to `t()`, `tr()`, `translate()` or `msg()` has a Vietnamese entry (source scan); no two tables translate one sentence differently; every `{placeholder}` survives translation; the language selector switches the interface and `lang`, stores only the language code; the analysis path (New analysis, tile picker, result, model card) shows the Vietnamese sentences and not the English ones | `frontend/tests/i18n.test.ts`, `frontend/tests/i18n-screens.test.tsx` |
| UX-08 | FR-70 | Every warning text the server can send (`WARNING_TEXT`, read from the backend source) has a Vietnamese text; domain messages are rebuilt in Vietnamese from status, PSI and gate; in Vietnamese the domain, warnings, evidence label and the top-k limit still come before the numbers (R-1); exports are unchanged | `frontend/tests/i18n.test.ts`, `frontend/tests/i18n-screens.test.tsx` |
| UX-09 | FR-70 | axe reports no violation on New analysis, tile picker, result and model card in Vietnamese | `frontend/tests/i18n-screens.test.tsx` |
| UX-17 | 29 Nov 2026 | Picking a substitution in the ranking table, the top-k list or the shortlist selects its matrix cell, switches the table view back to the matrix, brings the cell into view and moves the keyboard focus onto it | `frontend/tests/flows.test.tsx` |
| UX-18 | 29 Nov 2026 | Lower part of the result page: the shortlist above the top-k list in the left column, the full ranking in the right column; one column below 1024 px. The model card leaves `source_file`, `*_source_file` and `source_sha256` out of the metrics table and folds them behind "?" | `frontend/tests/flows.test.tsx`, `frontend/e2e/visual.spec.ts` |
| DOME-01 | FR-69 | `GET /v1/models/{id}` carries `dome` with the four groups; every item has a label and a value; weights hash, output, evidence and domain are the card's own values | `tests/test_dome.py` |
| DOME-02 | FR-69 | Both generations of metric keys are read: the ridge/npz card (`evidence`, `n_test_*`, `seeds`; its `p0_verdict_ridge` is a learning-curve verdict and is **not** shown as a baseline comparison) and the LoRA-D card (`evaluation`, `denominators`, `primary_endpoint`, `zero_baseline_note`, `limitations`); the negative baseline note is reported as recorded | `tests/test_dome.py` |
| DOME-03 | FR-69 | A field the record does not hold reads "not recorded" and is never guessed; a recorded zero is reported as 0 | `tests/test_dome.py` |
| DOME-04 | FR-69 | The model card page shows the four DOME groups with the values from the API and "not recorded" in words | `frontend/tests/flows.test.tsx` |
| PROP-01 | FR-01, NFR-08 | Any text given as a tile sequence is either accepted as exactly 28 standard amino acids — differing from the input only by case and outer whitespace — or refused 422 `INVALID_LENGTH`/`INVALID_CHARACTER`; normalising twice changes nothing (Hypothesis) | `tests/test_properties.py` |
| PROP-02 | FR-01, NFR-08 | A non-ASCII letter whose upper case is an ASCII amino acid (`ı`, `ſ`, `ß`, `ﬀ`, `ﬁ`, `ﬅ`, `ﬆ`, `ẖ`) is refused as `INVALID_CHARACTER`, never upper-cased into one (defect found by this case, 29 Nov 2026) | `tests/test_properties.py` |
| PROP-03 | FR-01 | Mixed case and surrounding spaces, tabs and newlines give the same tile; a control character inside the sequence is refused | `tests/test_properties.py` |
| PROP-04 | FR-01, NFR-08 | `POST /v1/predict` answers any generated sequence — arbitrary text, an embedded NUL, a non-ASCII letter — with 200 or a coded 422, never 5xx, and does not echo the input | `tests/test_properties.py` |
| PROP-05 | FR-25, BATCH-10 | A typed whole protein with whitespace anywhere and either case gives exactly `n_tiles(len)` tiles at the expected 1-based bounds; a non-ASCII letter is refused instead of shifting later tiles | `tests/test_properties.py` |
| PROP-06 | FR-28, IMP-01 | An imported row whose `wt_sequence`, `wt_aa` or `mut_aa` holds a non-ASCII letter is rejected, never mapped as an amino acid | `tests/test_properties.py` |
| ANN-05 | 10.5 | A feature that covers all 28 residues is named under the matrix instead of drawn as a band, and is left out of the per-cell description; a tile whose features all span it shows the summary, no track, and stays `available` rather than `no_match`; a mixed tile shows bands for the positional features and the summary for the rest | `frontend/tests/uniprot-features.test.tsx`, `frontend/e2e/real.spec.ts` (ANN real) |
| HIST-04 | 10.2 | A project can be created inside the save dialog: the new project is selected so the save continues without leaving, and an empty or over-long name is refused there without calling the API | `frontend/tests/workspace-screens.test.tsx` |
| HIST-05 | 10.4 | `GET /v1/projects` filters by name and orders by `updated`, `name` or `analyses` **in the database**, so a project outside the fetched page is findable; the text is matched literally (`%` and `_` are characters); `total` counts the matches; a bad `sort`, an over-long `q` or a control character is refused with 422 | `tests/test_workspace_api.py`, `frontend/tests/workspace-screens.test.tsx` |
| NF-08 | NFR-12 | The browser × width matrix: every main screen opens and shows its heading on Chromium, Firefox and WebKit, and at 360 px the table view comes first with no horizontal page scroll and 44 px targets | `frontend/e2e/matrix.spec.ts`, `frontend/e2e/narrow.spec.ts` |
| COV-01 | NFR-17 | The dated test report of a work package records the number of cases that ran and the backend line coverage; ≥ 85 % is a proposed target and is **not** a substitute for the acceptance cases | `make test` (coverage term-missing), `system/app/acceptance-system-<date>.json` |
| GOLD-01…04 | H-6 | Scientific golden samples gathered in one small file: a tile of the answering model's training set is named as such and one outside it is not; an out-of-domain tile is refused with no cells and the refusal names the action, an override is scored but marked unsupported, an unreliable measurement always warns, and a predicted status says so and reports no measured PSI; the matrix holds exactly 28 × 19 non-wild-type cells that agree with the tile sequence; every scored result carries its domain, event, evidence label, weights hash and scope disclaimer, and the stored event definition keeps its own spelling | `tests/test_golden_sample.py` |
| DATA-06 | 3.6 | Export a project holding an analysis, a job, a committed dataset with its file and both kinds of comparison, then import it on a **clean database and workspace**: every cell value and the provenance fields match the exported ones, the new project has a different id, the dataset file arrives with its committed hash, and no weights file is in the archive. A staged dataset does not travel. In the interface: the exported file is named after the project **id**, never its name (NFR-09), and the round trip works in a real browser | `tests/test_package.py`, `frontend/tests/package.test.tsx`, `frontend/e2e/workspace.spec.ts` (DATA-06 round trip) |
| DATA-07 | 3.6 | Nine damaged packages are each refused with `INVALID_PACKAGE` and create nothing: not a zip, no manifest, a changed entry, a missing entry, a renamed entry, an entry the reader does not accept, an entry name that escapes, an empty entry list, another format version. The interface shows the server's reason and keeps the dialog open | `tests/test_package.py`, `frontend/tests/package.test.tsx` |
| DATA-08 | 3.6 | A package written on another database schema is refused with a message naming **both** revisions, and the manifest records the schema revision and the code version that wrote it | `tests/test_package.py` |
| DATA-04 | 3.2 | Saving an analysis, then loading **and activating** a newer ClinVar file: the stored overlay, the CSV export and the HTML report of that analysis are unchanged and still carry the old file date, while a new request for the same tile sees the new file. A variant that only the newer file holds never appears in the analysis saved before it. The same across a restart, read by a second client on the same database | `tests/test_clinvar_snapshots.py`, `frontend/tests/clinvar-snapshots.test.tsx` |
| DATA-05 | 3.2 | The reported difference between two snapshots equals counting the rows directly (added, removed, reclassified), the sample names each changed variant and gives **both** classifications for a reclassification, and a snapshot that is loaded but not active never answers a request | `tests/test_clinvar_snapshots.py`, `frontend/tests/clinvar-snapshots.test.tsx` |
| DATA-01 | 3.1 | A prepared score set maps onto the tiles of the loaded reference: the tile sequence is the reference's own, the within-tile position agrees with `wt_aa`, a position in the five-residue overlap appears in **both** tiles with its own position and is never merged, a variant the reference contradicts is reported rather than guessed at, only a single missense substitution is read (synonymous, stop, multi-variant and nucleotide forms are counted by reason), and a row without a score keeps a reason and is never read as 0. One case runs on the **real** prepared files: 4112 single missense of 4409 declared | `tests/test_mavedb.py`, `frontend/tests/mavedb.test.tsx` |
| DATA-02 | 3.1 | With fetching off, a URN that is not prepared on this computer is refused with the setting named and **no network call is made** (any call fails the test); a URL, a path, a bare id or another URN scheme is refused before anything is read, and nothing is staged | `tests/test_mavedb.py`, `frontend/tests/mavedb.test.tsx` |
| DATA-03 | 3.1 | A score set is staged with `compatibility: other` and still needs an explicit commit; a comparison against it matches the substitutions but gives **no** pooled MAE or Spearman and says why (FR-30) | `tests/test_mavedb.py`, `frontend/tests/mavedb.test.tsx` |
| TRACE-01…05 | H-3 | The requirement chain of the two documents holds: every FR/NFR names a test, every test id the SRS cites is defined in this plan, every requirement this plan cites exists, every use case a requirement names exists, and the header's ranges match what the SRS defines | `tests/test_traceability.py` |
| CMP-04 | 2.3 | Scatter points are exactly the matched pairs of the comparison table; each chart states n; Bland–Altman uses the sample SD; calibration bins against observed ΔPSI ≥ 1 | `frontend/tests/comparison-charts.test.tsx`, `frontend/e2e/workspace.spec.ts` (UC-09) |
| CMP-05 | 2.3 | An endpoint not comparable with GPS ΔPSI draws no chart and no calibration, and says why | `frontend/tests/comparison-charts.test.tsx` |
| RPT-01 | 3.5 | Report numbers (top 10 %, footprint) equal the stored snapshot; 560 matrix cells | `tests/test_report.py` |
| RPT-02 | 3.5 | Evidence, domain, warnings and disclaimers come before any number; model hash and source attribution present | `tests/test_report.py` |
| RPT-03 | 3.5 | No script, link, image, iframe, form or external URL; own CSP header and meta; text escaped; renders in the browser without CSP violations or other requests | `tests/test_report.py`, `frontend/e2e/real.spec.ts` (RPT real) |
| OPS-01 | 4.1 | Backup → delete database and project files → restore gives the same rows, file hashes and content checksums | `tests/test_backup.py` (SQLite), `tests/results/backup-roundtrip.json` (Docker) |
| OPS-02 | 4.1 | A changed byte, an edited or missing manifest, or another schema revision is refused before any change | `tests/test_backup.py` |
| OPS-03 | 4.1 | Nothing is overwritten without typing "restore" (or `--yes`); without a terminal the restore is refused | `tests/test_backup.py`, `tests/results/backup-roundtrip.json` |
| OPS-07 | 4.3 | Start-up logs one line `default model: <id> source=<registry|setting|fallback> kind=… weights_sha256=…`; `/healthz` reports the same | `tests/test_lora.py::test_start_up_logs_*`, `tests/test_api.py::test_api26_*` |

### 6.2 Regression cases from defects (added 23 Nov 2026)

| ID | Requirements | Scenario and expected result | Where |
|---|---|---|---|
| REG-01 | NFR-08; HIST-01, IMP-01, SEC-02 | Control characters in client-supplied text (NUL, BEL, ESC, DEL, VT, a lone surrogate) are refused 422 `INVALID_REQUEST` naming the field, before any statement reaches the database: project `name`/`description` on create and rename, dataset metadata, job input ids and a comparison `replicate_id`; an imported row carrying one is rejected `CONTROL_CHARACTER` and counted, and the preview stays non-committable. A line feed and a tab remain valid in the prose fields (`description`, `metadata.reference_description`, `metadata.rights_note`) and nowhere else. SQLite stores a NUL where PostgreSQL refuses it, so the case asserts the API's answer and that nothing was created, never the database's behaviour; it must hold on both backends (`make docker-test` is the PostgreSQL run) | `tests/test_workspace_api.py::test_hist01_control_characters_refused`, `::test_hist01_newlines_only_in_the_description`, `::test_control_characters_refused_in_the_other_text_fields`, `tests/test_import.py::test_imp01_control_characters_in_metadata_and_rows`, `tests/test_contract.py` (API-50) |

### 6.3 Accounts and access — `public` profile (added 29 Nov 2026)

Specified in phase D1 of [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) from the D-S1 decisions ([scope-change-2026-11-29.md](scope-change-2026-11-29.md)). Every backend case runs on SQLite and PostgreSQL 16 (`make docker-test`, both backends); the suites that existed before run again with `DF_AUTH_MODE=local` **and** `accounts`. The "Where" column names the planned file.

**Implemented in phase D3 (29 Nov 2026):** AUTH-01…10 and AUTH-12…14 in `tests/test_auth.py` (18 cases), except the administrator's one-time reset code of AUTH-09, which comes with the administration routes in D4. AUTH-15 came with the screens in D5. **D8–D10 (30 Nov 2026):** SEC-07 and PUB-01 above; AUTH-11 in `tests/test_auth.py` (2 cases: notice at 25 days, sign-in cancels, deletion at 30 with the FR-77 transfer/delete; unconfirmed addresses removed; administrators exempt). **Phase D4 (30 Nov 2026):** RBAC-01…12 in `tests/test_rbac.py` (14 cases; RBAC-01 walks every route of the application — 78 method/path pairs — for seven actors), and the administrator's reset code of AUTH-09 (RBAC-09). **Phase D5 (30 Nov 2026):** AUTH-15 and RBAC-13 in `frontend/tests/auth.test.tsx` (18 cases) and `frontend/e2e/auth.spec.ts` (4 cases on the mock API switched to the accounts mode: register → confirm → sign in → project → sign out with axe in both themes, the guest demo, the open-redirect check, 360 px), plus four UX-01 baselines of the sign-in screen. A case is verified only by a dated run in an acceptance record.

| ID | Requirements | Scenario and expected result | Where |
|---|---|---|---|
| AUTH-01 | FR-71, NFR-25 | With `DF_AUTH_MODE` unset or `local`: every pre-existing backend, browser-unit and mock-browser case passes unchanged; `/v1/auth/*` answers 404 except `GET /v1/auth/me`, which returns the local operator; no route asks for a session; the cookie `df_session` is never set | `tests/test_auth.py`, whole suite under both modes |
| AUTH-02 | FR-72 | Register → the account is `pending` and cannot sign in; the outbox holds one verification message whose link works once and not after expiry; a reused or forged link is refused; e-mail is stored lowercased; control characters in e-mail or display name are refused 422 (REG-01) | `tests/test_auth.py` |
| AUTH-03 | FR-72 | Registering an address that already exists gets the same status and body as a new one, and the existing account is not changed; at the account cap registration is refused with a stable code and nothing is created; the per-address rate limit refuses the excess | `tests/test_auth.py` |
| AUTH-04 | FR-73 | Stored hashes are Argon2id and verify; a password shorter than 12 characters or on the bundled list is refused; no network connection is opened during registration or sign-in | `tests/test_auth.py` |
| AUTH-05 | FR-74 | Sign-in sets `df_session` with `HttpOnly`, `SameSite=Lax`, `Path=/`, and `Secure` when the profile asks for it; the database holds only the token's hash; the plain token appears in no log | `tests/test_auth.py` |
| AUTH-06 | FR-74 | A session past its sliding or absolute limit is refused 401; signing out deletes the row and the old cookie is refused; locking an account ends its sessions | `tests/test_auth.py` |
| AUTH-07 | FR-75 | Five wrong passwords lock the account for 15 minutes, the right password then fails, and it works after the lock; the per-address and per-e-mail buckets refuse the excess; an unknown and a known address get the same status, body and comparable timing; every attempt is in the audit log | `tests/test_auth.py` |
| AUTH-08 | FR-76 | Changing the password needs the current one and ends every other session but the caller's | `tests/test_auth.py` |
| AUTH-09 | FR-76 | A reset request for an unknown and a known address gets the same answer; only the known one puts a message in the outbox; its link works once, expires, sets the new password and ends every session; the administrator's one-time code works once | `tests/test_auth.py` |
| AUTH-10 | FR-77 | Deleting an account needs the second confirmation; afterwards its sessions, tokens, invitations and memberships are gone; a project it owned with editors now belongs to the longest-standing active editor with its contents intact; a project with none is deleted with its files; other accounts' projects are untouched | `tests/test_auth.py` |
| AUTH-11 | FR-78 | With the clock moved: at 25 days the notice goes to the account and to the members of its projects; signing in cancels the deletion; at 30 days without sign-in the account is deleted as in AUTH-10 | `tests/test_auth.py` |
| AUTH-12 | FR-79 | Every message the application can send (verification, reset, invitation, notice) holds no canary sequence, observation, result or project name; the test run opens no network connection; the SMTP back end reads its settings only from the environment | `tests/test_auth.py` |
| AUTH-13 | FR-87, NFR-09 | After a scripted session of every audited action, the audit log and the application log hold no 28-residue amino-acid string (the UX-06 pattern), no canary observation, password, token or e-mail address, and each expected event is present once | `tests/test_auth.py` |
| AUTH-14 | FR-88 | A write — sign-in and sign-out included — with a foreign `Origin`, `Sec-Fetch-Site: cross-site` or a non-JSON body is refused in both modes; the cookie is not sent on a cross-site sub-request (`SameSite=Lax`) | `tests/test_auth.py`, `tests/test_security.py` |
| AUTH-15 | FR-89 | Sign-in, registration, verification, reset and account screens show errors in place with `aria-describedby` and focus; a 401 sends the reader to sign-in and back only to an internal path (an absolute or protocol-relative return path is dropped); every new sentence has a Vietnamese entry (UX-07); axe in both themes and the 360 px layout; registration → verification → sign-in → create a project → sign out on the mock API in both modes | `frontend/tests/auth.test.tsx`, `frontend/e2e/auth.spec.ts` |
| RBAC-01 | FR-80, NFR-25, NFR-26 | A matrix generated from `app.routes` × {guest, researcher A, researcher B, viewer, editor, owner, administrator} matches the access table of SRS §3 for every route and method; a route absent from the expectation table fails the test | `tests/test_rbac.py` |
| RBAC-02 | FR-81 | Every project-scoped and child route called by a non-member or a pending invitee returns 404 with the same body as a missing id | `tests/test_rbac.py` |
| RBAC-03 | FR-81 | `GET /v1/projects` of B — with and without `q` matching A's project name, every `sort` — contains none of A's projects, and its totals count only B's | `tests/test_rbac.py` |
| RBAC-04 | FR-81 | Viewer: every read 200, every write 403; editor: owner-only actions 403; the filtering is in the query (a statement-count or SQL-capture check shows no load-then-filter of another account's rows) | `tests/test_rbac.py` |
| RBAC-05 | FR-82 | Inviting an unknown and a known address gives the same answer; the invitee sees the invitation only after signing in and gets the project only after accepting; declining leaves nothing; role change and removal take effect on the next request | `tests/test_rbac.py` |
| RBAC-06 | FR-82 | The owner cannot leave or be removed; there is always exactly one owner; a member who leaves loses access (404) | `tests/test_rbac.py` |
| RBAC-07 | FR-83 | A job whose project is deleted, or whose submitting member is removed or reduced to viewer, before its items run writes no result and its items end cancelled; a transfer of ownership under FR-77 does not stop the job of a remaining editor | `tests/test_rbac.py`, `tests/test_jobs.py` |
| RBAC-08 | FR-84 | A guest scores each sample tile and reads its overlays; a typed sequence, another tile, another model, `override_domain`, protein search, export, save, a job and an import are refused; the guest bucket refuses the excess; nothing is written to the database | `tests/test_rbac.py` |
| RBAC-09 | FR-85 | The administrator lists accounts with counts and states and performs each action, each audited; a researcher gets 403 on every `/v1/admin*` route, a guest 401 | `tests/test_rbac.py` |
| RBAC-10 | FR-85 | The administrator gets 404 on every project-scoped route of another account, and no administration response contains a project name, sequence, observation or result | `tests/test_rbac.py` |
| RBAC-11 | FR-86 | At each quota boundary the next project, project import, job, job item count and dataset import are refused `QUOTA_EXCEEDED` with limit and usage and change nothing; a member's job counts against the owner | `tests/test_rbac.py` |
| RBAC-12 | FR-88 | Every `/v1/runs*` route returns 404 in `accounts` and keeps its existing behaviour in `local` | `tests/test_rbac.py` |
| RBAC-13 | FR-89 | The sidebar shows the user and sign-out only in `accounts`; controls a role cannot use are hidden, while the API matrix (RBAC-01) still refuses them; the members screen invites, changes a role and removes; a quota refusal is explained | `frontend/tests/auth.test.tsx`, `frontend/e2e/auth.spec.ts` |
| SEC-07 | NFR-26, CON-8 | Read from `compose.public.yml`, `deploy/Caddyfile` and `frontend/nginx.conf`: only Caddy publishes, only 80/443; the API and worker run with `DF_AUTH_MODE=accounts`, secure cookies, SMTP mail and no network lookups written literally; no password written into the file; the image has no PyTorch; Caddy refuses `/v1/admin*` before proxying, sends HSTS/Permissions-Policy/nosniff/no-referrer and keeps no access log; nginx takes the client address only from the Docker networks. On a clean local machine the profile runs, the HTTP site redirects to HTTPS, the headers are present, `/v1/admin*` is 403 at the edge and 200 through the loopback port for an administrator, and only 80/443 (+ 8080 on loopback) listen | `tests/test_deploy_config.py`, `app/tests/results/public-profile-local-2026-11-30.json` |
| PUB-01 | NFR-13 | In the accounts mode `GET /v1/sources` lists only sources whose redistribution flag is set **and** whose licence class is `open` or `attribution_required`; an `unknown` or `internal_only` source never appears (plan-system 8.4) | `tests/test_rbac.py::test_pub01_public_sources_need_a_redistributable_licence` |

## 7. Non-functional and local acceptance cases

| ID | Requirements | Expected outcome |
|---|---|---|
| NF-01, NF-02 | NFR-01, NFR-02 | Measured local p95 single-tile ≤300 ms and protein-list ≤200 ms, proposed targets; record actual values |
| NF-03 | NFR-18 | Peak API memory reported (proposed API-only 512 MB); DB/worker/browser measured separately |
| NF-04, NF-05 | NFR-07 | Bounded rate/concurrency/body/file/row handling; no silent truncation |
| NF-06 | NFR-03 | Single-tile click-to-render p95 ≤1.5 s, proposed; actual browser/host recorded |
| NF-07 | NFR-03/07/18 | Representative 100-peptide, bounded-protein and import jobs: duration, progress delay, paging, cancellation, disk growth and peak memory reported; UI remains usable |
| SEC-01 | NFR-09/19 | Canary sequence/observation absent from logs/URLs/telemetry; present in workspace only after explicit persistence |
| SEC-02 | NFR-08 | Unsafe text, paths, SQL/formula payloads cannot execute or escape workspace |
| SEC-03 | CON-8 | Services bind loopback; exact origin/content-type mutation checks and browser security headers |
| SEC-05 | NFR-08 | Dependency audit recorded; material unresolved findings reported |
| SEC-06 | NFR-09, CON-8 | The local configuration (`docker-compose.yml`) publishes nothing beyond 127.0.0.1: `web` on loopback, `api`/`worker`/`db` publish nothing, and there is no TLS proxy in that file (the former `vps` profile was removed on 30 Nov 2026 because it put the single-operator mode behind a public port). Added after the security review of 22 Nov 2026, which found that the API's address allow-list cannot distinguish a remote client behind a proxy chain | `tests/test_deploy_config.py` |
| A11Y-01…04 | NFR-11 | axe checks, keyboard completion of UC-01…10, non-colour cues and contrast checks; automated results do not replace manual checks |
| DEP-01 | NFR-06/16/20 | Clean local preparation/install/start, migrations/ETL, correct model health and UC main flows; no cloud/TLS test |
| DEP-02 | NFR-20, UC-08…10 | Stop/restart the same local instance; saved history/imports/jobs recover; local guide reproduces the workflow |

## 8. Management and deliverables

One author is developer/tester; no independent tester is claimed. Use isolated fixtures and hand-calculated comparison examples, record defects and fix/retest links. Deliver dated test results, coverage, contract validation, migration/job recovery logs, local resource measurements and manual accessibility notes. New cases remain pending until there is executable evidence. A usable application and a valid scientific model are distinct acceptance questions.

## 9. Thesis mapping

Chapter 4 testing plan uses §§1–3; management uses §§4/8; scenarios use §§5–7; evaluation reports executed evidence separately from pending local acceptance. Existing CLI `verify.json` remains historical numerical evidence; README's baseline test counts do not verify v0.2 additions. No public deployment result is required.
