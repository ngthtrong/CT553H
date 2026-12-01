# Software Requirements Specification — Degron Footprint Tool

**v0.3, 22 Nov 2026.** v0.2 (29 Oct) fixed the first-release scope; v0.3 records the requirements of the work completed between 18 and 22 Nov 2026 under [plan-system.md](../plan-system.md) groups 1–5 and 7, with their test IDs and acceptance records. Nothing in the scientific scope changed: the serving model, the domain gate and the evidence labels are still governed by their own records. Thresholds marked *proposed* need local measurement. See [README.md](README.md) for the decision and evidence record, and `app/acceptance-system-*.{md,json}` for dated results.

**Scope change D-S1, 29 Nov 2026** ([scope-change-2026-11-29.md](scope-change-2026-11-29.md)): accounts, roles, project sharing and a time-limited public demo (plan-system groups 8–9) enter the scope as a separate `public` profile; the local loopback profile stays the standard configuration and behaves exactly as before. §1.3, §2.2, CON-8, CON-11, §3 and NFR-09 are updated accordingly; phase D1 of [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) added, on the same day, UC-14…19, the access table at the end of §3, FR-71…89 (priority **P**) and NFR-25/26, with their cases in test-plan §6.3 — specified, not yet implemented.

## 1. Introduction

### 1.1 Purpose

Specify the local software delivered to researchers choosing mutations for follow-up experiments. This document supplies Chapter 1 requirements, Chapter 3 design and Chapter 4 acceptance scenarios of the [working thesis](../report/README.md).

### 1.2 Scope

One React + TypeScript / FastAPI web application running on the researcher's computer. Release 1 supports single-peptide prediction, peptide batches, whole-protein tiling, substitution ranking, ClinVar and approved reference annotations, project-specific experimental-data import/comparison, CSV/JSON export, and persistent projects and analysis history.

v0.3 adds, within the same scope: choosing which registered model answers a request; the spread between the training seeds of an ensemble model; a protein-level footprint built from per-tile values; comparison of two analyses of the same tile; charts for the matched observations; a ranked list of candidates to measure; a self-contained HTML report; a command-line interface and Python client over the same scoring path; job estimates, priorities and several workers; a local administration view; and one-command backup and restore.

The prediction unit stays `(WT peptide, position, mutant amino acid)`, with 28-residue peptides and 532 substitutions. Whole-protein mode applies the same model to full windows (step 23), retaining each window's domain and context. It does not predict a validated whole-protein phenotype.

The model registry is frozen and holds more than one effect model (`m3-ext4.0-platt-v1` and the LoRA ensemble `esm2-35m-lora-d-aa4fc2b7`). **Which of them serves a request naming no model is a configuration backed by a serving-decision record** ([serving-policy.md](serving-policy.md)), never a consequence of a development ranking. The software scope does not assert that model selection or scientific validation is complete.

### 1.3 Out of scope

Availability SLAs and a service open to the public at scale; single sign-on/OIDC; paid hosting; organisation or tenant administration beyond the project roles below; wet-lab execution or sample management; automatic training or incorporation of imported observations into the research benchmark; specific E3 identification, disease/therapy inference, multi-mutant effects and new validated assay/species domains; native mobile/desktop editions. Non-human or unverified custom sequences cannot be represented as validated human-domain predictions.

**In scope since D-S1 (29 Nov 2026), only as the `public` profile** ([scope-change-2026-11-29.md](scope-change-2026-11-29.md)), enabled by `DF_AUTH_MODE=accounts` and never by default: a time-limited demo for the thesis defence and a small research group, on a free-tier host behind a TLS proxy, running until the free tier ends and then removed. It has open registration gated by e-mail verification, an operator-set cap on the number of accounts and per-user quotas; password sign-in with cookie sessions; password reset and notices by e-mail; project sharing with owner/editor/viewer roles by invitation that the invitee accepts; a guest demo restricted to a few bundled sample tiles, unsaved; and the fast `m3-ext4.0-platt-v1` model as its default with the LoRA ensemble switched off, subject to its own serving-decision record. The local loopback profile keeps one trusted operator with no sign-in and no change to its contract. The public profile is not opened to the Internet before authorization and security testing (plan-system 9.3, 9.6) pass. Legacy FR-20 public share tokens are unchanged.

### 1.4 Definitions

| Term | Meaning |
|---|---|
| PSI / ΔPSI | GPS stability index / PSI(mutant) − PSI(WT); positive ΔPSI means greater reporter stability in this assay |
| Tile / cell | Full 28-residue window, step 23 / one non-WT substitution (532 per tile) |
| Calibrated probability | Estimate of P(ΔPSI ≥ 1.0) in the model's assay/domain; separate from the raw regression score |
| Project | Named workspace containing saved runs, batch jobs and imported datasets |
| Run snapshot | Immutable input, model/calibrator hashes, scores, warnings, annotation/dataset versions and timestamps |
| History | Chronological saved runs in a project; reopening reads the snapshot, rerunning creates a new run |
| Batch job | Durable bounded request with per-tile outcomes and progress |
| Imported dataset | User-provided observations plus assay, units, replicate/reference metadata and file hash, kept separately from reference/training data |
| Provenance | Input and model identity, data/source versions, mapping and domain evidence, code/configuration and generation time |
| Serving model | The registered model that answers a request naming none; set by configuration and justified by a serving-decision record. A model may be registered yet not serving, with the reason shown |
| Seed spread | Standard deviation (ddof = 0) and min–max of the raw scores of the training seeds of an ensemble model for one cell. **Not** a confidence interval and **not** a prediction error |
| Saved comparison | Stored result of comparing two analyses of the same tile sequence, or an analysis against a committed dataset: its metrics, sample size and both provenances |
| Candidate | A substitution of one tile ranked for follow-up by stated criteria (high score with large seed spread, strong disagreement between models, a ClinVar variant at that position). A retrospective, development-stage priority list, not a validated experimental design |
| Report | Self-contained HTML of one analysis — matrix, footprint, top-k, provenance and every label — printed to PDF by the browser |

## 2. Overall description

### 2.1 Product perspective

Browser SPA → local REST API → inference/reference data and project storage. One or more local workers execute durable jobs from a leased queue; PostgreSQL holds metadata and results, and a workspace directory holds committed source files. Reference ETL and research training remain separate offline processes. SQLite supports baseline development and isolated tests; there is one accepted local product configuration, packaged with Docker.

The same scoring path serves the API, the workers, the command-line interface and the report: there is no second implementation of scoring. A per-process cache of model scores (keyed by sequence, model, weights hash, calibrator and code version) sits in front of it; it is in memory by default and never writes sequences to disk unless the operator configures it to.

### 2.2 Stakeholders

Researchers need a ranked, traceable shortlist and comparison with their measurements. Computational researchers need structured exports. The author maintains the model/data and local software; the supervisor evaluates evidence and scope. The local workspace has one trusted operator, with no account/permission model. In the `public` profile (D-S1) the stakeholders are a guest, a registered researcher holding a role in each project they belong to (owner, editor or viewer) and an administrator who manages accounts and quotas but never reads project contents; the access table is fixed in phase D1.

### 2.3 Assumptions and dependencies

* Model evidence is the development benchmark recorded in the calibration research, not independent validation. No numerical scientific result is changed here.
* The supported effect model takes 28-residue internal peptides; processing a protein does not extend this domain.
* The R3 domain gate is integrated with its frozen rules and its `borderline` state (DOM-01, DOM-02). Intrinsic PSI(WT) ≤ 4.0 is **not** applied directly to screen PSI; the two scales are not comparable (§2.3 of the gate record).
* The gate is the same for every registered model. The decision of 22 Nov 2026 (option A + B of the gate-policy record) keeps it that way and adds one warning for a model whose transfer evaluation found no advantage over predicting no change outside the training domain. No new threshold is introduced, and no score changes (DOM-03).
* Which model serves is a configuration with a record behind it. A development ranking never licenses a change of serving model, and the startup log, `/healthz` and the administration view all state the model in use and its weights hash (OPS-07).
* Reference snapshots (UniProt, Zhang GPS/saturation, ClinVar) are prepared locally. Runtime prediction/import does not send user data to third-party APIs.
* ClinVar mapping requires accession/reference release, protein position and WT agreement. Custom inputs lacking a verified mapping show annotations as unavailable.
* User observations may be missing, contradictory or assay-incompatible. Import and comparison must expose these states.

### 2.4 Constraints

| ID | Constraint |
|---|---|
| CON-1 | Serve only approved reference sources with recorded licence and redistribution permission; keep blocked sources out of reference ETL/model. Private imports do not become reference sources. |
| CON-2 | ClinVar displays and exports include source version, attribution and diagnostic disclaimer. |
| CON-3 | Preserve evidence labels; imported measurements are not automatically independent validation. |
| CON-4 | One developer and thesis schedule; no new wet-lab experiments are required. |
| CON-5 | Local inference runs on CPU; model training is outside the application. |
| CON-6 | Single previews are transient unless saved. Project saves/job submissions/import commits explicitly persist data locally until deletion. No sequences or imported observations in logs. |
| CON-7 | React + TypeScript (Vite), FastAPI, local PostgreSQL; SQLite only for baseline development/tests. Docker may package this same local application. |
| CON-8 | One loopback-only instance is the standard configuration; it requires no sign-in and its contract does not change. The only exception is the `public` profile of D-S1 (29 Nov 2026): it runs with `DF_AUTH_MODE=accounts`, publishes only ports 80/443 through a TLS proxy, keeps database, API and workers on the internal network, and is not exposed to the Internet before the authorization and security tests of plan-system 9.3 and 9.6 pass. The administration view is bounded by **where the request arrives**, not by an address allow-list: a profile that publishes a port to the network refuses `/v1/admin*` at that entry point, because behind a proxy chain every address the application can see is private whoever the client is (SEC-06). |
| CON-9 | Changing the serving model, or the domain-gate policy, needs a dated decision record naming the evidence and its limits; neither may be inferred from a development ranking. Tests and application code never change the configured default to make a result fit. |
| CON-10 | An optimisation that changes the numbers is a different model: a candidate must match the parity fixture within 1e-5 to keep its model id, otherwise it needs a new id and a fresh evaluation. |
| CON-11 | Reaching an external service is opt-in, sends an identifier only (accession, URN) and never a sequence or an observation; it is off by default. One bounded exception in the `public` profile (D-S1): the e-mail service the author configures receives the recipient's address and the message, which carries a one-time link or a notice and never a sequence, an observation or a result. The local profile and every test use an in-process outbox and open no network connection. |

## 3. Use cases

UC-01…10 are release 1; **UC-11…13 are v0.3** (22 Nov 2026). In the local profile there is one actor: the local researcher, who is also the operator of the instance — there is no account or permission model (CON-8). The `public` profile of D-S1 adds the actors Guest, Researcher (with a per-project role of owner, editor or viewer) and Administrator; their use cases are UC-14…19 (phase D1, 29 Nov 2026) and the access table follows them. FR-20 public sharing is retired rather than reused for persistence, and v0.3 removed its last offer from the interface; legacy links still open.

### UC-01 Predict the effect matrix

Enter a 28-residue sequence or choose a tile; optionally name the model (UC-11); validate syntax and domain; compute 532 effects; show domain, warnings and the evidence label before matrix and ranking, in one strip. Invalid input produces a specific error and no scores. Known out-of-domain tiles are refused by default, and the refusal names the action that scores them anyway rather than an API field; explicit override is recorded. Unknown, unreliable and borderline domains are labelled prominently. A tile that is one of the training peptides of the answering model is warned as such. For an ensemble model a third view shows the spread between its training seeds, labelled as neither a confidence interval nor a prediction error. Selecting a cell shows its values beside the matrix and offers to add it to the shortlist. A preview is transient; saving creates a project run snapshot (UC-10).

### UC-02 Rank substitutions

Sort and filter substitutions within each tile; mark top 10% and select a shortlist. Batch/protein views preserve tile identity and do not imply calibrated cross-tile biological comparability. An empty filter has an explicit empty state.

### UC-03 Export results with provenance

Export one run or job as CSV/JSON, including per-item status, tile and protein coordinates, warnings, selected annotation/dataset versions and the model identity. Failed/skipped items remain in a job manifest. Export failure preserves the saved/on-screen result. No public share link is required.

### UC-04 Select a protein and tiles

Search the loaded human UniProt release by gene/accession; show full tiles and domain status. Select one tile or submit the whole protein to UC-08. Proteins shorter than 28, non-standard residues, unverified mappings and uncovered terminal residues are reported explicitly.

### UC-05 Compare with measured data

Choose reference measurements or a committed project dataset (UC-09). Align by exact WT peptide, position and substitution, with accession/release checks when supplied. Show prediction, observation and residual side by side only when units/endpoint are comparable, with charts of the matched pairs (prediction against observation with the identity line, residual histogram, Bland–Altman, and a calibration curve only for a compatible endpoint), each stating n and preceded by the label that this is not independent validation. Label training observations. For other assays show separately labelled values without pooled ΔPSI metrics. Missing values are not zero. Report matched/unmatched/conflicting row counts and metric sample sizes. Across the saved comparisons of a project, show how the agreement moves over time and flag a clearly worse point with its caveat — a warning only, which changes nothing automatically.

### UC-06 View ClinVar and approved reference annotations

Show mapped missense variants with classification, review/conflict status, source identifiers and snapshot date; retain source links and attribution. UniProt sequence mapping and GPS reference evidence provide context. The curated UniProt sequence features of the tile — modified residue, cross-link, region, motif, domain, compositional bias — are offered as a second overlay, with the release they were curated on beside the release of the sequences served; where the two sequences differ the features are not shown at all, because their coordinates would not be comparable. A predicted structure from AlphaFold, prepared on this computer, may be opened beside the tile with its residues coloured by the footprint; the same comparability rule applies, and the model is always labelled a prediction whose regions below pLDDT 70 are not reliable. Distinguish no match, mapping unavailable and source not loaded. A newer ClinVar file may be loaded beside the one in use and compared with it before anyone decides to put it in use; a saved analysis keeps the annotations stored with it whatever is loaded later. Annotation absence does not mean benign, and classification is not inferred from ΔPSI. New external annotation integrations require a named, approved source contract.

### UC-07 View model and data provenance

Read the frozen model card of any registered model — its own route — with event definition, assay/domain, benchmark evidence, weights hash, source versions/licences and known limitations; a model that is registered but not serving says why. Historical runs retain their own snapshots even when the current model or source changes.

### UC-08 Analyse peptide batches or a whole protein

Select a project, then submit a list/multi-record FASTA of 28-residue peptides, or one protein, or several proteins by accession or multi-record FASTA. Preview normalised inputs per protein, tile count, coverage gaps and limits; confirm local persistence and submit. A durable job pins model/gate/source versions and may carry a priority so a single tile is not stuck behind a long scan. Show pending/running/completed/partial/failed/cancelled states, counts, per-tile results and an estimate of the remaining time once enough items have finished; allow cancellation, and let the browser notify on completion only if the user has permitted it. Restart recovers unfinished work without duplicate completed runs, with several workers taking items from the queue without duplication. One failing protein does not stop the others; invalid or refused items do not erase successful items. Each scored tile matches UC-01. Overlapping substitutions keep distinct tile-context identifiers. For a finished protein job, show the footprint along the protein as separate lanes per tile, never averaging the overlap, with the domain status beneath and a table alternative.

### UC-09 Import experimental observations

Select a project and upload CSV/TSV. Supply dataset name, assay, units, source/reference and replicate metadata. Preview schema, coordinates, WT agreement, duplicates/conflicts and missing values. Blocking errors prevent commit; warnings and unmatched rows are shown. Explicit commit stores an immutable dataset revision and file hash. Compare via UC-05. No script execution, research-data overwrite, automatic averaging or retraining. A dataset may instead be read from one MaveDB score set named by its URN; it takes the same path and the same explicit commit, and is stored as another endpoint.

### UC-10 Manage projects and history

Create/rename a project; explicitly save a preview, submit a job or commit a dataset; list chronological runs and reopen snapshots after application restart. Export the project as a package and read such a package back into a **new** project, so a result can be reproduced on another computer; the package carries no model weights and the import never merges. Reruns create new entries. Delete a dataset, run or project with a dependency summary and explicit confirmation. Deletion removes owned files/results and comparison dependencies; shared reference/model data remain intact. There are no accounts, cross-user sharing or automatic 30-day expiry for project history.

### UC-11 Choose and compare models · v0.3

Choose which registered model answers an analysis, from the interface and without editing configuration; a model that is not serving is shown with its reason and cannot be chosen. Before a slow model starts, state the expected work (tiles × seconds) and ask. Running the same tile with another model creates a **new** analysis, never overwrites one. Compare two analyses of the same tile sequence: rank correlation, mean absolute difference, top-k overlap and the largest disagreements, saved in the project with both provenances and exportable. The comparison is descriptive: it does not say which model is right, and it never changes which model serves.

### UC-12 Report and shortlist for an experiment · v0.3

For a saved analysis, obtain a self-contained HTML report — matrix, footprint, top-k table, full provenance, every warning and the source attributions, with print styles for PDF — that fetches nothing from the network. Obtain a ranked list of candidates to measure, each with the criteria that put it there, exportable as CSV for a lab record. Both carry the label that this is a retrospective, development-stage priority list and not a validated experimental design, before the numbers.

### UC-13 Operate the local instance · v0.3

See the state of the instance: the last reference ETL and its result, which models loaded and why one did not, worker liveness and queue depth, cache hit counts, database and workspace size, and the schema version — counts and states only, never a sequence or an imported value. Refresh the model registry and re-check hashes from the view; running the ETL or deleting data is not offered there. Take a backup in one command (database dump, workspace, manifest of hashes, schema version and model id) and restore it in one command, with the manifest checked first, a refusal on a schema mismatch, and an explicit confirmation of what would be overwritten.

### UC-14 Register and sign in · public profile

A visitor registers with an e-mail address, a display name and a password; the account stays unusable until the one-time link sent to that address is followed. The answer to a registration is the same whether or not the address already has an account, and registration closes while the operator's account cap is reached. A verified researcher signs in and out; repeated wrong passwords lock the account for a while, and the sign-in answer never reveals whether an address is registered. In the local profile none of this exists: the local operator is signed in implicitly and nothing is asked.

### UC-15 Manage one's account · public profile

Change the password (other sessions end); request a reset link by e-mail when the password is lost; read one's own quota and usage; delete the account in two steps. Deleting removes every session, token, invitation and membership; each project the researcher owns passes to its longest-standing editor, or is deleted with its files when it has none. An account unused for 30 days is deleted the same way after an e-mail notice 5 days before, which also reaches the members of the projects it owns.

### UC-16 Administer users · public profile

Through the administration view, which the public entry point refuses and the administrator reaches over a tunnel to the server's loopback address: list accounts with their state, role, number of projects, jobs and storage; lock and unlock an account; change a role; issue a one-time password-reset code when e-mail cannot reach the user; set the account cap; read the audit log. Counts and states only: the administrator never reads a project's contents and has no control over the serving model.

### UC-17 Apply quotas · public profile

The administrator sets per-user limits — projects owned, jobs per day, items per job, storage — and a default for new accounts. Creating or importing a project, submitting a job and importing a dataset are checked against the limits of the project's owner; a request over a limit is refused with the limit and the current usage, and changes nothing.

### UC-18 Share a project · public profile

The owner invites a researcher by the e-mail address of an existing account, as editor or viewer; the answer is the same whether or not that address has an account. The invitee sees the invitation after signing in and accepts or declines it; until then the project does not exist for them. The owner changes a member's role or removes a member; a member may leave. A viewer reads and exports everything in the project; an editor also saves analyses, runs and cancels jobs, imports datasets and compares; the owner also renames and deletes the project, deletes items, manages members and exports the project package. A project has exactly one owner.

### UC-19 Try the demo as a guest · public profile

Without an account, open the introduction, the model cards, the sources, the privacy and terms pages and a short list of bundled sample tiles; score a sample tile with the profile's serving model and read the result with its domain, warnings, evidence label and the reference overlays of that tile — labels before numbers, as in UC-01. Nothing is stored, no sequence can be typed, no other protein can be searched, nothing can be exported, and the requests are rate-limited.

### Access model — public profile (D-S1, 29 Nov 2026)

Applies only when `DF_AUTH_MODE=accounts`. In the local profile every route behaves as before and the local operator acts as owner of every project and, within `admin_allowed_networks`, as administrator. Inside a project the owner is the project's single `owner_id`, and editors and viewers come from accepted rows of `project_member`; an invitation is a pending membership that grants nothing ([db-design.md](db-design.md) §10j). The columns Viewer, Editor and Owner describe one researcher's role in the project concerned; the same person may hold different roles in different projects. The decisions behind the table are in [scope-change-2026-11-29.md](scope-change-2026-11-29.md) §2 and §7.

| Resource / action | Guest | Researcher, non-member or pending invitee | Viewer | Editor | Owner | Administrator |
|---|---|---|---|---|---|---|
| Model cards, sources, health, introduction, privacy, terms | read | read | read | read | read | read |
| Score a bundled sample tile; reference overlays of the sample tiles | yes, unsaved | yes | yes | yes | yes | yes |
| Score a typed sequence or any tile; search proteins; read any reference overlay; stateless export | **401** | yes, within quota | yes | yes | yes | yes |
| Create a project; import a project package (creates a new project they own) | **401** | yes, within quota | yes, within quota | yes, within quota | yes, within quota | yes, as a researcher |
| Read a project, its analyses, jobs, datasets, comparisons, agreement, suggestions, reports and exports | **401** | **404** | read | read | read | **404** (counts only, in the admin view) |
| Save an analysis; submit or cancel a job; stage, commit or import a dataset (file or MaveDB); compare | **401** | **404** | **403**¹ | yes | yes | **404** |
| Rename or delete the project; delete an analysis or dataset; export the project package; manage members | **401** | **404** | **403**¹ | **403**¹ | yes | **404** |
| Accept or decline an invitation; leave a project | — | own invitations | leave | leave | — (transfer by deleting the account, UC-15) | — |
| Own account: password, delete, quota and usage | — | own | own | own | own | own |
| `/v1/admin/*`: status, registry reload, users, quotas, reset codes, audit log, account cap | **401** | **403** | **403** | **403** | **403** | yes, **only through the loopback tunnel**: the public entry point refuses `/v1/admin*` before the API (CON-8, SEC-06) |
| Change the serving model | — | — | — | — | — | not offered anywhere; only a serving-decision record changes it (CON-9) |
| Legacy share links `/v1/runs*` (FR-20, retired) | **404** | **404** | **404** | **404** | **404** | **404** — the routes are off in the `public` profile |

¹ A member already knows the project exists, so a write their role does not allow is **403 `FORBIDDEN`**. Every other cross-account access is **404**, indistinguishable from a missing id, so that ids cannot be probed. 401 is `AUTH_REQUIRED`; a request over a quota is `QUOTA_EXCEEDED`.

## 4. Functional requirements

M = mandatory first release; S = useful refinement; **V3 = added and accepted in v0.3** (18–22 Nov 2026, dated results in `app/acceptance-system-*.json`); retired = no longer an acceptance requirement. **P = `public` profile** (accounts, roles and the public demo admitted by D-S1, 29 Nov 2026): specified in phase D1, not yet implemented or verified; it applies only with `DF_AUTH_MODE=accounts`. Test IDs are defined in [test-plan.md](test-plan.md).

| ID | Requirement | UC | Priority | Verify |
|---|---|---|---|---|
| FR-01 | Accept exactly 28 standard amino acids for peptide input, normalising case and surrounding whitespace. | 01 | M | UT-07, API-01 |
| FR-02 | Accept a loaded UniProt accession and a 1-based tile index. | 01,04 | M | API-02 |
| FR-03 | Reject invalid input with a field-specific coded error, without scores for that item. | 01,08,09 | M | PB-02, BATCH-01, IMP-01 |
| FR-04 | Compute 532 non-WT substitution scores per valid scored tile. | 01,08 | M | RG-01, BATCH-02 |
| FR-05 | Distinguish raw score from calibrated P(ΔPSI ≥ 1.0); state the event next to probabilities. | 01 | M | UT-03, E2E-12 |
| FR-06 | Render a 28-position × 20-letter grid with WT cells masked and 532 scored cells. | 01 | M | E2E-01 |
| FR-07 | Provide sortable/filterable ranking and shortlist selection within each tile. | 02 | M | E2E-02 |
| FR-08 | Flag the top 10% by within-tile rank. | 02 | S | UT-04 |
| FR-09 | Attach measured/predicted/unknown/unreliable/borderline domain evidence to each tile; freeze the gate identity/rules per run. | 01,08 | M | DOM-01 |
| FR-10 | Refuse known out-of-domain scoring unless explicitly overridden, recording the warning. | 01,08 | M | E2E-09, BATCH-03 |
| FR-11 | Show uncertain/predicted/override warnings before scores and carry them into saved/exported results. | 01,08 | M | E2E-12 |
| FR-12 | Export single-tile CSV with the baseline nine score columns and provenance. | 03 | M | RG-02 |
| FR-13 | Export complete prediction/provenance JSON. | 03 | M | API-31 |
| FR-14 | Record model/hash, event, evidence, domain/gate, source/configuration/code versions and timestamps. | 01,03,07,10 | M | API-01, HIST-02 |
| FR-15 | Search loaded human proteins by gene/accession. | 04 | M | E2E-04 |
| FR-16 | List full tiles with 1-based protein coordinates and domain status. | 04,08 | M | UT-05, BATCH-04 |
| FR-17 | Compare reference and imported observations with predictions, keeping their training/assay/source labels. | 05,09 | M | E2E-05, IMP-03 |
| FR-18 | Provide ClinVar missense annotations, source versions, mapping/review/conflict states and attribution. | 06 | M | E2E-06, ANN-01 |
| FR-19 | Provide the model card and its evidence/limitations. | 07 | M | E2E-07 |
| FR-20 | Legacy expiring public share-link requirement. Retired in v0.2; legacy endpoints are not project history. | — | retired | Legacy only |
| FR-21 | List approved reference sources, versions, licences and attribution. | 07 | M | E2E-07 |
| FR-22 | Use a frozen model registry; keep historical snapshots tied to their original model. | 01,07,10 | M | UT-09, HIST-02 |
| FR-23 | Preserve results when export/download fails and allow retry. | 03 | M | E2E-10 |
| FR-24 | Accept bounded peptide batches with stable input/item identifiers and a validation preview. | 08 | M | BATCH-01 |
| FR-25 | Tile one complete reference protein; report uncovered residues, invalid windows and mapping limits, without merging overlapping contexts. | 04,08 | M | BATCH-04 |
| FR-26 | Persist job progress, per-item success/refusal/error, cancellation and restart recovery. | 08 | M | BATCH-03, BATCH-05 |
| FR-27 | Pin model/calibrator/gate/source versions on submission and save immutable completed run snapshots. | 08,10 | M | BATCH-02, HIST-02 |
| FR-28 | Preview CSV/TSV imports with assay/units/replicate/reference metadata; block malformed/conflicting records before commit. | 09 | M | IMP-01, IMP-02 |
| FR-29 | Align observations using WT sequence, position and substitution; verify supplied accession/release and WT residue. | 05,09 | M | IMP-03 |
| FR-30 | Keep incompatible endpoints separate; calculate residuals/MAE/Spearman only on comparable matched observations with n and explicit replicate selection. | 05 | M | IMP-04 |
| FR-31 | Create, rename, list and reopen local projects. | 10 | M | HIST-01, HIST-04, HIST-05 |
| FR-32 | Save/list/reopen analysis history across restart; rerun creates a new entry and never overwrites history. | 10 | M | HIST-02 |
| FR-33 | Confirm deletion with dependency summary and remove owned rows/files; retain shared reference/model data. | 09,10 | M | HIST-03 |
| FR-34 | Export batch manifest and annotated/comparison tables with item status, context coordinates and snapshot provenance. | 03,05,06,08 | M | BATCH-06, IMP-04, ANN-01 |
| FR-35 | Show UniProt mapping/GPS evidence alongside ClinVar, retaining independent source/mapping states. | 06 | M | ANN-01 |
| FR-36 | Enforce configured file/item/residue limits and paginate results without truncation disguised as completion. | 08,09,10 | M | BATCH-01, IMP-01, NF-07 |
| FR-37 | List registered models with their serving state, the reason a model is not serving and a measured mean seconds per tile when there is one; let a request name a model; keep the choice in the address as an id only. | 01,07,11 | V3 | MSEL-01, MSEL-03 |
| FR-38 | Score a tile with a named model from the interface without editing configuration; confirm before a slow model; "run with another model" creates a new analysis, and the snapshot pins the model actually used. | 01,11 | V3 | MSEL-02, MSEL-04 |
| FR-39 | Serve a model card per registered model on its own route, including the weights hash and the reason it is not serving. | 07,11 | V3 | MSEL-01, E2E-07 |
| FR-40 | Report the seed spread of an ensemble model per cell (standard deviation and min–max), as a separate view and in exports, null for a model without seeds; never as a confidence interval. | 01,03 | V3 | UNC-01, UNC-02, UNC-03 |
| FR-41 | Warn that a tile is one of the training peptides of the **answering** model, for a chosen tile and for a typed sequence alike. | 01,08,11 | V3 | DOM-02 |
| FR-42 | Keep one domain gate for every model; a model listed as having a weak transfer evaluation outside its training domain adds one warning there, changing no score, no gate decision and introducing no new threshold. | 01,08 | V3 | DOM-03 |
| FR-43 | Estimate the remaining time of a job from finished items once there are enough, show progress outside the page, and notify on completion only with the user's permission and without biological content. | 08 | V3 | BATCH-08, BATCH-09 |
| FR-44 | Give a per-position footprint of a finished protein job from the saved cells of each tile, as separate lanes with the domain status, without averaging overlapping windows, with a table alternative. | 04,08 | V3 | VIZ-01, VIZ-02, VIZ-03, VIZ-04 |
| FR-45 | Compare two analyses of the same tile sequence: rank and linear correlation, mean absolute differences, top-k overlap and the largest disagreements; refuse two analyses of different sequences; save the comparison with both provenances and export it. | 05,11 | V3 | CMP-01, CMP-02, CMP-03 |
| FR-46 | Chart the matched observations — prediction against observation with the identity line, residual histogram, Bland–Altman, and a calibration curve only for a compatible endpoint — always with n and after the label. | 05 | V3 | CMP-04, CMP-05 |
| FR-47 | Report the agreement of the saved comparisons of a project over time with n per point, flagging a clearly worse point with its caveat and triggering no automatic action. | 05,10 | V3 | CMP-06, CMP-07 |
| FR-48 | Rank candidates to measure within a tile by stated criteria, giving the reason for each, reproducible for the same input, and exportable as CSV. | 02,12 | V3 | SUG-01, SUG-02, SUG-03 |
| FR-49 | Accept several proteins in one job as separate item groups under the same total limits; one refused protein leaves the others running, and the exported manifest carries the protein. | 08 | V3 | BATCH-10 |
| FR-50 | Offer the same scoring through a command line and a Python client over the shared package, matching the API within 1e-9, with a worked notebook and no sequence in the output. | 03,12 | V3 | CLI-01, CLI-02, CLI-03 |
| FR-51 | Build a self-contained HTML report of a saved analysis — matrix, footprint, top-k, provenance, warnings and attributions — whose numbers match the API and which requests nothing from the network. | 03,12 | V3 | RPT-01, RPT-02, RPT-03 |
| FR-52 | Back up the instance in one command and restore it in one, checking the manifest, refusing a schema mismatch and asking before overwriting. | 13 | V3 | OPS-01, OPS-02, OPS-03 |
| FR-53 | Show the state of the instance — ETL, loaded models, worker liveness, queue, cache counts, sizes, schema version — with counts and states only, and offer only safe actions; refuse a client that is not local. | 13 | V3 | OPS-04, OPS-05, OPS-06 |
| FR-54 | State the serving model, the source of that setting and its weights hash in the startup log and in the health endpoint. | 07,13 | V3 | OPS-07 |
| FR-55 | Explain each term of the interface in place, with a keyboard-operable popover, and show a short first-visit guide that can be skipped and is remembered by one flag. | 01,02 | V3 | UX-03, UX-04 |
| FR-56 | Offer single-key shortcuts that can be switched off, remember the ranking filter, sort and shortlist per saved analysis or reference tile as ids and options only, and offer a presentation mode that keeps every warning and label. | 02 | V3 | UX-05, UX-06, UX-10 |
| FR-57 | Do not offer the retired share link anywhere in the interface; legacy stored runs remain readable by their existing links. | 03 | V3 | UX-11 |
| FR-58 | Export a whole project as one package: its metadata, every saved analysis with its cells, result, provenance and annotation snapshot, every job with its items, every **committed** dataset with the file that was uploaded, and the saved comparisons; plus a manifest holding the SHA-256 of each entry, the schema revision, the code version and the model id and weights hash of every analysis. **No model weights travel.** | 03,10,13 | V3 | DATA-06 |
| FR-59 | Import such a package by checking the manifest hash of every entry and the schema revision first, then creating a **new** project with regenerated identifiers — never merging into or overwriting an existing one — and report what was imported and what was not, each with a reason. A package that does not match its manifest, or that was written on another schema, is refused and creates nothing. | 10,13 | V3 | DATA-07, DATA-08 |
| FR-60 | Hold more than one ClinVar file at a time, exactly one of them answering requests, and report how another differs from it: how many variants were added, removed or reclassified in the region both were loaded for, with a sample naming the variant and, for a reclassification, **both** classifications. | 06,07,13 | V3 | DATA-05 |
| FR-61 | Changing which ClinVar file answers requests never changes a saved analysis: the stored overlay, its export and its report keep the annotations and the file date they were saved with. A loaded file does not answer requests until it is activated, and activation is not offered in the interface. | 06,07,10 | V3 | DATA-04 |
| FR-62 | Read one MaveDB score set named by its URN, map its single missense substitutions onto the tiles of the loaded reference protein, and stage it through the **ordinary** import path — the same validation, preview and explicit commit as an uploaded file. Report the URN, the licence, the file hashes, when and from where it was read, and how many variants were mapped, skipped or contradicted by the reference. | 09,10 | V3 | DATA-01 |
| FR-63 | A score set is staged as an **incomparable endpoint**: a comparison with it reports the matched substitutions but no pooled metric, because a MaveDB score is the score of its own assay on its own scale. | 05,09 | V3 | DATA-03 |
| FR-64 | Reading a score set sends the URN and nothing else, and only when asked: a set prepared on this computer is read from disk, and reaching MaveDB over the network is off by default. A URL, a path or anything that is not a score-set URN is refused before any read. | 09 | V3 | DATA-02 |
| FR-65 | Offer the curated UniProt sequence features that overlap a tile — modified residue, cross-link, region, motif, domain, compositional bias — with the position in the protein and in the tile, the note and the evidence codes. A feature is loaded and shown **only** for a protein whose sequence in the loaded reference is byte-for-byte identical to the release the features were curated on; a coordinate is never shifted, trimmed or realigned to make it fit, and a feature positioned outside the served sequence is dropped and counted. "Not comparable between the two releases", "no feature of these kinds in this tile", "features not loaded in this deployment" and "typed sequence, nothing to map" stay distinct, and an empty list is never used to say any of the first three. | 06 | V3 | ANN-02, ANN-03, ANN-05 |
| FR-66 | Carry the UniProt attribution and both release identifiers wherever the layer is: beside the toggle while the layer is on (29 Nov 2026; before, also while it was off), in the cell details when a feature is named there, in the response, in the analysis saved from it and in its export. A newer feature release may be loaded beside the one in use and only answers requests once activated outside the interface; activating one never changes a saved analysis. | 06,07,10 | V3 | ANN-04 |
| FR-67 | Offer the predicted structure of a protein beside its tile: a model from AlphaFold prepared on this computer, with the residues of the tile coloured by the footprint the matrix shows and an alternative colouring by AlphaFold's own per-residue confidence. A model is offered **only** when it covers the whole protein and its sequence is byte-for-byte the served one, because otherwise its residue numbers would not be the tile's; no coordinate is offset, stretched or trimmed. "Not prepared here", "AlphaFold holds none", "predicted only in fragments", "built on another sequence" and "no store in this deployment" stay distinct. Every view states that the model is a prediction and that a region below pLDDT 70 is not reliable, and carries the AlphaFold attribution. | 06 | V3 | VIZ-05 |
| FR-68 | The viewer requests nothing until the reader opens it, and the model is served by this instance from disk. Reaching AlphaFold is off by default; when it is switched on the request carries one accession, identifies the program rather than the person, and refuses anything that is not an accession or a model offered from another host. Showing a structure requires no weakening of the content security policy. | 06 | V3 | VIZ-06 |
| FR-69 | Show the model card under the four DOME headings (Data, Optimization, Model, Evaluation; Walsh et al. 2021), each line copied from what the registry records for the model — sources, domain, evaluation population and size, kind, features, seeds, calibration, output, weights hash, evidence, primary endpoint, comparison with a simple baseline, recorded limitations. A field the record does not hold reads "not recorded"; nothing is computed or inferred for the summary. Added 29 Nov 2026 (plan-system H-4). | 07 | V3 | DOME-01…04 |
| FR-70 | Offer the interface in English and Vietnamese, chosen by the reader and remembered as a language code only. Limitation labels and warnings keep their meaning and strength in both languages and still precede the numbers; exports, saved snapshots, provenance records, stored API labels and the data providers' attributions stay in English as recorded. Added 29 Nov 2026 (plan-system 5.3); the Vietnamese limitation texts await review (`app/i18n-review-2026-11-29.md`). | 01,03,07 | V3 | UX-07, UX-08, UX-09 |
| FR-71 | Run in one of two modes set by `DF_AUTH_MODE`: `local` (the default) or `accounts`. In `local` nothing of UC-14…19 exists: no sign-in is asked, every existing route keeps its contract, the account routes answer 404 except `GET /v1/auth/me`, which names the implicit local operator so the interface needs one code path. | 14 | P | AUTH-01 |
| FR-72 | Register an account with an e-mail address (lowercased, control characters refused), a display name and a password. The account cannot be used until a one-time verification link is followed; the link is stored only as a hash, expires and works once. The answer is identical whether or not the address is already registered; registration is closed while the operator's account cap is reached and is rate-limited per client address. | 14 | P | AUTH-02, AUTH-03 |
| FR-73 | Hash passwords with Argon2id; require at least 12 characters and refuse the passwords of a small list bundled with the application, consulting no external service. | 14,15 | P | AUTH-04 |
| FR-74 | Keep a session as a random 32-byte token stored only as its hash, in a cookie `df_session` that is `HttpOnly`, `SameSite=Lax`, `Path=/` and `Secure` in the `public` profile; the session slides for 7 days within an absolute 30; signing out deletes it on the server; locking an account ends its sessions. | 14 | P | AUTH-05, AUTH-06 |
| FR-75 | Bound password guessing: sign-in attempts are rate-limited by client address and by e-mail, five failures lock the account for 15 minutes, and the answer and its timing do not depend on whether the address is registered. Every attempt is written to the audit log. | 14 | P | AUTH-07 |
| FR-76 | Change the password with the current one, ending every other session. Reset a lost password through a one-time e-mail link (hashed, short-lived, single use) whose request gets the same answer whether or not the account exists; as a fallback the administrator issues a one-time reset code. A reset ends every session. | 15,16 | P | AUTH-08, AUTH-09 |
| FR-77 | Delete an account in two steps. Sessions, tokens, invitations and memberships go; each project the account owns passes to its longest-standing active editor, or, with none, is deleted with its files by the mechanism of FR-33. The audit log records the deletion without any content. | 15,18 | P | AUTH-10 |
| FR-78 | Delete an account left unused for 30 days by FR-77, after an e-mail notice sent 5 days before to the account and to the members of the projects it owns; signing in before the deadline cancels it. An address never confirmed is removed after the same period; administrator accounts are never removed by this rule (30 Nov 2026, so the operator cannot lose the instance). | 15 | P | AUTH-11 |
| FR-79 | Send mail through one interface with two back ends: an in-process outbox for the local profile and every test, which opens no network connection, and SMTP for the `public` profile, configured only through environment variables. A message carries a link or a notice and never a sequence, an observation, a result or project contents. | 14,15,18 | P | AUTH-12 |
| FR-80 | Give every route an explicit access rule — public, guest demo, signed in, project role, administrator, or off — enforced in the API, never by hiding a control alone. A request without a session on a signed-in route gets 401 `AUTH_REQUIRED`; a non-administrator on an administration route gets 403 `FORBIDDEN`; a route the access table does not list fails the test suite. | 14,16,18,19 | P | RBAC-01 |
| FR-81 | Filter every project-scoped read and write **in the database query** by the caller's membership and role, child resources (analysis, job, item, dataset, comparison, model comparison) through their project in the same query. A non-member or pending invitee gets 404, indistinguishable from a missing id; a member whose role does not allow a write gets 403. Listings, counts and the name search of `GET /v1/projects` see only projects the caller belongs to. | 10,18 | P | RBAC-02, RBAC-03, RBAC-04 |
| FR-82 | Share a project: the owner invites the account of an e-mail address as editor or viewer, with the same answer whether or not the address has an account; the invitee accepts or declines; the owner changes a role or removes a member; a member leaves. A project always has exactly one owner, who cannot leave it. | 18 | P | RBAC-05, RBAC-06 |
| FR-83 | A worker writes an item's result only while its project exists, is not being deleted, and the member who submitted the job still holds the editor or owner role; otherwise the item ends cancelled and nothing is written. | 08,18 | P | RBAC-07 |
| FR-84 | Let a guest score only the bundled sample tiles, by accession and tile index, with the profile's serving model and no domain override, and read the reference overlays of those tiles only. A guest request that types a sequence, names another tile or model, searches proteins, exports or saves is refused; guest requests are rate-limited and nothing they do is stored. | 19 | P | RBAC-08 |
| FR-85 | Offer the administrator, only through the administration view behind the loopback tunnel, the list of accounts with state, role and counts, locking and unlocking, role changes, quotas, the account cap, one-time reset codes and the audit log. The administrator never reads another account's project contents and has no control over the serving model; every administrative action is audited. | 16,17 | P | RBAC-09, RBAC-10 |
| FR-86 | Enforce per-user quotas — projects owned, jobs per day, items per job, storage — against the project's owner when a project is created or imported, a job is submitted and a dataset is imported; a refusal is `QUOTA_EXCEEDED` with the limit and the usage and changes nothing. A transfer under FR-77 is not refused for quota. | 17 | P | RBAC-11 |
| FR-87 | Keep an audit log of sign-in, failed sign-in, sign-out, account and role changes, locks, quota changes, invitations, membership changes, deletions and registry reloads, with actor, target and time. Its details never hold a sequence, imported data, a password, a token or an e-mail address. | 16 | P | AUTH-13 |
| FR-88 | Keep the existing cross-site write checks (`Origin`, `Sec-Fetch-Site`, JSON-only bodies) for every write in both modes, sign-in and sign-out included. The legacy share-link routes `/v1/runs*` answer 404 in the `public` profile and are unchanged in the local one. | 14 | P | AUTH-14, RBAC-12 |
| FR-89 | Offer screens to sign in, register, verify the address, reset a password, manage the account, manage a project's members and one's invitations, and administer users; show the signed-in name and sign-out; send a 401 to sign-in with a return path that is accepted only when internal; explain a quota refusal; hide what a role cannot do as a convenience on top of the API checks. All new text goes through the translation layer with Vietnamese entries, and the guest demo keeps every label before its number. | 14,15,16,17,18,19 | P | AUTH-15, RBAC-13 |

## 5. Non-functional requirements

Local performance numbers below are **proposed targets, not measurements**. Record the actual computer, database sizes, batch/import sizes, sample counts and date. Do not substitute VPS measurements or historical single-tile tests for v0.2 acceptance.

| ID | Category | Requirement / target | Verify |
|---|---|---|---|
| NFR-01 | Performance | Single-tile server p95 ≤ 300 ms, proposed on recorded local CPU. **Met by `m3-ext4.0-platt-v1`; not met by the LoRA ensemble**, measured at p95 28.1 s per tile with six threads and merged adapters (39.1 s before), recorded rather than hidden. | NF-01, PERF-01/02 |
| NFR-02 | Performance | List a 1,000-residue protein's tiles p95 ≤ 200 ms, proposed. | NF-02 |
| NFR-03 | Usability | Single-tile click-to-heatmap p95 ≤ 1.5 s; job progress remains responsive, proposed. | NF-06, NF-07 |
| NFR-04 | Correctness | API/runner difference < 1e-9 JSON, < 5e-9 ten-digit CSV. | RG-01, RG-02 |
| NFR-05 | Reproducibility | Same normalised input and frozen configuration give identical score arrays; timestamps/IDs can differ. | PB-03, BATCH-02 |
| NFR-06 | Integrity | Hash mismatch prevents scoring and marks health not ready. | UT-09, DEP-01 |
| NFR-07 | Resource bounds | Proposed defaults: 4 KiB single request; 1 MiB batch JSON, 100 peptides or one protein ≤ 10,000 residues; 10 MiB import and 100,000 rows; ≤ 200 paginated items/page. Rate/concurrency bounds are configured and tested locally. | NF-04, NF-05, NF-07 |
| NFR-08 | Input safety | Never execute imported content or interpolate input into paths/SQL; refuse control characters in client-supplied text before it reaches storage; neutralise spreadsheet formula text in CSV exports. | SEC-02, IMP-01, REG-01 |
| NFR-09 | Privacy | No sequences/observations in logs, URLs or telemetry; explicit persistence for saved projects/jobs/imports. The score cache keeps nothing on disk unless the operator configures it, which the installation notes call out; remembered display choices hold ids and options only. In the `public` profile (D-S1): passwords, session and e-mail tokens are stored only as hashes and, like e-mail addresses, never appear in logs or the audit log; an account inactive for 30 days is deleted with every project it owns and their files, after an e-mail notice 5 days before; users can delete their account and data at any time; removing the instance deletes all user data; an administrator sees counts and states, never project contents. | SEC-01, HIST-01, CACHE-03, CACHE-04, UX-06 |
| NFR-10 | Retention | Saved work survives restart until user deletion; deletion cascades to owned files/results. Pending import previews expire and are never mistaken for committed datasets. | HIST-02, HIST-03, IMP-02 |
| NFR-11 | Accessibility | WCAG 2.1 AA target, keyboard paths and non-colour cues. | A11Y-01…04 |
| NFR-12 | Compatibility | Local desktop browser is primary; verify Chromium, Firefox/WebKit and responsive table fallback at 360 px. | NF-08, VIZ-04 |
| NFR-13 | Data rights | Reference licence gates and project-import isolation apply independently. | ETL-03, IMP-02, PUB-01 |
| NFR-14 | Attribution | ClinVar attribution/disclaimer on annotated views and exports. | ANN-01, E2E-06 |
| NFR-15 | Scientific limits | Every score result/export carries domain, event and development-evidence labels, each **before** its number in the document order; comparison does not claim clinical validity. The interface may spell a stored label more readably (`P(ΔPSI ≥ 1)`, "out-of-fold") but snapshots, exports and provenance files keep the stored string unchanged, so a reopened analysis reads as it was saved. | E2E-12, IMP-04, UX-13 |
| NFR-16 | Maintainability | Versioned schema migrations, documented local API/worker/frontend start; no cloud orchestration requirement. | DEP-01 |
| NFR-17 | Verification | Automated tests and recorded coverage; ≥ 85% backend line coverage is a proposed target, not a substitute for acceptance cases. | COV-01 |
| NFR-18 | Resources | Record peak API/worker/browser memory and disk growth under representative jobs/imports; 512 MB API-only is a proposed baseline target, excluding DB/worker. | NF-03, NF-07 |
| NFR-19 | Observability | Request/job IDs, counts/status/duration in structured logs; no biological payload. | SEC-01, BATCH-05 |
| NFR-20 | Local installation | Clean-checkout installation, reference preparation and UC-01…13 on one local instance; no external deployment test. | DEP-01, DEP-02 |
| NFR-21 | Performance | A repeated score of the same tile, model, weights, calibrator and code version is served from cache and is identical bit for bit to a fresh computation; a change in any of those keys is a miss. | CACHE-01, CACHE-02 |
| NFR-22 | Operability | Backup and restore run as one command each on the packaged configuration, with the measured duration and size recorded; a damaged manifest is refused and nothing is overwritten without confirmation. | OPS-01, OPS-02, OPS-03 |
| NFR-23 | Scalability | Several worker containers take items from the queue without processing one twice, cancellation stays correct, and a job's priority and running-item limit are respected. | BATCH-11 |
| NFR-24 | Interface regression | The screens of the review scope keep image baselines updated only on purpose, and axe reports no serious or critical violation in either theme, including with the pointer on a control. | UX-01, UX-11, UX-12 |
| NFR-25 | Compatibility | The local profile is unchanged by the account work: with `DF_AUTH_MODE=local` every case that passed before still passes, the backend and browser suites run in both modes, and an existing route changes its contract only by the 401/403/404 answers documented for `accounts`. | AUTH-01, RBAC-01 |
| NFR-26 | Exposure | The `public` profile publishes only ports 80 and 443 through a TLS proxy with security headers, keeps database, API and workers unpublished, refuses `/v1/admin*` at its entry point, takes secrets only from the environment, and is not exposed to the Internet before the access matrix and the security cases pass. | SEC-07, RBAC-01 |

## 6. Data and interfaces

[db-design.md](db-design.md) holds the schema; v0.3 adds the numbered migrations `0005`–`0008` (seed spread and item duration, saved comparisons, worker heartbeat, job priority), each with a clean up and down on SQLite and PostgreSQL 16. [openapi.yaml](openapi.yaml) is the contract and comes first: a field or endpoint is added there and the client types are generated from it, never written by hand. [api-spec.md](api-spec.md) defines import schema, jobs, retention and exports. [ui-design.md](ui-design.md) defines the local screens, including the result layout and the evidence strip of 22 Nov 2026. Reference ETL is idempotent and provenance-checked; project imports never write `data/` or alter weights.

## 7. Verification and traceability

The FR/NFR tables provide requirement → UC → test links; [test-plan.md](test-plan.md) defines each test ID and expected outcome. A requirement is verified only with a dated result and environment. Historical baseline cases are evidence for their original scope only. Back-to-back tests demonstrate consistency, not independent scientific validation.

Dated results for v0.3: `app/acceptance-system-2026-11-18{,b,c}.{md,json}` (groups 1–5) and `app/acceptance-system-2026-11-22.{md,json}` (the interface review and the gate-policy decision). The last full gate on 22 Nov 2026 gave 353 backend cases passed with 19 skipped on PostgreSQL 16 and 372 on SQLite, 223 unit tests of the interface, 41 browser cases on the mock API including axe in both themes and the 360 px fallback, and the real-backend end-to-end set with both serving models (15 of 15 with `m3-ext4.0-platt-v1`, 14 of 15 with the LoRA ensemble, one case skipped as too slow for it).

**Still unverified, and not claimed anywhere in this document:** the manual accessibility pass (UX-02) has not been performed on the current layout; the supervisor has not recorded the gate-policy decision of 22 Nov; `/security-review` has not been run on this project.

## 8. Risks and handling

| ID | Risk | Handling |
|---|---|---|
| R-1 | Shared model/label error survives numerical agreement | Independent feature checks and separate scientific evaluation |
| R-2 | ClinVar or probability is read as a disease prediction | Event/annotation separation and diagnostic disclaimer |
| R-3 | Whole-protein display hides out-of-domain or unscored regions | Per-tile domain and coverage manifest; no silent averaging |
| R-4 | Batches/history fill local disk or block the browser | Bounded durable jobs, cancellation, paging and explicit deletion |
| R-5 | Import confuses incompatible assays or training observations with validation | Metadata/WT checks, endpoint-specific comparisons, no automatic training |
| R-6 | Old snapshots change when sources/models are updated | Immutable snapshots and explicit reruns |
| R-7 | The default model is read as the better model | The serving model is a recorded decision with its evidence and limits; the comparison screen states that it does not say which model is right; a development ranking licenses nothing |
| R-8 | Seed spread is read as a confidence interval, or a candidate list as an experimental design | The label precedes the number and names what the quantity is not; the candidate list is marked retrospective and development-stage |
| R-9 | An optimisation changes the numbers silently | Parity against a fixed fixture within 1e-5 to keep a model id, otherwise a new id and a fresh evaluation (CON-10) |
| R-10 | A readability change to a label weakens it, or an old snapshot reads differently | The stored strings are never rewritten; the interface spelling is display-only and covered by a test that also asserts the export keeps the stored form |
