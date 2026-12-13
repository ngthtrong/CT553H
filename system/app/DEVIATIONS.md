# Deviations from the design documents

> Scope update 29 Oct 2026: this file documents the **baseline implementation/historical checks**. The accepted first local release now includes projects/history, peptide/protein jobs, ClinVar/reference annotations and experimental import/comparison; those extensions are not implemented by this documentation change. See [current scope](../README.md). The expanded OpenAPI design contains planned operations; old contract/type-check results apply to the baseline only. Public sharing and hosting examples below are legacy, outside current acceptance.


Where the backend differs from, or had to choose beyond, `../openapi.yaml`, `../api-spec.md`, `../db-design.md`,
`../srs.md` and `../test-plan.md`. Nothing in `../` was edited. Written 22 Oct 2026 with the backend.

## 1. Defects and gaps in `openapi.yaml` — **all closed on 22 Oct 2026** (contract and `api-spec.md` edited; see §6)

The table keeps the original findings. The column "Suggested fix" is what was done.

| # | Gap | What the backend does | Suggested fix of the contract |
|---|---|---|---|
| D-1 | `POST /v1/predict` and `POST /v1/runs` list no `400`, but api-spec §5 says a body that is not JSON is `400 INVALID_REQUEST` | Returns 400 | Add `'400'` to both operations |
| D-2 | `GET` endpoints list no `422`, but a malformed accession, a non-integer `tile_index`, a too-short `query` or a bad `limit` are `422 INVALID_REQUEST`; `GET /v1/proteins` without `query` is `400` | Returns 422 / 400 | Add `'422'` (and `'400'` for `/v1/proteins`) |
| D-3 | `PredictRequest` has `additionalProperties: false` and is extended with `allOf` by `/v1/export` (`format`) and `/v1/runs` (`ttl_days`). No instance can satisfy both branches, so a generator such as schemathesis cannot build a request | The server accepts the extra field. `tests/test_contract.py` removes `additionalProperties` from an in-memory copy of the contract | Replace by `unevaluatedProperties: false` on the composed schemas, or write `ExportRequest` and `RunRequest` out in full |
| D-4 | `TILE_OUT_OF_RANGE` is `422` in api-spec §5 (for `predict`) but the overlay endpoints list only `404` | `predict`, `export`, `runs`: 422. `…/measured` and `…/clinvar`: **404** `TILE_OUT_OF_RANGE` | State both in api-spec |
| D-5 | No error code for an unknown route or a wrong method | `404`/`405` with code `INVALID_REQUEST` and the standard body | Add `NOT_FOUND`, `METHOD_NOT_ALLOWED` to the enum, or keep as is |
| D-6 | The `firstCells` example lists only the Zhang source in `data_sources`, although the tile comes from UniProt and the status from the GEO screen | `data_sources` holds the model's training sources **plus** every source used for the request: UniProt for a UniProt tile, the GEO screen for a measured status, ClinVar for the ClinVar overlay (api-spec §6 says "and for any overlay used") | Update the example |

The API test `API-50` (schemathesis over the whole contract, positive and negative generation) now checks the
statuses **listed per operation** (`status_code_conformance`) and that every error body conforms to `Error`; the
in-memory patch of the contract is gone.

## 2. Choices where the documents leave room

* **Unknown request field**: `422 INVALID_REQUEST` with `field: null`. The name is attacker-controlled text and is not echoed (SEC-02).
* **`format` missing** in `POST /v1/export` is `422 INVALID_REQUEST` (field `format`); a wrong value is `400 INVALID_FORMAT`. In `GET /v1/runs/{id}/export` a missing `format` is `400 INVALID_REQUEST`, checked before the token, so nothing about the run is revealed.
* **Share token**: missing or empty ⇒ `401 TOKEN_REQUIRED`; any other wrong token ⇒ `404 RUN_NOT_FOUND` with the same message as an unknown run id; constant-time comparison of SHA-256 hashes.
* **Expired run**: the first read with the right token gives `410 RUN_EXPIRED` and deletes the row (db-design §9, "opportunistic delete"); later reads give `404`. The hourly job removes the rest.
* **`model_id`** that does not match the id pattern is `404 MODEL_NOT_FOUND` (the contract lists no 422 for it). Only `frozen` models with role `effect` serve predictions; `GET /v1/models` lists all registered models, default first.
* **Reference endpoints** (`tiles`, overlays) carry a `provenance` object, which the contract requires to hold `model_id` etc.; it is filled from the default model and the sources of the overlay. If no model is serving they answer 503.
* **ClinVar overlay** answers `503 SERVICE_UNAVAILABLE` when no ClinVar rows are loaded (a deployment may skip ClinVar).
* **Protein search** accepts `[A-Za-z0-9._-]{2,32}`; anything else is 422. Ranking: exact gene, exact accession, gene prefix, accession prefix, then gene symbol and accession.
* **Typed sequences** never look up a stored tile (api-spec §4); a gate model, when one is registered, may still classify them.
* **`usage_daily.endpoint`** holds `METHOD route-template`, the model id is filled only for prediction routes.
* **Access log**: uvicorn's own access log is switched off (`--no-access-log`) because it prints concrete paths, i.e. accessions and tokens; the application logs `METHOD template status ms request-id` only.
* **Rate limiter** and usage counters are in process memory, so the container runs **one** worker. Two workers would each allow the full rate.

## 3. Database (`db/models.py`, migration `0001`) against the DDL of db-design §4

| DDL | Implemented | Reason |
|---|---|---|
| `jsonb` | SQLAlchemy `JSON` (PostgreSQL `json`) | One type for SQLite and PostgreSQL; nothing queries inside the documents |
| `uuid` | `varchar(36)` | Same; the UUID is generated by the application |
| `char(28)` etc. | `CHAR(n)` | Equal. All values have exactly that length, so padding does not occur |
| `CHECK (expires_at <= created_at + interval '30 days')` | Added by the migration **only on PostgreSQL**; SQLite relies on the application (`ttl_days` ≤ 30) | `interval` arithmetic is not portable |
| `CHECK (length = char_length(sequence))` | `length(sequence)` | `length()` exists in both |
| Constraint names | Named by the naming convention `ck_<table>_<name>` | Alembic needs names |
| `bigserial` | `BIGINT` that becomes `INTEGER PRIMARY KEY` on SQLite | Auto-increment on both |

The migration was generated by Alembic and checked against the models: `alembic upgrade head` on SQLite followed by
`compare_metadata` reports no difference, and `downgrade base` works (`tests/test_etl.py` migrates a fresh database for each case).

## 4. ETL

* **Inputs are the derived caches** named in `etl/sources.yaml` (`interim/gps-peptidome-rep1.tsv`, `processed/learning-curve-sat-ext4.0.npz`), pinned by SHA-256 *taken from the local copy*; they detect later change, not original provenance. The FASTA and ClinVar hashes are the ones recorded in `data/README.md` and the manifests.
* **ETL-04** is done on features, not on strings: each of the 92,337 training rows must equal the 180 features rebuilt from the UniProt-derived tile at some (position, mutant) in order. Zero mismatches means tile sequence and numbering agree for all 176 training peptides. It says nothing about the other tiles.
* **New finding for the open question in db-design §3.3** (tile numbering of the screen against UniProt 2026_03): of 19,687 screen rows without a tile, **16,266 have index exactly one above the last full window** of their protein (so the library very probably also holds an end-aligned C-terminal tile), 2,055 are two above, 295 more, and 1,071 belong to accessions that are not in the snapshot. The 482,216 tiles of the product use only full 28-residue windows with step 23 (decision D-4); the C-terminal tile is not served. See the ETL report (`tiles`, `screen_rows_unmatched_reasons`).

## 5. Not verified

* ~~**PostgreSQL**: the migration, the ETL and the API ran only on SQLite. `docker-compose.yml` has not been run.~~ Closed: PostgreSQL suite since 16 Nov (WP8); the whole compose stack ran on 17 Nov 2026 (§12).
* ~~The `web` service builds `./frontend` …~~ Closed 17 Nov 2026 (§12).
* Behind a reverse proxy: `DF_TRUST_PROXY` reads the first `X-Forwarded-For` entry. In compose the `web` container overwrites the header and `DF_TRUST_PROXY=true` (§12); the `vps` profile with Caddy in front is still not exercised.
* NF numbers (`tests/results/latency.json`) are for the development laptop over loopback, not for the reference host (2 vCPU / 2 GB) and not over TLS.
* Free-tier hosting limits, and the database size with ClinVar scope `in-tiles` on a hosted PostgreSQL (the SQLite file is about 450 MB).

## 6. Reconciliation of 22 Oct 2026 (contract brought in line with the implementation)

| Item | Closed by |
|---|---|
| D-1 | `400` added to `POST /v1/predict` and `POST /v1/runs` (and `413`, which the body-size limit returns, to `/v1/runs` and `/v1/export`) |
| D-2 | `422` added to every GET with path or query parameters; `400` and `422` to `GET /v1/proteins`; `503` to the ClinVar overlay (no ClinVar rows loaded) |
| D-3 | `PredictRequest`, `ExportRequest` and `RunRequest` are separate closed schemas (`additionalProperties: false`) that share the property schemas (`Request*`) and the rule `RequestTarget`; no `allOf` extension of a closed schema, so schemathesis builds valid requests and the patch in `test_contract.py` was deleted |
| D-4 | The 404 of both overlay endpoints is described: `UNKNOWN_ACCESSION` or `TILE_OUT_OF_RANGE` (404 there, 422 for `predict`/`export`/`runs`); api-spec §5 lists both |
| D-5 | Kept as is and documented in api-spec §5: unknown route or wrong method is 404/405 `INVALID_REQUEST`, not attached to an operation |
| D-6 | The `firstCells` example and the CSV example list the three sources of the request (Zhang saturation, UniProt, GEO screen) |
| E2E-07 (frontend README) | **Decision: the list comes from the backend.** `ModelCard.not_used_sources` (`source_id`, `name`, `reason`) is generated from `degron_footprint.sources.NOT_USED_SOURCES`, which a test requires to have exactly the ids of `BLOCKED_SOURCE_IDS` (what the ETL refuses to load), so the page cannot disagree with the enforcement. The frontend renders it in a "Sources not used" section; the card Markdown no longer carries it. Tests: `test_api24_models` (backend), `E2E-07` in `flows.test.tsx` (mock) and `real.spec.ts` (real backend) |
| Frontend config | `playwright.config.ts`: the desktop project now ignores `narrow.spec.ts`, which asserts the 360 px table-first layout and failed when run at 1280 px |

## 7. Open item added on 23 Oct 2026: integrate the R3 domain gate

> **Closed on 16 Nov 2026 (branch 2, WP7).** Implemented as below; the table that follows is the original open item.
>
> * `degron_footprint/gate_r3.py` loads the frozen R3 weights (`gate-weights.npz`, SHA-256 `13be4bf1…`) through an
>   application card `models/gate.json` written by the ETL; the R3 files are not edited. Registered as
>   `model_version` `gate-r3-v1` (role `gate`). A card/weights mismatch disables the gate (NullGate), never the service.
> * Tier 1 replaces `psi <= 4.0`: `P = σ(10.187 − 3.275·x)`, in ≥ 0.8 (x ≤ 2.687), out < 0.5 (x ≥ 3.110), else
>   `measured_borderline`. Without a gate a reliable measurement stays `unknown`; there is no 4.0 fallback.
> * Tier 2: `x̂ = counts·coef + intercept` on **raw** counts (run_r3 `fit` returns `b = ȳ − x̄·coef`), `P = σ(8.457 −
>   1.911·x̂)`; the ETL stores it for unscreened scorable tiles, the service applies it to typed sequences.
>   Golden tests (`tests/test_gate.py`) compare features and x̂ with `run_r3.feats` on 503 sequences (max |Δ| < 1e-12)
>   and the cut points with `gate-card.json`.
> * D-5 behaviour as proposed: borderline is scored with `DOMAIN_BORDERLINE`; out-of-domain is refused unless
>   `override_domain`. Jobs pin `gate_model_id` and `gate_sha256`.
> * Measured on the real reference (ETL of 16 Nov, `.data/etl-report.json`): 347,780 reliable screen tiles →
>   88,147 in (25.35 %) / 30,347 borderline (8.73 %) / 229,286 out (65.93 %), matching R3's 26 / 9 / 65 %; the 26,397
>   unscreened scorable tiles → 12,707 / 6,604 / 7,086 (predicted). Of the 176 training tiles, 143 are in, 22
>   borderline and **11 out**: those 11 are refused by default when picked by accession, which follows from the gate
>   (R3 tier-1 precision 0.934), not from a defect.
> * `.data/dev.db` was migrated to `0003` and its reference reloaded with `make etl SCOPE=none` (ClinVar rows kept:
>   2,338,863); the pre-change copy is `.data/backup/dev-2026-11-16.db`.

Experiment R3 ([report](../../research/r3-domain-gate-2026-10-22/README.md), files in `run-kaggle-20261022/`) delivered the gate. What the code must change (not done):

| Item | Today | Needed |
|---|---|---|
| Tier-1 rule `status_from_measurement` (`domain.py`), `etl/load.py` | `psi <= DOMAIN_PSI_MAX (4.0)` on the **screen** PSI | R3 measured specificity 0.20 for that rule. Map through `P = σ(10.187 − 3.275·x)`: in if x <= 2.687, out if x >= 3.110, else borderline |
| `STATUSES`, DB `CHECK`, `openapi.yaml`, `schema.d.ts`, `domain.ts`, mock, tests | no `borderline` | add `measured_borderline` and `predicted_borderline`; new Alembic migration (0001 holds the constraint) |
| Gate loader (`GATE_LOADERS`) | none registered; `gate-card.json` has no `kind` | register a loader and wrap the card in the app's own file (do not edit the R3 files). `x̂ = counts(20 aa + 400 adjacent pairs) · tier2_coef + tier2_intercept`; `P = σ(8.457 − 1.911·x̂)`; cuts x̂ <= 3.700 / >= 4.426. `psi_wt_predicted` is on the **screen** scale, not comparable with 4.0. A golden test against `run_r3.py` is required (the intercept's centring was not checked end to end) |
| Behaviour for `borderline` | undefined | the author's decision (D-5): proposed "score with a warning, refuse only out-of-domain" |
| UX consequence | — | about 26% of screen tiles are in, 9% borderline, 65% out ([proteome-domain-share.json](../../research/r3-domain-gate-2026-10-22/run-kaggle-20261022/proteome-domain-share.json)): with refusal by default, about two thirds of arbitrary UniProt tiles would be refused |


## 8. Workspace schema (migrations `0002`, `0003`) against db-design §11 — 16 Nov 2026

Branch 2, WP2 of [implementation-plan-2026-11-16.md](../implementation-plan-2026-11-16.md). §11 gives entities and
invariants but no DDL; these are the choices made, all checked by `tests/test_workspace_schema.py`.

| §11 / contract | Implemented | Reason |
|---|---|---|
| Cross-project associations must be impossible | Composite FKs `(project_id, job_id)` → `analysis_job`, `(project_id, analysis_id)` → `analysis_run`, `(project_id, dataset_id)` → `import_dataset`; `comparison` therefore carries its own `project_id` | A single-column FK cannot express "same project" |
| `analysis_run.parent_analysis_id` | Plain column, **no FK** | An FK would either block deleting a parent or force rewriting an immutable child; the API reports a missing parent explicitly |
| `job_item` key `(job_id, item_id)` | Adds `ordinal` (unique per job) | Stable manifest order and pagination tie-breaker independent of the item ID format |
| `import_dataset` "new file = new revision" | Unique `(project_id, name, revision)` | Revisions are grouped by display name inside a project |
| Saved runs must not depend on mutable reference rows | `analysis_run`/`job_item` store accession + tile index as data, **no FK** to `tile`/`protein` | A new reference load must not break or alter history (A-6) |
| `analysis_run` immutable | Enforced by the application (no update path); no trigger | Triggers differ between SQLite and PostgreSQL; covered by HIST tests in WP4 |
| `DomainStatus` in `openapi.yaml` has one `borderline` | Two states, `measured_borderline` and `predicted_borderline` (as §7 and plan.md 2.10) | Keeps the measured/predicted origin like every other state; the contract is aligned in WP3 |
| Borderline states in the `tile` CHECK | `0003` rebuilds `tile` on SQLite (in-place `ALTER` on PostgreSQL); downgrade refuses while a borderline tile exists; refuses to run with `PRAGMA foreign_keys=ON` | On SQLite, dropping the old table with foreign keys on would cascade into `measured_cell` |
| Workspace files | `.data/workspace/<project_uuid>/<dataset_uuid>.{csv,tsv}`, path stored relative; `api/workspace.py` accepts only canonical UUIDs and refuses paths (or symlinks) that leave the root | NFR-08; no user text in paths |

Measured on 16 Nov 2026 (SQLite copy of the 453 MB `dev.db`, then PostgreSQL 16.16 in Docker): `upgrade head` then
`downgrade 0001` leaves `protein` 20,431 / `tile` 482,216 / `measured_cell` 92,337 / `clinvar_variant` 2,338,863 rows
unchanged, `PRAGMA foreign_key_check` empty, `integrity_check` ok; on PostgreSQL `upgrade head` → `compare_metadata`
empty → `downgrade base` → `upgrade head`. The original `dev.db` was not migrated.

## 9. Contract changes to `../openapi.yaml` — 16 Nov 2026 (WP3)

Unlike the 22 Oct baseline, branch 2 edits the contract first (A-1 of the implementation plan) and regenerates
`frontend/src/api/schema.d.ts`. Changes on 16 Nov, all still `x-implementation-status: planned` until their WP lands:

| Change | Why |
|---|---|
| `DomainStatus`: `borderline` → `measured_borderline`, `predicted_borderline`; `Warning.code` gains `DOMAIN_BORDERLINE` | §7/§8; the frontend gives both a dotted pattern and an amber warning (ui-design W-2) |
| `Error.code` gains `COMPARISON_NOT_FOUND`, `IMPORT_EXPIRED` | `getComparison` 404 had no code; IMP-02 requires an expired preview to be reported as such |
| `422` on `listProjectJobs`, `listComparisons`, `getComparison` | Invalid `offset`/`limit`/UUID had no declared response |
| `Project.counts {analyses, jobs, datasets}` (required) | The project card of the Projects screen shows them |
| `Job.cancel_requested` | The UI can show "cancelling" before the last running item stops |
| `SavedAnalysis.parent_available` | `parent_analysis_id` has no FK (§8); a deleted parent is reported, not hidden |
| `SavedAnalysisPage.items` → new `SavedAnalysisSummary` (no cells) | `PredictionResult.cells` requires 532 cells; a 50-row history page would carry ~3 MB. The full result is read with `getAnalysis` |
| `Project.deletion_pending` | HIST-03: a confirmed deletion whose file cleanup failed stays visible for a retry instead of being reported as done |
| `400` declared on all 24 workspace operations | Non-JSON bodies (`INVALID_REQUEST`) and bad `format` (`INVALID_FORMAT`) answer 400 as on the baseline operations; schemathesis (API-50) found the gap |

The mock of the 24 operations is `frontend/mock/workspace.ts` (synthetic numbers, in-memory state), tested by
`frontend/tests/workspace-mock.test.ts`.

## 10. Workspace API behaviour chosen in WP4–WP5 — 16 Nov 2026

| Topic | Implemented | Reason |
|---|---|---|
| Malformed path id (`/v1/projects/abc`) | `422 INVALID_REQUEST` with the parameter name, never a lookup | Same rule as `tile_index`; a 404 would hide a client bug |
| Project deletion order | (1) mark `deleting` and cancel jobs in one transaction, (2) remove `.data/workspace/<id>/`, (3) delete owned rows | A file failure is reported (503) and retried; rows are never removed before files, so nothing is orphaned |
| History timestamps | Stored with microseconds, shown to the second | "Most recent first" must hold for two saves within one second |
| Item refused at submission | Inputs that can never be scored (length, letter, unscorable window) become `refused` items immediately | The manifest accounts for every input; a job with only refused items is `failed` without a worker |
| Job state `running` | Only after a worker first claims an item | Refused-at-submission items must not make an untouched job look started |
| Claim | Compare-and-set `UPDATE … WHERE state='pending' OR lease expired`, `rowcount == 1`; PostgreSQL adds `FOR UPDATE SKIP LOCKED` to the candidate select | Correct on both back-ends without `BEGIN IMMEDIATE`; A-4 |
| In-flight item when a job is cancelled or its project deleted | The worker's commit sees the flag and records `cancelled` (or `lost` if the rows are gone); no analysis is written | FR-26, HIST-03: no late writes |
| Pinned model/gate no longer serving | The item fails with `MODEL_NOT_FOUND` / `SNAPSHOT_UNAVAILABLE`; it is never scored with other weights | FR-27 |
| Worker process | `python -m api.worker` (`make dev-worker`); `DF_EMBEDDED_WORKER=1` runs the same loop in a thread of the API for a one-command start | A-2 keeps the process separate by default |
| Body limit | 4 KiB for single predictions as before; 256 KiB for workspace JSON (100 peptides or a 10,000-residue protein) | FR-36 |

## 11. Found and decided during WP9–WP11 — 17 Nov 2026

| Topic | Implemented | Why / evidence |
|---|---|---|
| Cross-site writes (SEC-03, CON-8) | `POST`/`PUT`/`PATCH`/`DELETE` under `/v1/` with an `Origin` that is neither in `DF_ALLOWED_ORIGINS` nor this host, or with `Sec-Fetch-Site: cross-site`, answer `403 INVALID_REQUEST`; JSON bodies must be declared `application/json` (`415`). `403`/`415` added to the contract for those operations | CORS stops a foreign page from *reading* the answer, not from *sending* a write to `127.0.0.1`; a `text/plain` or form post needs no preflight. Clients without these headers (curl, worker, tests) are unaffected. `tests/test_workspace_api.py` SEC-03 cases |
| Migration `0004` | Index on `clinvar_variant.clinvar_file_date` | NF-07 run: `max(clinvar_file_date)` scanned 2,338,863 rows (~290 ms) for every annotated tile; whole-protein jobs took 324 ms/tile, now 54 ms/tile (`tests/results/workspace-performance.json`) |
| Worker commit on SQLite | The commit starts with a compare-and-set `UPDATE` of the owned item, then re-reads the job | A cancellation committed while the worker finished an item could be overwritten (job `partial` instead of `cancelled`); reproduced by `test_cancel_racing_a_live_worker_always_ends_cancelled` (fails 3/3 on the old code, passes on the fix) |
| Model page at 360 px | Tables wrapped in scroll regions; `code` wraps | Found by the new browser × width matrix (`e2e/matrix.spec.ts`), a baseline defect |
| `/` and `/new` | Both render New analysis; the sidebar links `/` | Keeps the baseline routes and e2e flows; `/new?mode=batch|protein&project=` carries ids only |
| Footprint track | Mean of the 19 substitutions per position beside the matrix, same scale as the matrix | Proposed addition (G-4), recorded in `ui-design.md` §12.4b; equals the recomputation within 1e-9 |
| Priority panel (plan 2.11) | Top 5/10/20 by rank within the tile; the "retrospective, development benchmark" label precedes the numbers in the DOM | `plan.md` 2.11 |
| Vitest import test | jsdom gives MSW an empty `File` inside `FormData`; the Vitest case checks the report and the blocking path only | The acknowledge-then-commit path is checked in Chromium (`e2e/workspace.spec.ts`) and against the real backend (`e2e/real.spec.ts`) |

## 12. Docker for every component and the optional LoRA-D model — 17 Nov 2026

| Topic | Implemented | Why / evidence |
|---|---|---|
| Whole stack in Docker | `docker-compose.yml`: `db` (PostgreSQL 16), `api`, `worker` (separate process, A-2), `web` (nginx), `etl` (profile `tools`); `compose.dev.yml`: bind-mounted source, Vite `:5173`, API `--reload` `:8000`, `test` service. Every published port on `127.0.0.1` | User request of 17 Nov 2026 ("move all FE and BE to Docker"). Record: `docker-validation-2026-11-17.md` |
| Defects found when the compose file first ran | `web` published container port 80 but nginx-unprivileged listens on 8080; nginx sent `Host` without the port (`$host`), so the API's same-origin check would refuse writes from `:8080`; `client_max_body_size 8k` for every `/v1/` path blocked saved analyses (256 KiB) and imports (10 MiB); no `worker` service, so jobs never ran; no volume for imported files | Fixed: `127.0.0.1:8080:8080`, `$http_host`, 320 KiB for `/v1/` and 11 MiB for `POST /v1/projects/{id}/datasets`, `worker` service, `workspace` volume. `frontend/tests/security-headers.test.ts` checks the nginx rules |
| `Settings` no longer reads `.env` | `env_file=None` | `system/app/.env` is now the Compose file with container values (`DF_TRUST_PROXY=true`, origins `:8080`); read implicitly it broke `test_sec03_allowed_and_same_origin_writes_pass` on the host and would have trusted `X-Forwarded-For` in a host process. `tests/test_lora.py::test_settings_ignore_the_compose_dotenv_in_the_working_directory` |
| LoRA-D model kind `torch_lora` (WP10) | Frozen, **non-default** effect model; serving code `degron_footprint/lora.py` written from the recipe (not importing `degron_v3`); optional dependencies `requirements-lora.txt`; Docker build argument `WITH_LORA=1` | `plan.md` 2.12. `backend/LORA.md` |
| Calibrator values for LoRA-D | The contract keeps `platt`/`iso`. For LoRA-D `platt` means its three-class logistic calibrator (logistic regression on the raw score); `iso` → `422 INVALID_REQUEST`, field `calibrator` (predict and job submission) | No contract change; the calibrator the research fitted is logistic, there is no isotonic one |
| `DF_DEFAULT_MODEL_ID` | Chooses the model used when a request names none; not serving → registry default kept, reason in `registry.errors`. `/v1/models` and `/v1/models/{id}` report the effective default in `is_default` | Promotion is a serving decision separate from research (`serving_promotion: not_authorized_by_research_execution`) |
| `TRAINING_PEPTIDE` per model | A model may carry its own training set; LoRA-D's bundle lists the 235 W tiles and the warning follows it for typed and stored tiles. The npz model keeps the previous rule (stored tiles among its 176 training peptides) | Without this, a W tile outside the 176 would have been served by LoRA-D without the warning |
| Domain gate | R3 applies to LoRA-D as to the npz model, although LoRA-D was trained on every wild-type PSI (arm D) | Conservative; changing the gate per model would be a scientific decision |
| Latency | LoRA-D p95 39.1 s per tile in Docker (4 CPU threads), npz p95 20 ms; nginx `proxy_read_timeout 300s` for `/v1/` | NFR-01 (300 ms) not met by LoRA-D; recorded, not hidden: `tests/results/latency-lora.json` |
| Fonts blocked by the CSP in the nginx build | `build.assetsInlineLimit: 0` in `frontend/vite.config.ts`: small Fira subsets are files under `/assets`, not `data:` URIs | Found 17 Nov 2026 in the Docker UI check with LoRA-D as default (4 console CSP errors, now 0); the CSP stays strict (no `font-src data:`) |
| Typography and UI pass (17 Nov 2026) | Roboto / Roboto Mono (variable, self-hosted) replace Fira Sans / Fira Code; type-scale and weight tokens; domain banner coloured by status, evidence label in the info tone; grouped matrix toolbar; key–value alignment fix | User request; `../design/ui-ux-pro-max-2026-11-17/README.md`. Scientific colour scales and DOM order unchanged |

## 13. System completion, wave 1 (`plan-system.md`) — 18 Nov 2026

| Topic | Implemented | Why / evidence |
|---|---|---|
| `TRAINING_PEPTIDE` for typed input with the npz model (1.5) | The registry fills the npz model's `training_sequences` from the reference DB (tiles with a measured cell flagged `in_training_set`, 176 in `dev.db`); every model answers from its own set, typed or stored. **Behaviour change:** a typed copy of a training tile is now warned (before: only the stored tile) | plan-system 1.5. `tests/test_lora.py::test_training_peptide_warned_for_typed_input_with_each_model`; `test_api18` expectation updated |
| Default model provenance (4.3) | `Registry.default_source` (`registry`/`setting`/`fallback`); one start-up log line in API and worker; `/healthz` adds `default_model_source`, `default_model_sha256` (contract: optional fields of `Health`) | `system/serving-policy.md`. A default must match a serving decision record; the current `.env` (LoRA-D) has none yet (policy §4) |
| `/v1/models` serving fields (1.1) | `serving`, `not_serving_reason`, `expected_tile_seconds` added to `ModelSummary` (required; `ModelCard` inherits them). Gate rows serve when they are the gate loaded by this process | `tests/test_api.py::test_msel01_*`, `test_api16_models` |
| `expected_tile_seconds` source (1.1) | Plan says "moving average measured in the process". Implemented: mean of the last 20 real model computations in the answering process (cache hits and DB time excluded); **when the process has none, the median `duration_ms` of the last 20 succeeded job items of that model** (worker is another process). The fallback includes the item's DB work, so it slightly overstates | Without it the first LoRA-D request after a restart (≈ 40 s) had no warning. `tests/test_jobs.py::test_batch08_*` |
| Slow-model confirmation threshold (1.1) | 20 s total (`SLOW_SECONDS`); no dialog when the model has no measurement yet | A threshold was not fixed by the plan; 20 s is above any npz job of ≤ 100 peptides and below one LoRA-D tile |
| Prediction cache (1.2) | `degron_footprint/cache.py`: key `sha256(seq · model_id · weights_sha256 · calibrator · CODE_VERSION)` with the **effective** calibrator (omitted = model default); memory LRU (default, 512 entries) / disk (opt-in, `.npz` per key, 0700, atomic replace) / off. Cached arrays are read-only. Stats logged as counts on the usage-flush tick | plan-system 1.2; disk mode stores sequences implicitly — INSTALL.md §6, NFR-09/10. `tests/test_cache.py` |
| Seed spread (1.3) | `Cell.score_seed_sd/min/max` (optional, nullable): always present (null) in new results of the npz model, absent in older snapshots. Plan names `score_seed_sd` only; min/max added because the inspector shows the seed range. Stored in `analysis_cell` **and** `prediction_cell` (share links rebuild identically). CSV exports: three columns after the nine FR-12 columns, empty without seeds | Migration `0005`; `tests/test_seed_spread.py`; export header tests updated |
| Job ETA (1.7) | `Job.eta_seconds` (required, nullable): mean `duration_ms` of the job's last ≤ 20 measured items × (pending + running), **assuming one worker**; null below 3 measured items or when terminal. `job_item.duration_ms` written by the worker at commit (not for cancelled items) | With several workers (plan 4.5) the estimate is pessimistic; revisit then |
| Notification (1.7) | Local `Notification` API only, permission requested on the user's tick, one notification per terminal transition, text = short job id + counts | NFR-09: no sequence or input id in the notification |
| Vitest dialogs | `tests/setup.ts` polyfills `HTMLDialogElement.showModal/close` (jsdom lacks them) by toggling `open` | The real modal behaviour (focus, Escape) is checked in Playwright (`MSEL-02 (mock)`) |
| Real-backend e2e and the rate limit | `real.spec.ts` confirms the slow-model dialog when it appears (not inside the NF-06 timing loop) and MSEL-04 waits for `Retry-After` on 429 | With the npz default the suite is fast enough to hit the service's own reference limit (120/min) after NF-06; the limit is correct behaviour, not relaxed |
| Test on a copy of `dev.db` | `test_whole_protein_windows_match_the_reference_tiles` upgrades its copy to head first | Found in the container run (slow tests are skipped by `test-fast`): the copy was at 0004 |
| Not done in this pass | 2.1, 2.3, 3.5, 4.1, 4.6 not started; serving decision of 4.3 awaits Trọng's confirmation of `serving-decision-2026-11-18.md` | `acceptance-system-2026-11-18.md`, `plan-system.md` §11 |

## 14. System completion, wave 1 continued (2.1, 2.3, 3.5, 4.1) — 18 Nov 2026

| Topic | Implemented | Why / evidence |
|---|---|---|
| Protein footprint (2.1) | `GET /v1/jobs/{id}/footprint` (`JobFootprint`): per tile, the SQL mean of `analysis_cell` per position (probability and raw), protein coordinates, domain status, `training_peptide` from the snapshot's warning codes; **409** while the job is not terminal and for peptide jobs | Plan: "job protein đã xong". Values are means of stored cells, never a cross-tile average (VIZ-01/02) |
| Footprint chart keyboard path (2.1) | The SVG is `role="img"` with mouse click to open a tile; keyboard and screen-reader users use the table view, which has a link per tile | Focusable links inside SVG behave inconsistently across browsers; the table carries the same content (VIZ-03 axe passes) |
| Comparison charts (2.3) | Pure frontend from the comparison rows plus the saved analysis cells (probability of the same substitution); the existing sentence "the calibrated probability is never compared with a ΔPSI measurement" is reworded: it is compared only with the observed **event** ΔPSI ≥ 1 in the calibration chart | Calibration needs the probability; the event matches the model's definition P(ΔPSI ≥ 1). Mock comparison rows now null `predicted_dpsi_raw` for incompatible endpoints, as the backend does |
| Report (3.5) | `GET /v1/analyses/{id}/report?format=html[&download=true]`, `api/report.py`; Viridis by 11 fixed stops (shades may differ slightly from the d3 ramp; values are printed). PDF by the browser's print dialog; **no server-side PDF renderer** | Plan 3.5 keeps the installation small. The route sets its own CSP (`style-src 'unsafe-inline'`, no script, `img-src data:`); the middleware now adds its default API CSP only when a route has not set one |
| Backup/restore (4.1) | `ops/backup.py` (stdlib + docker CLI), `make backup`, `make restore BACKUP=`; Docker workspace volume read/written through a throw-away `postgres:16-alpine` container (already pulled), not through `api` | Works while `api` is stopped. A volume created this way has no Compose labels: `docker compose down -v` does not remove it (found in the round trip; `docker volume rm` needed) |
| Backup round trip on Docker | Done against a separate Compose project `df-ops01` restored from a backup of the live stack, then with both scratch volumes deleted; the live database was never overwritten | Avoids destroying the user's data for a test; content checksums and file hashes identical (`tests/results/backup-roundtrip.json`) |

## 15. Wave 1 closing and wave 2 start — 18 Nov 2026

| Topic | Implemented | Why / evidence |
|---|---|---|
| Visual regression (4.6, UX-01) | `frontend/e2e/visual.spec.ts`: 6 screens × light/dark × 1440/360 px, full page, Chromium, `maxDiffPixelRatio 0.002`, mock API; 24 baselines in `e2e/visual.spec.ts-snapshots/` | Pages without timestamps or random ids; a sticky header overlaps the top of a full-page capture (Playwright artefact, stable between runs). Baselines are rebuilt with `--update-snapshots` after an intended UI change |
| Screenshots (4.6) | `docs/screenshots/` retaken on a scratch copy of `dev.db` with the npz model; new 06b protein footprint, 07b report, 08b comparison charts. `report/assets/screenshots/` not changed | Report figures belong to branch 3. Seed-spread view not photographed: the host API has no PyTorch |
| Found by looking at the new screenshots | Comparison charts printed the same tick label several times on a narrow range and the Bland–Altman y label overlapped its ticks → d3 `tickFormat` and a wider left margin; test "a narrow residual range never repeats a tick label" | 2.3 follow-up |
| Manual accessibility (4.6) | Template `a11y-manual-2026-11-18.md` (keyboard K1–K12, screen reader S1–S6, colour C1–C4) for a person to fill | UX-02 cannot be automated |
| Model comparison (2.2) | `POST /v1/analyses/compare` (save=false → 200, nothing stored; save=true → 201, both analyses in one active project), `GET /v1/model-comparisons/{id}`, `.../export`, `GET /v1/projects/{id}/model-comparisons`; table `model_comparison` (migration 0006). Disagreement = \|P_B − P_A\| (common scale of two models); raw-score agreement by rank first | Plan 2.2. The plan says "danh sách ô bất đồng lớn nhất" without a measure; probability is the only scale two models share. Error code reuses `INVALID_REQUEST` (422, field `analysis_b`) for different sequences instead of a new code |
| "Compare with another model" | Scores the same saved input with the other model as a **new linked analysis** (A-5), then saves the comparison | Comparisons are between stored, immutable analyses, so the second side has provenance too |
| Comparison page at 360 px | Flex items of the figure row may shrink (`min-width: 0`); the heatmap scrolls in its box | Found by the new CMP mock e2e (60 px overflow) |

## 16. Wave 2 — 18 Nov 2026 (2.6, 3.3, 3.4, 4.2, 4.5, 5.1, 5.4)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Candidates (2.6) | `GET /v1/analyses/{id}/suggestions[?compare_with=&format=csv]` (`api/suggestions.py`); thresholds fixed in code: \|ΔP\| ≥ 0.2, seed SD ≥ 75th percentile of the tile within the top 10 %, ClinVar variants of the snapshot with matching reference residue | The plan names the criteria, not their thresholds; they are returned in `criteria` and printed in the CSV |
| Several proteins (3.3) | `JobRequest.proteins` (1–20) in protein mode; item ids `p<k>t<tile>`; coverage version 2 lists one coverage per protein; footprint takes `input_id` | Unknown accession, letters, a too-short protein or another release refuse **that protein** (one item `p<k>t00000`); request-shape errors and the total residue limit refuse the job |
| CLI and client (3.4) | `python -m api.cli`, `api/client.py` (urllib, no new dependency); `--offline` calls the service's own functions in-process | The runtime has no httpx; the notebook is tested by executing its code cells against a live app (no Jupyter in the image) |
| Admin page (4.2) | `GET /v1/admin/status`, `POST /v1/admin/registry/reload`; new error code `LOCAL_ONLY` (403); setting `DF_ADMIN_ALLOWED_NETWORKS` (loopback; compose adds private ranges because the API sees the Docker bridge address of `web`, whose port is bound to 127.0.0.1) | A request is admitted on its client address (X-Forwarded-For when `DF_TRUST_PROXY`); the address check is not authentication |
| Worker heartbeat (4.2/4.5) | Migration 0007 `worker_heartbeat`, written at most every 5 s, stamped on stop; alive = reported within 30 s | Without it the admin page could not tell a stopped worker from an idle one (OPS-04) |
| Priority and running limit (4.5) | Migration 0008 `analysis_job.priority`; claim orders by priority then age and skips jobs with ≥ `DF_JOB_MAX_RUNNING_ITEMS` (2) live items; `JobRequest.priority` "high" can only raise | The running limit is checked in the claim query: two workers claiming at the same instant could exceed it by one (soft limit). The job ETA (1.7) now divides by min(alive workers, 2) |
| Glossary (5.1) | `src/lib/glossary.ts`; "domain gate", "raw score" and "top 10 %" are not in `srs.md` §1.4 and follow the interface texts | Terms are explanations; the limitation labels next to the numbers are unchanged (R-1) |
| Tests and the first-visit guide | Vitest marks the guide as seen in `beforeEach`; Playwright sets the flag in `storageState`; the guide and glossary tests start from an empty storage | Otherwise every test would see the guide |
| Glossary buttons | 44 px hit area with negative margins | The 360 px test requires 44 px targets (NFR-12) |
| Presentation mode (5.4) | Alt+Shift+P; sessionStorage flag only | No conflict with NVDA/Orca default keys (they use Insert/CapsLock modifiers) |

## 17. Wave 3 start — 18 Nov 2026 (1.6 preparation, 4.4, 5.2) and 1.4

| Topic | Implemented | Why / evidence |
|---|---|---|
| Gate policy per model (1.6) | Proposal only: `research/lora-refit-transfer-2026-11-16/gate-policy-proposal-2026-11-18.md` (strata of T, options A/B/C, recommendation A, decision fields empty). **No code change**; R3 stays for every model | Plan 1.6: "không triển khai khi chưa có biên bản" |
| Agreement over time (4.4) | `GET /v1/projects/{id}/agreement` built from the stored `comparison` rows (no new table); flag rule n ≥ 5, ≥ 2 earlier comparable points, MAE > 1.25 × their mean or Spearman more than 0.2 below their mean | The plan leaves "xấu đi đáng kể" open; the rule is returned in `rules` and printed under the chart |
| Shortcuts (5.2) | Single keys v, t, /, ? with an off switch (WCAG 2.1.4); ignored in fields, with modifiers and inside dialogs | Screen readers in browse mode consume single keys first; the off switch covers dictation and focus mode |
| Shortlist (5.2) | Pins in the ranking table (☆/★) and a "Pinned" list; the plan's "shortlist" had no separate UI before (2.11 is the priority panel) | Remembered with filter and sort under `df-view:analysis:<id>` or `df-view:tile:<acc>:<n>`; typed previews never |
| LoRA-D speed (1.4) | `DF_LORA_BATCH`, `DF_LORA_MERGE` (merge W + α/r·BA at load) in `lora.py`, default unchanged; `tests/measure_lora_speed.py` → `tests/results/lora-speed.json` | Step a: the backbone forward is ≈ all of the time; batch size changes nothing measurable; 6 threads ≈ −16 %; merging ≈ −2–3 % with max \|Δ\| 5.0e-6 vs the fixture (≤ 1e-5: same model id allowed). "Compute WT once for all seeds" is not possible: each seed's LoRA changes the backbone. ONNX/GPU (c, d) not done. Target p95 ≤ 15 s/tile **not met** |
| Compose and LoRA knobs (1.4) | `DF_LORA_MERGE` and `DF_LORA_BATCH` passed to the backend containers (defaults: no merge, built-in batch) | Needed for the PERF-01 run in Docker; `.env` unchanged |
| `measure_latency_lora.py` with the cache (1.4) | Each model measured once even when LoRA-D is the default; warm-up on a tile outside the measured ones | Found 18 Nov: with LoRA-D as default the second pass hit the prediction cache (1.2) and overwrote the first (p50 23.5 ms, void); re-measured |
| Several worker containers (4.5) | `docker compose up -d --scale worker=3`: 3 jobs × 12 items finished in 3.1 s (npz), 15/13/8 items per worker, all attempts 1, 36 analyses, no duplicate (`tests/results/workers-scale.json`); scaled back to 1 | Plan 4.5 asks for a run with several real worker containers besides the in-process threads of BATCH-11 |
| Share link hidden in the UI (UI review V-2, 22 Nov) | "Create share link…" removed from Export; privacy copy on New analysis and About no longer mentions share links. Legacy `/shared/:runId` pages and the run endpoints stay, so old links still open | Brings the UI in line with SRS FR-20 (retired) and the thesis text. Tests: Vitest `E2E-11` (no offer; legacy link opens), Playwright `E2E-11` (no button or mention), `real.spec` legacy round trip via `POST /v1/runs` |
| Result layout (UI review V-1, 22 Nov) | The footprint track is drawn inside the heatmap block, top-aligned with positions 1–28; at ≥ 1400 px the cell inspector takes a right-hand column and stays in view (sticky) while the matrix is scrolled. Narrower screens and presentation mode keep the stacked order. Table view keeps the footprint below the table | Workspace UI v2 placed the inspector beside the matrix; the previous layout put it and the footprint below. Clicking a cell still scrolls the ranking table to that row (unchanged, noted as a follow-up). UX-01 baselines updated for About and both result screens |

## 18. Interface review, second fix round — 22 Nov 2026 (plan-system 7.4: V-4, 7.4b, 7.4c)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Scientific labels are rewritten **for display only** (V-4) | `src/lib/labels.ts`: `prettyEvent` (`P(DeltaPSI >= 1.0)` → `P(ΔPSI ≥ 1)`) and `prettyEvidence` (`OOF` → `out-of-fold`), applied by the leaf components (`Heatmap`, `RankTable`, `MatrixTable`, `ScaleToggle`, `FootprintTrack`, `PriorityPanel`, `EvidenceLabel`, `ProvenanceFooter`, `ModelCardPage`, `ModelComparisonView`) | The plan asks for readable typography, not for new labels. The stored strings are part of every snapshot, export and provenance file (A-6, B-5), so they are **not** migrated: a snapshot from 17 Nov still reads back the text it was saved with. The boundary is the leaf component, so no caller can show the stored form. `frontend/tests/flows.test.tsx` keeps asserting the stored `# evidence_label=development OOF benchmark` in the exported CSV (UX-13) |
| Out-of-domain refusal message (V-4) | `api/service.py`: "Use \"Score anyway\" to score it regardless (API clients: send override_domain true)" instead of "Set override_domain to true to score it anyway" | The sentence is shown to the user, who sees a button, not a field. The field name is kept in parentheses because the same message answers API clients. No test asserted the old wording |
| "R3 gate" in the interface (V-4) | New analysis and the batch domain banner say "domain gate" with the glossary `?` (`<Term id="domain">`); the protein preview row is "Domain gate". The glossary entry still explains that the R3 gate is what decides | "R3" is an internal model id; the glossary is where it belongs |
| Shortlist from the inspector (7.4b) | Pinned cells moved out of `RankTable` into `usePinned(persistKey)` (`lib/viewState.ts`), held by `ResultView` and passed to both the ranking table and the matrix inspector; the inspector button is `data-testid="inspector-pin"` | The review noted the main flow (pick a cell → read → shortlist) ended in a different block. One list, one storage key, two places to change it; `RankTable`'s pinned list is now a controlled prop, so its unit harness supplies it |
| Picking a cell no longer scrolls the page (7.4b) | `ResultView` records where a selection came from; `RankTable` takes `scrollToSelected` and only calls `scrollIntoView` for a selection made in the table | Before, every selection scrolled the ranking row into view, which pulled the reader off the matrix. Test UX-11 spies on `Element.prototype.scrollIntoView` (jsdom does not define it, so the test defines and removes it) |
| Colour-bar caption (review §6) | "The bar runs from 0 on the left to 1 on the right" instead of "Darker is more likely"; the same for the seed-spread bar and both `aria-label`s | On the dark theme the dark end of reversed Viridis is close to the background, so "darker" was not a usable cue. **The scale itself is unchanged** (R-2) |
| Ranking density (review §6) | `table.data--dense`: vertical padding `--space-1` from 900 px up | Only about nine rows fitted a screen. Kept at full padding below 900 px, where the pointer may be a finger; the 44 px rule of NFR-12 covers buttons and inputs, which are unchanged |
| Sidebar utilities (review §6) | `.shell__foot .ui-button` is borderless, muted, 0.8 rem, underlined on hover, `aria-pressed` in accent — **`min-height: var(--target)` kept** | They had the weight of a primary action. The 360 px test requires 44 px targets for buttons, so only the paint changed |
| Refusal heading at 390 px | `#refusal-heading { text-wrap: balance; }` | One word fell to the last line (Impeccable `unbalanced-heading`) |
| ClinVar file date | Moved from the muted line under the layer toggles into `ProvenanceFooter` (`clinvarFileDate` prop, from the snapshot when there is one, otherwise from the live layer) | The review asked for it next to the other source versions. The attribution and disclaimer stay beside the toggle, which is the requirement (FR-06) |

## 19. Domain gate policy, option A + B — 22 Nov 2026 (plan-system 1.6)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Gate decision | **Unchanged.** The R3 gate still decides in / borderline / out for every model; there is no `gate_policy` per model and no widened cut. Option C of the proposal stays rejected | The author chose option A + B on 22 Nov 2026 (`research/lora-refit-transfer-2026-11-16/gate-policy-proposal-2026-11-18.md` §5; the supervisor has not recorded it yet). The strata of T show the advantage of LoRA-D over the zero baseline reversing above PSI(WT) 5 |
| Extra warning (option B) | New code `TRANSFER_WEAK_OUTSIDE_DOMAIN` in `degron_footprint/prediction.py`, raised by `warnings_for(..., high_psi_caveat=True)`. `api/service.py` passes the flag when the answering model is in `HIGH_PSI_TRANSFER_CAVEAT_MODELS` (`constants.py`, currently `esm2-35m-lora-d-aa4fc2b7` alone) | The warning is text only: no score, probability, rank or gate decision changes |
| **No new threshold** | The warning fires exactly when the R3 gate did **not** place the tile in the training domain: out (after an override), borderline, unreliable or unknown — `not status.endswith('_in_domain')` | §2 of the proposal states that the intrinsic PSI(WT) of the T peptides and the GPS screen PSI of the R3 gate are not directly comparable (srs.md §2.3). Deriving a new PSI cut from the strata table would be exactly the inference the proposal warns against, so the only threshold used is the gate's own decision |
| Per model, not per kind | A model is listed by id. A future `torch_lora` model inherits nothing | The evidence is a transfer evaluation of one checkpoint; R-8 requires its own serving decision |
| Tests | `DOM-03` in `tests/test_unit.py`: inside the domain the warning list is byte-identical with and without the flag; six out-of-domain statuses each append the code last; without the flag no status produces it | plan-system 1.6: "thêm test `DOM-` cho từng chính sách" |
| Primary button on hover (V-6, found 22 Nov) | `button.ui-button:hover:not(:disabled)` and `button.ui-button--primary:hover:not(:disabled)` in `styles/ui.css` — the `button` prefix added | `button:hover:not(:disabled):not([aria-disabled='true'])` in `styles.css` is (0,3,1) and outranked `.ui-button--primary:hover:not(:disabled)` (0,3,0) on its type selector, so a hovered primary button took the `--soft` background and kept white text: **1.14:1** measured by axe. Now green-700 on white text, **9.94:1**. Pre-existing; the first review round missed it because axe ran with the pointer away from the buttons |
| Disabled buttons (V-7, found 22 Nov) | `background: var(--subtle); border-color: var(--line); color: var(--muted)` instead of `opacity: 0.55/0.6`, in both `styles.css` and `styles/ui.css` | axe flags the label `span` of a disabled button: the span carries no `disabled` attribute, so the WCAG exemption for inactive components does not reach it, and the opacity dropped it below 4.5:1. The explicit tokens give **6.2:1** (light) and **7.0:1** (dark); `cursor: not-allowed` and the `disabled` attribute are unchanged, so the non-colour cues stay |
| Screenshot coverage (7.2) | `docs/ui-review-2026-11-22/capture-round2.cjs` (read-only, mock API): the ten static routes at light/dark × 1440/390, the flows that need data (batch preview, peptide job, protein preview, protein job, protein footprint, inspector + shortlist, import staged, committed dataset, comparison with charts) and a loading and an error state; axe on each | 7.2 asked for the job, import and comparison flows with data and for the narrow screen in both themes, which the first round did not cover. The script retries a scroll because the job pages poll while items finish |

## 20. Interface review, third fix round — 22 Nov 2026 (plan-system 7.4: V-3, V-5)

| Topic | Implemented | Why / evidence |
|---|---|---|
| One evidence strip (V-3) | New `components/EvidenceStrip.tsx` replaces `DomainBanner`, `WarningList` and `EvidenceLabel`, which are **deleted**. The test ids `domain-banner`, `override-banner`, `warning-list` and `evidence-label` are kept on the rows inside it, so the ordering and content assertions of the existing tests still apply | The review measured four to five banners of equal weight before any number; readers start skipping them. Rules W-1, W-2, W-3, W-5 and W-7 are each still rendered, in the same order, before the scores (R-1) |
| Not printing the domain message twice | The `message` of the domain is suppressed only for `measured_unreliable` and `unknown`, and only when the matching warning (`DOMAIN_UNRELIABLE`, `DOMAIN_UNKNOWN`) is present | For those two statuses the message restates the warning and holds no number. For borderline and out-of-domain it carries the screen PSI and the gate id, so it stays. Two unit tests assert both directions |
| Evidence in two places | The strip states the evidence kind and the event; the provenance footer keeps the full record, including those two fields | FR-14 lists event and evidence among the facts the record must contain, so they cannot be dropped from the footer. The author's decision of 22 Nov is "keep both, no repeated content": the footer does not repeat the warning sentences, and the strip does not repeat the hashes, versions or disclaimers |
| New analysis (V-5) | `.tabs--segmented` inside one `.card`; the typed-sequence warning is a one-line `.input-card__note`; the privacy sentence moved after the Predict button; `model-not-serving` became a collapsed `<details>` keeping its test id and text | The review found two tiers for one question, the retired-model note mid-flow and Predict below the fold at 1440×900. The `role="tab"` pattern is unchanged because four test files and three e2e specs address those controls as tabs — and the pattern itself was not the problem |
| Narrow screens | No layout work beyond NFR-12 | The author's decision of 22 Nov: 360–390 px only has to hold, not to be optimised |
| Vitest timeout (22 Nov, round 3) | `testTimeout` 20 s → 40 s in `vite.config.ts` | `presentation`, `seed-spread` and `shortcuts` each render the 532-cell result page several times. They finish in 5–8 s when their file runs alone, and timed out at 20 s when several result-page files ran in parallel on a loaded machine — the same full run gave 220/220, then 5 failures, then 3, by load alone. Nothing in them waits on a network or a timer, so the extra time only covers scheduling. After the change: 223/223 |
| `real.spec` evidence assertion (22 Nov, round 3) | `EVIDENCE_STORED` (as the service stores it) and `EVIDENCE` (as the interface spells it) kept apart; the CSV test now asserts `# evidence_label=<stored form>` verbatim | The test read `evidence_label` from the API and looked for it on screen, which UX-13 deliberately changed (`OOF` → `out-of-fold`). It failed **only with npz as the default**, because the LoRA-D label contains no "OOF" — so the LoRA-D run had passed and hidden it. The new CSV assertion makes UX-13 evidence on the real backend, not only on the mock |

## 21. Security review of 22 Nov 2026 (plan-system H-1) and the one fix it required

| Topic | Implemented | Why / evidence |
|---|---|---|
| Admin boundary under a public proxy | The `vps` profile's Caddyfile now declares `@admin path /v1/admin*` and `respond @admin 403` **before** `reverse_proxy web:8080` (`docker-compose.yml`). New tests `SEC-06` in `tests/test_deploy_config.py` read the compose file and fail if a service publishes a public port without that block, if the block moves after the proxy, if `web` stops being bound to loopback, or if `api`/`worker`/`db` start publishing a port | The review found that the admin allow-list cannot be a boundary behind a proxy chain: the API sees the address of `web`, `web` sees the address of the public proxy, and both are private whoever the original client is, so `DF_ADMIN_ALLOWED_NETWORKS` (which compose widens to the private ranges for exactly that reason) would admit every request from the internet. `/v1/admin/status` leaks instance state and `POST /v1/admin/registry/reload` is a state-changing action, neither behind any authentication (CON-8). The profile was documented but never deployed, so nothing was exposed in practice |
| Rejected fix: read the peer address instead of `X-Forwarded-For` | **Tried and reverted.** `scope['client']` is the `web` container for every browser request through nginx, and the Docker gateway for a host request, so it does not distinguish a local client from a remote one either; it also breaks the behaviour `OPS-06` encodes | Worth recording because it is the obvious fix and it does not work. The boundary has to be the entry point, or a real role model (plan-system §6d) |
| Everything else in the review | No change needed. Paths are built from canonical UUIDs with a containment check; every array load passes `allow_pickle=False` and the exporter uses `torch.load(..., weights_only=True)`; registry and source files go through `yaml.safe_load`; subprocess calls take argument lists; the HTML report escapes every interpolated value and is served under `default-src 'none'` with no `script-src`; the SPA has no `dangerouslySetInnerHTML`; CORS lists its origins with credentials off; `exports.safe_cell` neutralises spreadsheet formula text in the user-supplied cells | Recorded so the next review does not repeat the work |
| Noted, not a finding | Saved analyses, jobs, datasets and comparisons are addressed by flat top-level ids with no owner scoping in the query. With one trusted operator (CON-8) nothing crosses a trust boundary, but **every one of those lookups needs an owner filter inside the query** before plan-system 9.3 ships, or each becomes an IDOR | The `RBAC-` matrix of 9.6 must enumerate these routes individually |

## 22. Pha 0 quality items — 22 Nov 2026 (plan-system H-2, H-3, H-6)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Project hooks (H-2) | `.claude/settings.json` with `.claude/hooks/guard-protected.py` (PreToolUse on Write/Edit/NotebookEdit) and `.claude/hooks/after-edit-checks.sh` (PostToolUse, async). The guard refuses an edit under `data/raw/` or `output/official/`, an edit of `system/app/.env`, and an **assignment** of `DF_DEFAULT_MODEL_ID` in a `.py`/`.ts`/`.tsx`/`.cmd`/`.sh` file; a comment or a log line that merely names the variable passes. The post-edit hook runs `ruff` on the edited Python file and `tsc` for the frontend, printing only on failure | tip A-4: a rule that must hold belongs in a hook, not only in CLAUDE.md. `jq` is not installed on this machine, so the guard is Python read with `python3 -I`. Eight payloads were piped through it (four denials, four allowances) and the live hook was proved by an attempted write to `data/raw/`, which it refused. The guard allows anything it does not understand: a crashing guard must not stop work |
| Traceability tests (H-3) | `tests/test_traceability.py`: `TRACE-01…05` read `srs.md` and `test-plan.md` and assert that every requirement names a test, every cited test id is defined, every cited requirement exists, every named use case exists, and the plan's header ranges match the SRS | The 22 Nov pass by hand found `DOM-03`, `UX-01` and `UX-02` in use with no definition. Running the new tests immediately found two more gaps: **NFR-12** said "E2E matrix" and **NFR-17** said "Local test report" — prose, not ids. Added `NF-08` (browser × width matrix) and `COV-01` (dated coverage) to the plan and pointed the two NFRs at them. The tests deliberately do **not** assert that a test id has a dated result; only an acceptance record can say that |
| Scientific golden samples (H-6) | `tests/test_golden_sample.py`: `GOLD-01…04`, ten cases on the synthetic tree — training peptide named, out-of-domain refused with no cells, override marked unsupported, unreliable measurement always warned, predicted status never presented as measured, 28 × 19 non-wild-type cells agreeing with the tile sequence, and every result carrying domain, event, evidence, weights hash and disclaimer | These invariants existed inside larger functional tests; gathered small and readable they are what a reader of the thesis can check. Writing them corrected one of my own assumptions: the `minidata` docstring calls tile 5 of P12345 "unknown", which was true **before** the R3 gate was integrated — it is now `predicted_in_domain`. The test asserts the invariant that holds either way and says so in its own docstring |

## 23. Project package — 22 Nov 2026 (plan-system 3.6)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Format | `api/package.py`: a `.zip` holding `manifest.json`, `project.json`, `analyses.json`, `jobs.json`, `datasets.json`, `comparisons.json` and `files/<n>.csv`. The manifest carries the format version, the schema revision, the code version, the counts, the model id and weights hash of every analysis, and the SHA-256 and length of every other entry | The plan asks for metadata, snapshots, jobs, datasets with their files, a SHA-256 manifest and the schema version. One JSON file per kind keeps the archive readable with an ordinary zip tool, which matters for a package meant to outlive this code |
| No weights | Nothing under `models/` travels; `DATA-06` asserts no `.npz`, `.pt` or `.safetensors` is in the archive | Plan 3.6: they are rebuilt by the receiving ETL, and the manifest's model id + hash let it check it holds the same model |
| Import creates a new project | `restore()` inserts a new `project` row and regenerates **every** identifier, keeping a map so lineage inside the package (`parent_analysis_id`, both comparison kinds) is re-pointed at the new rows | Plan 3.6: "luôn tạo dự án mới (không ghi đè)". Regenerating ids is what makes a package importable into the very instance that produced it, where the original ids still exist |
| What is refused before anything is written | `read()` refuses a body that is not a zip, a missing or unparsable manifest, another format version, another schema revision, an entry the reader does not accept, an entry name holding `..` or a leading `/`, a listed entry the archive does not contain, and any entry whose bytes do not hash to the manifest value. It also refuses more than 5,000 entries or more than 512 MiB uncompressed | DATA-07 covers nine of these. The entry allow-list and the size caps are there because an uploaded archive is untrusted input: nothing is extracted by name from the archive itself, only names the manifest lists and the reader recognises |
| Why a staged dataset does not travel | Only `state = 'committed'` datasets are exported (`DATA-06b`) | A staged preview is not project history (NFR-10) and expires; carrying one would import something the receiving instance would then expire |
| Reported rather than imported | An analysis or job whose model is not registered here, an analysis whose model id matches but whose weights hash differs, a dataset whose file is absent or does not match its committed hash, and a comparison either side of which was skipped | `model_id` is a foreign key, so an unregistered model cannot be imported at all; a differing weights hash means the numbers would not be reproducible, which is the point of the package. Each one appears in `skipped` with a reason, and the interface prints a sentence for it, never the bare code |
| Timestamps | `created_at`/`updated_at` of the imported rows are the time of the import; the original times stay inside the exported JSON | The new rows are new here. A job's `started_at`/`finished_at` are kept only as "it had one", and `cancel_requested` and the lease fields are not restored at all: they are operational, not history |
| `parse_multipart` now takes the fields it must find | `fields=('file',)` for the package; the dataset import still requires `file` and `metadata` | The package has no metadata part. The function kept its old default, so no caller changed behaviour |
| Mock API | The mock does not build a real zip: it hands out a JSON stand-in labelled `application/zip` and reads back only what it produced, refusing anything else the way the real import does | Its numbers are synthetic and the archive format is covered by the backend tests. This keeps the interface drivable end to end in `dev:mock` and in Playwright |
| The successful round trip is a Playwright test, not a Vitest one | `frontend/e2e/workspace.spec.ts` "DATA-06 project package round trip" | Found while writing the tests: in this jsdom + undici environment a file chosen through an `<input type="file">` arrives at the server with an **empty** body, so no package can travel there at all. Vitest keeps the export file name, the dialog wording and the refusal; the round trip needs a real browser |

## 24. Versioned reference data — 23 Nov 2026 (plan-system 3.2)

| Topic | Implemented | Why / evidence |
|---|---|---|
| Two snapshots at once | Migration `0009`: `clinvar_snapshot` (one row per loaded file) and `clinvar_variant.snapshot_id`, primary key `(snapshot_id, variation_id)`. A partial unique index allows exactly one `active` row | The plan asks for a new file loaded **beside** the old one. The old primary key made that impossible: one `variation_id` could exist once |
| Activation is a flag | `--clinvar-activate <id>` flips `state`; no variant row moves | On the real reference the active snapshot holds about 2.3 M rows. Copying them to switch files would make an update an operation nobody dares run |
| The default is still to activate | `python -m etl.load …` activates the file it loads, as before. `--clinvar-keep-active` loads it as `available` and only compares | A first ETL run on an empty instance must serve what it loads, or nothing would be annotated. Keeping the old default means no existing runbook changes |
| What "not loaded" now means | `clinvar_file_date()` reads the **active snapshot**, not `max()` over the table | Found by an existing test: deleting every `clinvar_variant` row used to give 503 `SERVICE_UNAVAILABLE`. Now that is "a file is loaded and holds nothing for this tile", which is a different answer. The test was split: no snapshot → 503; a snapshot with no variant in this tile → 200 with an empty overlay |
| The difference is counted, not estimated | `repository.clinvar_difference()` compares the two snapshots by `variation_id`: added, removed, reclassified, unchanged, with a sample of up to 20 of each and a `truncated` count. The ETL has the same function for its report | DATA-05 asserts the numbers against a direct SQL count, so a change to either side shows up |
| Scope is shown beside the numbers | Every snapshot records the `--clinvar-scope` it was loaded with, and the interface says so when two snapshots were loaded with different scopes | Comparing a file loaded `in-tiles` with one loaded `all` would count a difference of **what was loaded** as a difference of what ClinVar says |
| Activation is not offered in the interface | The About page shows the versions and the difference and says activation happens in the ETL | It decides what every later analysis is annotated with — the same reason plan-system 4.2 keeps ETL and deletion off the admin page |
| Saved analyses | Untouched: the overlay of an analysis lives in `analysis_run.annotation_snapshot`, written once. DATA-04 asserts the stored overlay, the CSV export and the HTML report are unchanged after a newer file is activated, and that a variant only the newer file holds never appears in an analysis saved before it | A-6, FR-22. This is the rule that makes updating the reference safe at all |

## 25. MaveDB score set by URN — 23 Nov 2026 (plan-system 3.1)

| Topic | Implemented | Why / evidence |
|---|---|---|
| It maps, it does not import | `api/mavedb.py` builds a file in the project-import schema; the endpoint then calls the **same** `importer.validate` and staged-preview path an uploaded file takes, and the commit stays the user's explicit step | Plan 3.1: "ánh xạ sang schema import hiện có, giữ nguyên quy trình kiểm tra và xác nhận trước khi lưu" (FR-28). Nothing about a MaveDB dataset is trusted more than a hand-made file |
| Declared incomparable | `compatibility: other`, `endpoint: mavedb_score`, units "score of the score set (arbitrary)" | A MaveDB score is its own assay's score on its own scale. Declaring it comparable would pool two endpoints (FR-30); `DATA-03` asserts the comparison reports matched rows but **no** MAE or Spearman |
| Offline is the default path | A set in `data/raw/mavedb` is read from disk (`DF_MAVEDB_DIR`); reaching MaveDB is `DF_MAVEDB_FETCH`, **off** by default, and sends the URN alone | R-3, CON-11. `DATA-02` makes any network call fail the test, so the refusal is proved to happen before a request, not after one |
| Only a URN is accepted | `parse_urn` takes `urn:mavedb:<8 digits>-<id>-<n>` and nothing else; the file name on disk is derived from the URN, so no caller-supplied text reaches a path | A URL would be an SSRF surface and a path a traversal one. Six spellings are refused in `DATA-02c` |
| One variant can give two rows | Tiles overlap by five residues, so a position in the overlap is emitted for both tiles with its own within-tile position | Same rule as everywhere else in this application: overlapping windows are never merged (FR-25, VIZ-02). `DATA-01` asserts both rows exist and are not merged |
| A variant the reference contradicts is dropped and counted | `reference_mismatch` in the report; the row is not emitted | MaveDB positions are on the score set's own target, which need not equal the loaded UniProt sequence. Guessing an offset would silently move every score. The count is shown in the interface, so a set that maps badly is visible rather than quietly small |
| Only a single missense substitution is read | Synonymous (`p.Met1=`), stop (`p.Met1Ter`), multi-variant (`p.[…;…]`) and nucleotide (`c.…`) forms are counted by reason in `skipped` | The model is evaluated for one substitution of a 28-residue tile (SRS §1.3); a stop or a double mutant is not that quantity. On the real `urn:mavedb:00000013-a-1`: 4112 read, 157 not a single missense, 140 non-standard residue, which sums to the 4409 the set declares |
| A missing score keeps a reason | `observed_value` empty with `missing_reason` "reported without a score in the score set" | api-spec §6: a missing value is never read as 0 |
| Rights travel with the data | The staged metadata records the URN, the licence from the score set, both file hashes and when and from where it was read; `rights_note` states it is project data, not reference data, and not used for training | NFR-13, R-7. The 26 prepared sets are all CC0 |
| Mock API | One prepared URN answers; anything else is refused with the real wording. The mock routes it through its own import path, so the staged dataset is produced the same way as an upload | Its numbers are synthetic; the mapping has backend-level evidence |

## 26. Extended annotation layer, UniProt features — 23 Nov 2026 (plan-system 2.4)

| Topic | Implemented | Why / evidence |
|---|---|---|
| **The releases do not match, and that governs the whole section** | The features are UniProt release **2026_04** (the only one the API serves); the sequences this service is built on are **2026_03**. The ETL reads the 2026_04 FASTA beside the GFF and loads a protein's features only where its sequence is byte-for-byte identical to the one already loaded | A feature coordinate means something only against the sequence it was curated on. On the real reference 20 428 of 20 431 proteins are identical, 1 changed and 2 are absent from the newer release — so the restriction costs almost nothing and removes the whole class of silently-shifted annotations |
| Two rejected alternatives | (a) fetching the 2026_03 features from UniSave — about 20 000 single-accession requests; (b) dropping the section | Both were worse than loading 99.99 % of the data under a rule that can be stated in one sentence |
| Nothing is ever realigned | No offset is computed, no coordinate is trimmed to fit. A feature positioned outside the served sequence is dropped and counted in `feature_outside_sequence` | That counter is **not** hypothetical: 41 of 163 481 features are positioned on an isoform rather than the canonical sequence, mostly phosphosites. Clamping them to the last residue would put a phosphosite on a residue that does not carry it |
| "Not comparable" is a state, not an empty list | `feature_protein_excluded` names each skipped protein with `sequence_changed` or `absent_from_feature_release`; the overlay answers `sequence_not_comparable`, distinct from `no_match`, `source_unavailable` and `mapping_unavailable` | Drawing an empty layer for a protein nobody could annotate reads as "these residues carry nothing", which is the opposite of what is known. `ANN-03c` asserts the distinction through the API and `tests/uniprot-features.test.tsx` through the interface |
| Which kinds are loaded | `Modified residue`, `Cross-link`, `Region`, `Motif`, `Domain`, `Compositional bias` — 163 440 rows. Secondary structure (`Helix`, `Beta strand`), `Natural variant`, `Mutagenesis` and the rest are skipped and counted | The plan names the first four; `Domain` and `Compositional bias` were added because a degron sits in or beside them. Secondary structure would triple the table for something the matrix does not speak about |
| Versioned like ClinVar | Migration `0010` gives `feature_snapshot` the same shape as `clinvar_snapshot`: a newer release lands beside the one in use, exactly one is `active`, and `--features-activate` flips the flag. `--features-snapshots` lists them | Same reason as §24, and `ANN-04f` asserts the same rule: activating a newer release leaves a saved analysis and its export byte-identical (A-6, FR-22) |
| No listing endpoint and no activation in the interface | The snapshots are listed by the ETL (`--features-snapshots`), not over HTTP | Nothing in the interface needs the list, and activation decides what every later analysis is annotated with — the same line §24 draws for ClinVar |
| The layer is optional | `--features auto` loads it when the registered GFF is on disk; an instance without it answers `503 SERVICE_UNAVAILABLE` on the overlay rather than an empty one | An existing deployment keeps working unchanged until its operator loads the file (`ANN-02b`) |
| Attribution | UniProt is CC BY 4.0: the attribution sits beside the toggle before the layer is used, under the track with both releases, in the cell card when a feature is named, in `provenance.data_sources`, in the saved snapshot and in the CSV header (`uniprot_features_state`, `uniprot_feature_release`, `uniprot_reference_release`, `attribution`) | Rule W-6 and FR-66. The export carries the state even when it is `sequence_not_comparable`, so a file cannot be read as "nothing is annotated here" |
| Drawn as numbered lanes, not colours | One lane per kind beside the footprint, sharing the matrix row height; a legend under the matrix resolves the numbers, and the hover title and a visually-hidden table carry the full kind, note and evidence | ui-design §5: a class is never told apart by colour alone. The lane must also stay about as wide as its band, or the track no longer fits beside the matrix and the rows stop lining up with the positions they describe |
| One layout change outside this feature | The inspector column now starts at 1440 px instead of 1400 px and its minimum is 14 rem instead of 16 rem | With a third column of tracks the matrix row needed those pixels at 1440 px, which is the width UX-01 captures. Below 1440 px the inspector goes under the matrix, as it already did on a narrow screen. Measured at 1366, 1400, 1439, 1440, 1512 and 1920 px: the tracks stay beside the matrix at every one |
| gnomAD and ELM/MetaDegron are still not loaded | Allele frequencies were not taken (licence not established) and ELM-derived motifs keep `redistribution_ok: false` | R-6. Recorded in `data/README.md` and db-design §6 so the question is not reopened by guesswork |

## 27. Predicted structure viewer — 23 Nov 2026 (plan-system 2.5)

| Topic | Implemented | Why / evidence |
|---|---|---|
| **Viewer: 3Dmol.js, and the policy did not move** | The plan left the choice open "after checking the CSP". 3Dmol 3.0.0 (BSD-3) contains **no WebAssembly at all**; its only `new Worker` is the surface worker built from a blob URL, and `GLViewer` falls back to synchronous generation when it is absent — this application never draws surfaces. Mol\* was rejected: its shipped viewer bundle calls `WebAssembly.instantiateStreaming` and the package is 99 MB unpacked | The risk clause of plan 2.5 was "if the CSP must be loosened, record it and consider dropping the feature". It did not have to be: `script-src 'self'`, no `unsafe-eval`, no `wasm-unsafe-eval`, no `blob:`. Verified in a real browser against the served policy — zero CSP violations and zero page errors (`VIZ real` in `e2e/real.spec.ts`). SEC-03 would have caught a weakening anyway: its regex rejects even `'wasm-unsafe-eval'`, because the string contains `unsafe-eval` |
| Loaded only when asked | `await import('3dmol')` inside the open handler, so the library is a separate chunk that a result page never downloads | It is by far the largest dependency here, in an application that refused to add a charting library for 2.3 |
| **The sequence rule, again** | A model is served only when it is a **single full-length** entry whose sequence is byte-for-byte the served one. The manifest stores the SHA-256 of that sequence and the API re-checks it against the sequence it serves **now** | Identical in spirit to 2.4: a residue number means nothing without the sequence it was assigned on. Here the failure would be worse than a missing overlay — a coloured ribbon is persuasive, and a one-residue offset would look perfectly plausible. `VIZ-05c` proves a manifest that claims `usable` but records another sequence serves nothing |
| What the API answered instead of a model | `not_prepared`, `absent_from_alphafold`, `sequence_not_comparable` (covering both "another sequence" and "only part of it") and `source_unavailable`, each with its own sentence | An empty viewer would read as "this protein has no structure", which is false in every one of those cases |
| Proteins predicted only in fragments | AlphaFold offers no `AF-<acc>-F1` covering the whole chain for very long proteins; those are refused with their own wording rather than stitched | Joining fragments invents coordinates. Three of the 176 prepared proteins are in this class (4 600–6 900 residues) |
| **An isoform is not a fragment** | The API returns the canonical entry **and one per isoform** (`AF-<acc>-2-F1`, …). The first version of the download script read a multi-entry answer as "fragmented" and rejected the protein; it was selecting on the count instead of on `entryId` | Caught on the first trial run, when three of the first three proteins were "fragmented". Had it not been caught, the prepared set would have been nearly empty and the feature would have looked useless rather than broken |
| Models are files, no migration | `data/raw/alphafold-<date>/` plus a manifest; one `data_source` row from `sources.yaml` | db-design §10h. Nothing queries structures across proteins, so a table would add a migration and a second home for the truth |
| The licence gate covers them | The manifest is a registered source file, so the ETL hashes it and refuses a snapshot that may not be redistributed, exactly as for every other source | `VIZ-05i` (blocked source aborts the run), `VIZ-05j` (hash verified, row written, the viewer's attribution comes from that row), `VIZ-05k` (a tampered manifest stops the run) |
| Attribution from the register, not the code | The router reads the `alphafold-*` row of `data_source`; the constants in `structures.py` stand in only for a deployment whose ETL predates the source | The first draft hard-coded the attribution in the router. Reading it from the register is what makes the About page list it without a second edit |
| Offline first, network off | `DF_ALPHAFOLD_FETCH=0` by default; the fetch path sends one accession, identifies the **program** (`degron-footprint/0.1`) and refuses both a non-accession and a model URL pointing anywhere but AlphaFold's own files | R-3 and CON-11, the same shape as MaveDB in §25. `VIZ-06b` fails the test if any outbound call is made while answering; `VIZ-06d`/`VIZ-06e` cover the refusals |
| The API container still sees no checkout | The prepared directory is bind-mounted read-only at `/srv/structures`; `ALPHAFOLD_DIR` in `.env` names the snapshot | The api service deliberately has no access to `data/`. A later snapshot is a change of `.env`, not of `docker-compose.yml` |
| Two bugs found by looking at the picture | (a) the colouring effect read a **ref** that is set inside an async import, so it ran once with no viewer and never again — the model rendered entirely grey; (b) the pLDDT bands were selected with `properties: {b: {gte: …}}`, which is not how 3Dmol selects a B-factor, so that colouring did nothing. Both now use one `colorfunc` per mode | Neither failed a test: the unit tests assert `residueColors`, which was correct all along, and jsdom has no WebGL. They were found by rendering a real 2 MB model in a browser and **looking at it**. The browser case now asserts a painted canvas, but a screenshot review is what caught these |
| Colour conventions | The tile takes the matrix's own scale (viridis for probability, PuOr for the raw score); pLDDT uses AlphaFold's own four bands with their published colours and a legend | A reader who has AlphaFold's colours in mind must not be shown different ones for the same quantity |
| Label | "A model predicted by AlphaFold, not an experimental structure; a region with pLDDT below 70 is not reliable" sits above the viewer, before it is opened | Not decoration: **54 of the 164** prepared models have a global pLDDT below 70 |

## 28. Nhóm 10 — sửa theo lượt dùng thử — 23–24/11/2026 (plan-system §6e)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| **Lớp `.label` chưa bao giờ có luật CSS** | Thêm luật trong `ui.css` **và** `{' '}` trong JSX ở 12 chỗ / 7 tệp | Chỉ sửa CSS là chưa đủ: `innerText` vẫn nối thành "WarningThis tile…", nên trình đọc màn hình đọc một từ. Khoảng trắng thuộc về DOM, không chỉ thuộc về stylesheet. Bắt được khi **đo** chữ trên trang, không phải khi đọc mã |
| Gấp chữ dài vào "?" | `Explain` dùng đúng cơ chế a11y của `Term` (aria-expanded/controls, Escape trả focus, click ngoài đóng); áp cho thang màu, export, khung cấu trúc, banner Top 10 | Người đọc chỉ phải học **một** control. `UX-16` kiểm cả hai chiều: đã gấp thì `not.toBeVisible()`, nhưng mở được bằng bàn phím — `toHaveTextContent` **không đủ** vì nó pass cả với nội dung `hidden`, đúng kiểu lỗi mà tính năng này có thể tạo ra |
| Chữ bắt buộc **không** bị gấp | Trạng thái miền, cảnh báo, nhãn evidence, giới hạn trên bảng xếp hạng, nghĩa vụ ghi công ClinVar/UniProt và khối provenance giữ nguyên ngoài sáng | R-1, W-2, W-5, W-6, và `ui-design.md` §200 ghi provenance là "always visible". Mức giảm đo được vì thế là **30 %**, không phải 33 % như tiêu chí đặt ra: phần bắt buộc chiếm 627/947 ký tự còn lại. Phần được phép rút giảm **−64 %** |
| **Lớp UniProt: dữ liệu đúng, hiển thị sai mục đích** | Feature phủ trọn tile → một dòng tóm tắt dưới ma trận; chỉ vẽ band cho feature chiếm một phần tile; cũng loại khỏi mô tả từng ô | Band chỉ có nghĩa khi nó **chỉ ra được vị trí**. `P04637` tile 10 trả 5 feature mà cả 5 là Region phủ trọn tile; tile 11 trả 7 thì 4 phủ trọn. Sau khi sửa, tile 11 còn **3 band** đúng chỗ 1–6, 11–18, 26–28. Bảng ẩn vẫn giữ **đủ** feature, nên không mất dữ liệu |
| Chi tiết ô: "đang vẽ" ≠ "đã biết" | `knownClinvar`/`knownFeatures` truyền vào `Heatmap` không phụ thuộc công tắc lớp; thẻ nói rõ lớp nào **chưa từng tải** thay vì ngụ ý residue không có gì | Người đọc bấm một ô có biến thể gây bệnh mà không biết, chỉ vì quên bật lớp. Không phát sinh request: query vẫn `enabled` theo công tắc, chỉ dữ liệu **đã có** mới được dùng |
| Tìm kiếm dự án chạy ở server | `q` + `sort` trong contract trước, rồi `workspace_store.list_projects`; `ilike` với `escape` nên `%`/`_` là ký tự | Lọc trên trang đã tải sẽ không tìm thấy dự án ở trang sau — đúng thứ người dùng cần khi có nhiều dự án. `total` đếm số khớp chứ không đếm tổng |
| Không dùng `autoFocus` | Đặt focus bằng ref trong `useEffect` khi người dùng **bấm** "New project…" | `jsx-a11y/no-autofocus` từ chối prop này; tắt luật để lách sẽ là sửa thước đo thay vì sửa việc. Focus sau một hành động của người dùng là cách đúng |
| Ảnh chuẩn làm mới bằng `--update-snapshots=all` | 20/24 ảnh | Ngưỡng `maxDiffPixelRatio: 0.002` khiến thay đổi glyph ở 1440 px **không** vượt ngưỡng, nên bản chuẩn cũ vẫn "pass" trong khi đã lệch so với mã. Ảnh chuẩn phải là ảnh của mã hiện tại, không phải ảnh đủ giống |

## 29. Trang kết quả và model card theo nhận xét của Trọng — 29/11/2026

Nguồn: nhận xét của Trọng ngày 29/11 sau khi dùng app; bốn phương án Trọng chốt trong phiên (giảm chữ "gọn mạnh";
chi tiết ô thêm ΔPSI đo + Top 10 %, tự tra ClinVar/UniProt khi chọn ô, giữ ô đã chọn khi rê chuột, dạng nhãn–giá
trị; bấm danh sách thì cuộn tới ô). Kế hoạch: `system/plan-ui-blockB-C-2026-11-29.md` Phase 1.

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| `/model`: bỏ dòng nguồn khỏi bảng số liệu | `isProvenanceKey()` lọc `source_file`, `*_source_file`, `source_sha256` khỏi bảng Performance/Calibration; các đường dẫn đó và `metrics_source_file` gấp vào "?" *Where these numbers come from* | Đó là provenance, không phải chỉ số. Không mất thông tin: vẫn trong DOM sau "?" và trong API. Test E2E-07 bổ sung |
| Bố cục phần dưới trang kết quả | Lưới hai cột `.result-lower`: cột trái `PinnedPanel` (tách khỏi `RankTable`) trên `PriorityPanel`, cột phải bảng Ranking đầy đủ; một cột dưới 1024 px theo thứ tự Pin → Top k → Ranking | Chỉnh lưới các panel sẵn có, **không** gộp nội dung vào một bảng (yêu cầu của Trọng). Lớp `.secondary-panel` giữ nguyên nên chế độ trình bày vẫn ẩn khối này |
| Quay lại ô matrix từ danh sách | Bấm dòng Ranking, tên đột biến ở Top k hoặc Pin → chọn ô, chuyển về heatmap nếu đang xem bảng, `scrollIntoView({block:'center'})` (tôn trọng `prefers-reduced-motion`) rồi focus ô | Trước đây bấm dòng chỉ đổi lựa chọn, ma trận có thể nằm ngoài màn hình. Chạy một lần mỗi lần chọn (`nonce`), không chạy lại khi render. Bảng Ranking không còn tự cuộn tới dòng khi chọn trên ma trận (sẽ kéo cả trang khỏi ma trận). Test: 3 ca chọn từ ba nơi + 1 ca từ chế độ bảng |
| **Đảo quyết định 10.3: tự tra cứu khi chọn ô** | Khi một ô được **chọn** (không phải chỉ rê chuột), trang tải ClinVar, UniProt features và ΔPSI đo của tile dù lớp đang tắt; lớp phủ trên ma trận vẫn chỉ vẽ khi bật công tắc | Trọng yêu cầu 29/11. Ba endpoint là tra cứu CSDL local theo accession/tile, không gửi chuỗi ra ngoài (R-3 không bị chạm); react-query cache nên mỗi tile một request mỗi loại. Thẻ nói rõ lý do khi chưa có dữ liệu ("select the cell to look it up", "loading…", "not available for a typed sequence", "not recorded with this analysis", "could not be loaded") — không bao giờ để trống như thể "không có". Test UX-15 viết lại |
| Chi tiết ô dạng nhãn–giá trị | `<dl class="kv">`: Position (tile + residue), P(ΔPSI ≥ 1), Raw score, Rank (percentile), Mean at this position, **Top 10 % of tile**, Seed spread (nhãn "not a confidence interval" đứng trước số, câu đầy đủ sau "?"), **Measured ΔPSI** (kèm "training data, not a validation" khi có), ClinVar, UniProt; nút Pin/Unpin | Đoạn văn liền trước đây khó quét. ΔPSI đo trước chỉ có trong nhãn cho trình đọc màn hình |
| Giữ ô đã chọn khi rê chuột | Thẻ luôn hiện ô đã chọn; ô đang rê có một dòng *Pointer: …* (`aria-hidden`, vì ô đã có nhãn đầy đủ khi được focus) | Trước đây rê chuột qua ô khác làm mất thông tin ô đang xem |
| Giảm chữ "gọn mạnh" | Ghi công ClinVar/UniProt chỉ hiện cạnh công tắc khi lớp đó **bật** (và trong thẻ ô khi nêu biến thể/feature); provenance còn **một dòng** (model, thời điểm, disclaimer), bản ghi đầy đủ trong `<details>`; nhãn evidence bỏ phần trong ngoặc, chi tiết sau "?" (`shortEvidence`, chỉ ở giao diện); thông điệp miền gấp sau "?" **chỉ khi** trong miền; Top k thành bảng một tiêu đề cột; hàng "Terms" sau một nút | Đo trên trang kết quả mock `A6NMZ7` tile 28, 1440 px, trạng thái mặc định, toàn bộ chữ hiển thị (không chỉ văn mô tả như phép đo 24/11): **2428 → 1347 ký tự (−45 %)**; ảnh và văn bản trước/sau ở `docs/ui-review-2026-11-29/`. Không đổi: cảnh báo W-2, giới hạn "not external validation" vẫn ngoài sáng trước số (R-1), disclaimer vẫn hiện, snapshot/export giữ chuỗi gốc |
| W-6 hiểu lại | Trước: ghi công in sẵn cạnh công tắc kể cả khi lớp tắt. Nay: in khi lớp bật — vẫn "directly beside the toggle" của `ui-design.md` W-6 — và trong thẻ ô | Không còn in nguồn của thứ chưa hiển thị. Test E2E-06, ANN-04, UX-16 cập nhật cho đúng thứ tự mới |

## 30. Mục DOME trên model card — 29/11/2026 (plan-system H-4, tip-system B-1)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Contract trước | `ModelCard.dome` (`DomeSummary` → bốn mảng `DomeItem {label, value}`) trong `openapi.yaml`, rồi `npm run gen:api` | R-4. Trường thêm vào, không đổi trường cũ: client cũ bỏ qua được |
| Dựng từ bản ghi, không tính lại | `api/dome.py::build_dome` đọc hàng `model_version`, `metrics`, `calibration` và nguồn đã có; không chạy lại ETL, không sửa CSDL, không migration | Hai thế hệ model card dùng khoá khác nhau (npz: `evidence`, `n_test_*`, `seeds`; LoRA-D: `evaluation`, `denominators`, `primary_endpoint`, `zero_baseline_note`, `limitations`), nên mỗi mục liệt kê các khoá có thể đọc theo thứ tự |
| "not recorded" thay vì đoán | Trường bản ghi không có → chuỗi `not recorded`; số 0 vẫn là `0` | DOME-03. Một bản tóm tắt chuẩn mực mà tự điền chỗ trống sẽ trông đầy đủ hơn bằng chứng thật. Model cổng `gate-r3-v1` vì thế có nhiều dòng "not recorded" — đúng với bản ghi của nó |
| Kết quả âm giữ nguyên | "Comparison with a simple baseline" của LoRA-D là `zero_baseline_note` (ở tầng PSI(WT) > 5, dự đoán zero có MAE thấp hơn LoRA-D) | Quy ước của repo: kết quả âm phải đi cùng claim. DOME-02 kiểm dòng này |
| Phạm vi | Chỉ giao diện/API. Phụ lục DOME của luận văn thuộc plan-report §6 (chờ P-7) | — |

## 31. Test dựa trên tính chất và lỗi chữ hoa không phải ASCII — 29/11/2026 (plan-system H-5)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Bộ test mới | `tests/test_properties.py`, PROP-01…06 (Hypothesis 6.170.5 đã có sẵn): chuỗi tile bất kỳ, chữ hoa/thường + khoảng trắng, ký tự điều khiển, ký tự bẫy không phải ASCII, endpoint `/v1/predict` không bao giờ 5xx, chia tile protein gõ tay, dòng import | Bổ sung cho các ca cố định: những ca cố định chỉ kiểm điều người viết đã nghĩ tới |
| **Lỗi tìm được ngay lượt đầu** | `normalize_sequence`, job protein gõ tay và import đều gọi `str.upper()` **trước** khi kiểm ký tự. Python viết hoa `ı`→`I`, `ſ`→`S`, `ß`→`SS`, `ﬀ`→`FF`, `ﬆ`→`ST`… nên một ký tự gõ sai được chấm điểm như amino acid; trong protein, `ß` thành hai residue và **mọi tile phía sau lệch một vị trí** mà không báo gì | Xác nhận bằng tay trên mã cũ (chuỗi có `ı`/`ſ` được chấm). Sửa: `validation.ascii_upper()` trả `None` khi chuỗi có ký tự không phải ASCII; ba đường nhập dùng nó trước khi viết hoa. Chữ thường ASCII vẫn được nhận như trước (FR-01). PROP-02, PROP-05b, PROP-06 giữ lỗi này không quay lại |
| Phạm vi ảnh hưởng | Chỉ đầu vào gõ tay/nhập file chứa ký tự không phải ASCII; chuỗi tham chiếu UniProt trong CSDL là ASCII nên kết quả theo accession không đổi | Không có migration, không đổi dữ liệu đã lưu. Một kết quả cũ đã lưu từ chuỗi như vậy (nếu có) vẫn mở được như đã lưu |
| Thời gian | `max_examples` 40–60, `deadline=None`; cả tệp chạy vài giây | Không làm `make test-fast` chậm đáng kể |

## 32. Kiểm accessibility bằng máy cho khối C — 29/11/2026 (plan-system 4.6 / 7.5)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Kịch bản thay vì điền tay toàn bộ | `frontend/scripts/a11y-keyboard-check.mjs` đi qua K1–K7, K11, K5b (danh sách → ô ma trận), C1–C4 và axe hai theme trên API mock; server do `with_server.py` của skill `webapp-testing` quản lý | Kết quả 18/18 tại `tests/results/a11y-keyboard-2026-11-29.json`; biên bản [a11y-manual-2026-11-29.md](a11y-manual-2026-11-29.md) tách rõ phần máy đã kiểm và phần chờ người |
| Node thay vì Python | Skill hướng dẫn Playwright Python, nhưng máy chưa có gói Python đó; Playwright Node 1.64 và `@axe-core/playwright` đã có trong frontend, cùng bộ trình duyệt đã tải | Không cài thêm gói. Cùng một engine, cùng cách "dò rồi thao tác" của skill |
| Hai tiêu chí sửa sau lần chạy đầu | K2 (Tab lùi) và K6 (focus ra khỏi hộp thoại) báo *không đạt*; dò từng bước cho thấy đó là trang quay vòng qua thanh trình duyệt và hành vi chuẩn của `showModal()` | Tiêu chí được sửa cho đúng câu hỏi gốc; kết quả lần đầu ghi trong biên bản, không xoá |
| Không đánh dấu thay người | S1–S6 (trình đọc màn hình), K8–K10, K12 (cần dữ liệu thật), cảm nhận độ rõ của focus và giả lập mù màu để trống | Đúng quy tắc khối C: người xác nhận phần cần người |

## 33. Song ngữ Anh–Việt — 29/11/2026 (plan-system 5.3)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Lớp i18n nhẹ, không thư viện | `src/i18n/index.ts`: câu tiếng Anh là khoá (`t('Show as a table')`), `{biến}` thay ở cả hai ngôn ngữ, thiếu bản dịch thì hiện tiếng Anh; ngôn ngữ giữ trong một store dùng `useSyncExternalStore` nên không cần bọc provider; `lang` của trang đổi theo; chỉ lưu mã `df-lang` (NFR-09) | Đúng yêu cầu "từ điển JSON, không thêm thư viện nặng". Câu làm khoá giúp test quét mã nguồn tìm câu chưa dịch |
| Bảng dịch theo vùng | `src/i18n/vi/{shell,common,input,result,analysis,model}.json`, 1045 mục; `vi.ts` gộp lại | Một câu chỉ có một bản dịch (test kiểm xung đột giữa các bảng) |
| Phạm vi | Toàn bộ giao diện: thanh bên, hướng dẫn, phím tắt, New analysis, chọn protein, bản đồ tile, trang kết quả, model card, Projects, Project, phân tích đã lưu, Job, nhập dữ liệu và MaveDB, so sánh và so sánh mô hình, ứng viên, mức đồng thuận, gói dự án, footprint protein, Admin, About/Sources, trang chia sẻ, trang 404, các component dùng chung (bảng, tab, banner, hộp thoại, trạng thái). Trang Styleguide (chỉ cho phát triển) không dịch | Các màn phụ dùng `tx()` (không phải hook) và `App` đăng ký theo ngôn ngữ để cả cây render lại khi đổi. Chữ chen giữa biểu thức được bọc bằng script hai lượt; mọi đoạn bọc được duyệt thử khô trước khi ghi, và các lỗi bọc nhầm toán tử ba ngôi/chuỗi có giữ chỗ đã được gỡ lại |
| Không dịch, có chủ đích | Tệp xuất, bản chụp, bản ghi provenance; nhãn gốc API lưu; tên nguồn và câu ghi công/miễn trừ của ClinVar, UniProt, AlphaFold; `card_markdown` và lý do trong CSDL; câu lỗi server có kèm số | Tệp phải khớp hồ sơ nó được tạo ra; lời của nhà cung cấp dữ liệu không được viết lại |
| Câu của server | Cảnh báo (`WARNING_TEXT`) dịch theo **chính câu tiếng Anh** server gửi; câu miền (có số) dựng lại từ trạng thái/PSI/cổng (`domainMessage`), tiếng Anh vẫn hiện nguyên văn server | Server đổi câu thì giao diện quay về tiếng Anh, không hiện bản dịch cũ sai nghĩa. UX-08 đọc `WARNING_TEXT` từ mã backend |
| Nhãn giới hạn chờ duyệt | 174 câu mang giới hạn/cảnh báo liệt kê ở [i18n-review-2026-11-29.md](i18n-review-2026-11-29.md) | Quy tắc 5.3: mỗi nhãn giới hạn phải có bản dịch **được duyệt**; khi chưa duyệt 5.3 chỉ là `[~]` |
| Lỗi tìm được khi làm | (a) bộ kiểm chuỗi phía client **và** bộ đọc FASTA/protein của lô (`lib/batch.ts`) có cùng lỗi viết hoa không phải ASCII như backend (§31; `ß` thành `SS` làm lệch toạ độ) — nay cả hai chỉ viết hoa ký tự ASCII; (b) khi bọc `tileDescription` tôi đảo nhầm điều kiện "cannot be scored" — test TileMap sẵn có bắt được, đã sửa trước khi bàn giao | (b) cho thấy giá trị của test cũ khi sửa hàng loạt chuỗi |

## 34. Khối D, Phase D2 — migration `0012` tài khoản và phân quyền — 29/11/2026 (plan-system 9.4)

Theo [plan-blockD-2026-11-29.md](../plan-blockD-2026-11-29.md) §4 và biên bản D-S1
[scope-change-2026-11-29.md](../scope-change-2026-11-29.md). Thiết kế: [db-design.md](../db-design.md) §10j.

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Bỏ `invite_code`, thêm bảng email | `email_token` (`verify`/`reset`), `email_outbox`, `app_setting` thay cho `invite_code` của kế hoạch | D-S1 Q2 (đăng ký tự do) + Q8 (dịch vụ email) + Q9 (xác minh, trần tài khoản) |
| Lời mời dự án **không** có token email | `email_token.purpose` chỉ `verify`/`reset`; bỏ `project_invite` mà §10j ở D1 có ghi | Lời mời được chấp nhận **sau khi đăng nhập** (UC-18), nên thư mời chỉ là thông báo; bớt một link mang quyền có thể bị chuyển tiếp hay lộ |
| Chủ là `project.owner_id`, không phải dòng thành viên | `project_member` chỉ `editor`/`viewer`; CHECK chặn `role='owner'` | "Đúng một Chủ" đúng theo cấu trúc, không cần ràng buộc giữa nhiều dòng |
| `owner_id` không có ON DELETE | Xoá tài khoản còn sở hữu dự án bị CSDL **từ chối** | Ứng dụng phải chuyển chủ hoặc xoá dự án trước (FR-77); lỗi ở đó lộ ra ngay thay vì để lại dự án không ai thấy |
| Hạn mức mặc định | `user_quota` chỉ giữ ghi đè theo người dùng (giới hạn null = mặc định); mặc định nằm ở `app_setting` | §10j viết "dòng `user_id` null = mặc định", nhưng khoá chính không nhận null |
| SQLite dựng lại bảng ở cả hai chiều | `project` và `analysis_job` được dựng lại (tắt foreign keys, cùng chốt chặn của 0003) khi thêm và khi gỡ cột; PostgreSQL sửa tại chỗ | SQLite không thêm được FK có tên bằng ALTER (Alembic báo `NotImplementedError`) và không DROP COLUMN được cột có FK. Test `test_migration_0012_down_restores_the_0011_schema` so cấu trúc sau up/down với đúng cấu trúc 0011 tạo ra, gồm cả FK của 5 bảng con |
| Lệnh gán chủ ở backend | `python -m api.admin_cli assign-owner --email … [--dry-run]` thay cho `python -m ops.assign_owner` của kế hoạch | Lệnh cần models CSDL và phải chạy trong container `api`, mà image không chép `ops/`. Lệnh `create-admin` của D3 sẽ thêm vào cùng tệp |
| Backup | Manifest đếm thêm `app_user`, `project_member`, `audit_log`; docstring nói backup chứa email, băm mật khẩu và băm phiên/link, khôi phục đưa chúng về đúng như lúc sao lưu | Dump vốn lấy cả CSDL nên bảng mới đã có sẵn; chỉ thêm phần đếm để kiểm tính nhất quán |
| Chưa áp lên CSDL Docker thật | Không `make backup`, không build lại image, không khởi động lại `api` | Container `api` tự `alembic upgrade head` khi khởi động; nâng CSDL thật cần sao lưu và Trọng đồng ý |
| Kiểm `[ĐO]` | Host nhanh 499 pass/1 skip; Docker PG 496 pass/20 skip; Docker SQLite lượt 1: 514 pass, **1 fail** (`test_agreement.py::test_cmp06`, thứ tự điểm của chuỗi đồng thuận), lượt 2: 515 pass/1 skip. Ca hỏng chạy lại riêng 5/5 trong container và 8/8 trên host | Không thuộc code của 0012. Nghi đồng hồ lùi giữa hai request: `comparison` vẫn sắp theo `created_at` lấy từ giờ hệ thống, chỗ §10i (0011) để nguyên. Tách thành việc riêng, chưa sửa |

## 35. Khối D, Phase D3 — xác thực — 29/11/2026 (plan-system 9.2)

Theo [plan-blockD-2026-11-29.md](../plan-blockD-2026-11-29.md) §5 và các điều chỉnh ở biên bản D-S1 §3 (đăng ký tự do
+ xác minh email, đặt lại qua email). Contract: tag `accounts` trong `openapi.yaml`.

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Thư viện | `argon2-cffi==25.1.0` (MIT), kéo theo `argon2-cffi-bindings` 26.2.0 (MIT), `cffi` 2.1.1 (MIT-0), `pycparser` 3.12 (BSD-3-Clause); ghim trong `backend/requirements.txt` | Kế hoạch chọn Argon2id; tham số mặc định của thư viện (RFC 9106: t=3, m=64 MiB, p=4) |
| Danh sách mật khẩu phổ biến | `api/common_passwords.txt`, 123 mục ≥ 12 ký tự, **tự biên soạn** từ các danh sách công khai quen thuộc (Anh, Việt), không tải kho rò rỉ nào; cộng luật trong `api/passwords.py`: lặp 1–2 ký tự, dãy phím/chữ số liền nhau, chứa phần trước `@` của email hay tên hiển thị | Không gọi dịch vụ ngoài (FR-73). Không đầy đủ, có ghi rõ trong tệp |
| Route ở chế độ local | Router luôn được đăng ký (để ma trận RBAC ở D4 thấy mọi route); mỗi handler trừ `GET /me` trả 404 **giống hệt** route không tồn tại | FR-71; AUTH-01 so nguyên thân trả lời với một route không có thật |
| Đăng nhập sai không bị rollback | `auth.login` commit bộ đếm sai, khoá 15 phút và dòng audit **trước khi** báo lỗi; route đăng nhập không mở `s.begin()` | Nếu rollback, chính thứ chặn dò mật khẩu bị xoá — phát hiện khi viết, trước khi có test |
| Mọi lỗi đăng nhập là một | Địa chỉ lạ, sai mật khẩu, chưa xác minh, đang khoá đều 401 `INVALID_CREDENTIALS` cùng câu; địa chỉ lạ vẫn băm với một hash giả | FR-75. Đổi lại, người dùng chưa xác minh không được báo riêng — câu lỗi nêu cả khả năng đó |
| Thư | Lớp `api/mail.py`: luôn ghi `email_outbox` trong cùng giao dịch; `outbox` (mặc định) không gửi gì; `smtp` gửi bằng tác vụ nền của API mỗi `DF_MAIL_FLUSH_SECONDS`, xoá `body` sau khi gửi; token nằm sau `#` của link | Request không bao giờ chờ máy chủ thư, nên thời gian trả lời không lộ địa chỉ có tài khoản hay không. AUTH-12 dùng SMTP giả, không mở kết nối mạng |
| Giới hạn tần suất | Thêm bucket `auth-login` (theo IP) và `auth-login-email` (theo email), `auth-register`, `auth-reset`(+email), `auth-token`; mặc định 20 và 5 mỗi cửa sổ 60 s | Bộ giới hạn hiện có (`api/ratelimit.py`) dùng chung một cửa sổ; khoá tài khoản thì nằm ở CSDL |
| Phiên | Đọc cookie, so băm, kiểm hạn trượt 7 ngày và tuyệt đối 30 ngày, trạng thái `active`; phiên hết hạn bị xoá khi gặp; `last_seen_at` ghi tối đa mỗi phút một lần | FR-74 |
| Xoá tài khoản | `DELETE /v1/auth/me` cần mật khẩu; không `confirm=true` thì 409 với số dự án chuyển/xoá/tư cách thành viên; dự án có Biên tập chuyển cho người chấp nhận sớm nhất, không có thì xoá qua đúng đường FR-33 (tách `delete_project_now` khỏi route, hành vi route không đổi) | FR-77, D1-d. **Giới hạn:** nếu xoá tệp của một dự án thất bại giữa chừng, tài khoản nằm ở `deleting`, phiên đã mất và người dùng không tự thử lại được — admin xử lý ở D4 |
| Lệnh `create-admin` | `python -m api.admin_cli create-admin --email … --display-name … [--password-stdin]`; mật khẩu hỏi hai lần hoặc đọc stdin, không bao giờ từ tham số | Tham số lọt vào lịch sử shell và danh sách tiến trình |
| Dời sang phase khác | AUTH-11 (quét 30 ngày, báo trước 5 ngày) → D10 cùng job định kỳ; mã đặt lại một lần của admin (FR-76) → D4 cùng route quản trị | Theo phân công phase của kế hoạch |
| Chưa có ở D3 | Các route cũ ở chế độ `accounts` **vẫn mở** cho mọi người; kiểm quyền theo bảng D1 là D4 | Không mở cổng ra Internet trước D4 và D6 (plan-system §7) |

## 36. Khối D, Phase D4 — phân quyền ở tầng API — 30/11/2026 (plan-system 9.3)

Theo [plan-blockD-2026-11-29.md](../plan-blockD-2026-11-29.md) §6, bảng "Access model" của SRS §3 và các quyết định
D1 (biên bản D-S1 §7).

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Một bảng quy tắc, một dependency | `api/access.py`: `RULES` theo (phương thức, mẫu đường dẫn) cho **mọi** route; `enforce` gắn ở mức ứng dụng (`FastAPI(dependencies=…)`). Ở `local` không làm gì | FR-80. Không rải kiểm quyền vào từng handler nên không sót; handler chỉ thêm phần bảng không diễn đạt được (id trong body, gỡ thành viên) |
| Route thiếu quy tắc thì app không chạy | `access.check_rules(app)` lúc khởi động, ở **cả hai** chế độ | Mạnh hơn kế hoạch (chỉ test hỏng). Phát hiện kèm: FastAPI 0.159 bọc mỗi `include_router` thành `_IncludedRouter`, nên `app.routes` **không phẳng** — lần chạy đầu của ma trận RBAC-01 pass rỗng vì không thấy route nào. Nay duyệt vào `original_router.routes` và test khẳng định thấy > 50 route |
| Lọc ở CSDL | `access.resolve`: một câu lệnh nối tài nguyên → dự án → thành viên đã chấp nhận của người gọi; không có dòng thì 404 **cùng mã và câu** như id không tồn tại. Danh sách dự án lọc bằng `ws.visible_to(uid)` trong cùng câu đếm và tìm | FR-81. RBAC-04 bắt câu SQL: truy cập chéo chỉ chạy **một** câu, có điều kiện `owner_id`/`project_member`, không tải gì của người khác |
| 403 cho thành viên | Xem/Biên tập ghi vượt vai trò → 403 `FORBIDDEN`; người ngoài, lời mời chưa chấp nhận, admin → 404 | Bảng D1 đã duyệt (điểm 1 của §7 biên bản D-S1) |
| Id nằm trong body | `POST /v1/analyses/compare` kiểm **cả hai** phân tích (Xem nếu chỉ so, Biên tập nếu lưu); so sánh với dataset dùng kiểm cùng dự án sẵn có; `parent_analysis_id` vốn đã kiểm cùng dự án | Quy tắc theo đường dẫn không thấy body |
| Chủ dự án | Tạo dự án và nhập gói dự án ở `accounts` gán `owner_id` = người gọi; job ghi `submitted_by` | Gói dự án không mang chủ (db-design §10j) |
| Worker | `submitter_may_write`: chỉ ghi kết quả khi người gửi job vẫn là Chủ hoặc Biên tập đã chấp nhận; nếu không, mục thành `cancelled` | FR-83; RBAC-07 gồm cả trường hợp chuyển chủ khi xoá tài khoản (Biên tập còn lại vẫn chạy tiếp) |
| Hạn mức | `api/quota.py`: dự án sở hữu, job/ngày, mục/job, dung lượng tệp trong thư mục dự án; tính cho **Chủ**; vượt → 409 `QUOTA_EXCEEDED` kèm giới hạn và mức đã dùng; mặc định 10 / 20 / 100 / 100 MiB, đổi được qua `/v1/admin/settings` | Kế hoạch ghi "429/409"; chọn 409 vì 429 đã dành cho giới hạn tần suất. Số mặc định là đề xuất, chưa đo trên gói thật (D7) |
| Chia sẻ dự án | `routers/members.py`: liệt kê (chỉ Chủ thấy email), mời (trả 202 như nhau dù email có tài khoản hay không; thư mời **không** nêu tên dự án), đổi vai trò, gỡ/rời; lời mời của mình, chấp nhận/từ chối; `GET /v1/auth/usage` | FR-82, FR-86 |
| Quản trị người dùng | `/v1/admin/users` (danh sách kèm số đếm), khoá/mở/đổi vai trò (không tự khoá/hạ mình; khoá thì xoá phiên), hạn mức theo người, mã đặt lại một lần (trả **một lần**, lưu băm, dùng qua `password-reset/confirm`), nhật ký kiểm toán, cài đặt; `registry_reloaded` vào nhật ký | FR-85, FR-76. Mọi route này vẫn qua kiểm mạng của trang admin và Caddy vẫn chặn ở biên (D1-a) |
| Khách | `/v1/predict` chỉ nhận tile trong `DF_DEMO_TILES` (accession:tile) với model mặc định, không override; đọc tham chiếu chỉ cho tile/protein mẫu; tìm protein, xuất, lưu cần đăng nhập. Mặc định **rỗng** (không có demo) cho tới khi chọn tile ở D8/D9 | FR-84, D1-b |
| `/v1/runs*` | 404 giống route không tồn tại ở `accounts`; local giữ nguyên | D1-c, RBAC-12 |
| Contract | 13 thao tác mới; thêm 401/403/404 vào mọi thao tác cũ không công khai (83 mã), 409 cho 5 thao tác có hạn mức; mã `QUOTA_EXCEEDED` | API-50 pass ở cả hai chế độ |
| Bộ test cũ ở `accounts` | `conftest`: khi `DF_AUTH_MODE=accounts`, CSDL mẫu có sẵn một người vận hành (admin) và mọi client không tự đặt chế độ được đăng nhập bằng phiên ghi thẳng vào CSDL | NFR-25: chạy lại toàn bộ bộ test cũ sau lớp kiểm quyền, không chỉ test mới |
| Giới hạn | Dung lượng tính bằng duyệt thư mục mỗi lần kiểm (chấp nhận được với vài chục người); `quota.check_items` kiểm sau khi job được dựng (giao dịch rollback nên không ghi gì) | Ghi để xem lại nếu số người dùng tăng |
| CLI và client Python ở `accounts` | Chưa có cách đăng nhập cho `python -m api.cli` / `api.client`; mọi lời gọi tới một instance `accounts` nhận 401. Test CLI đánh dấu `local_only`, cùng các test link chia sẻ `/v1/runs` (tắt theo D1-c) | FR-50 vốn là tính năng của bản local; thêm đăng nhập/token cho CLI là việc ngoài kế hoạch khối D, cần Trọng quyết nếu muốn |


## 37. Khối D, Phase D5 — giao diện tài khoản — 30/11/2026 (plan-system 9.5)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Endpoint công khai mới | `GET /v1/demo` trả danh sách tile mẫu (`DF_DEMO_TILES`); rỗng ở local | Trang Khách cần biết tile nào được chấm mà không phải đăng nhập; `GET /v1/auth/me` giữ đúng hợp đồng 401 cho Khách |
| Không chặn lần vẽ đầu | Khi chưa biết người dùng là ai, trang vẽ như cũ; chỉ chuyển hướng khi câu trả lời là Khách | Lượt đầu chặn bằng khung chờ làm hỏng 15 ca Vitest cũ của chế độ local (R-11). API vẫn tự từ chối nên không lộ gì |
| Câu "chạy trên máy này" | Ở `accounts` đổi thành "Bản demo: những gì bạn lưu được giữ trên máy chủ này" + liên kết quyền riêng tư | Câu cũ không còn đúng ở bản công khai |
| Trang quyền riêng tư/điều khoản làm sớm | `/privacy`, `/terms` (thuộc D9) làm ngay ở D5 vì form đăng ký phải hiện tóm tắt và liên kết **trước** form | Kế hoạch D9; nội dung theo biên bản D-S1. Ở local trang quyền riêng tư nói đúng điều của bản local |
| Mock có chế độ `accounts` | `mock/accounts.ts`: một tài khoản "hiện tại" trong bộ nhớ, không cookie; `POST /__mock/mode`, `GET /__mock/outbox` chỉ có ở mock | Để Vitest và Playwright chạy cả hai chế độ mà không cần backend; không phải mô hình bảo mật (đã ghi đầu tệp) |
| CSS ô email/mật khẩu | Quy tắc chung của ô nhập chỉ có `text/search/number`; thêm `email/password`, cột tài khoản 32 rem | Ảnh đầu tiên của màn Đăng nhập cho thấy ô mỏng < 44 px và trải hết chiều ngang; sửa trước khi chốt ảnh chuẩn |
| Bộ quét i18n và câu điều kiện | `t(x === 'admin' ? 'A' : 'B')` làm bộ quét UX-07 đòi dịch cả chữ `admin`; chuyển sang bảng tra `ROLE_NAME[...]` với `msg()` | Giữ nguyên quy tắc của bộ quét |
| Bản dịch | `src/i18n/vi/account.json` (152 câu); các câu mang giới hạn/cam kết dữ liệu thêm vào danh sách chờ duyệt `i18n-review-2026-11-29.md` (mục A…) | Quy tắc 5.3: nhãn giới hạn cần bản dịch được duyệt |
| Ảnh chuẩn UX-01 | Thêm 4 ảnh màn Đăng nhập (sáng/tối × 1440/360), tạo có chủ đích; 24 ảnh cũ **không đổi** | Bằng chứng giao diện local giữ nguyên |

## 38. Khối D, Phase D6 — rà bảo mật và hai lỗi đã sửa — 30/11/2026 (plan-system 9.6)

`/security-review` chạy trên phần mã khối D (D2–D5): một lượt tìm, rồi mỗi phát hiện được một lượt lọc dương tính
giả riêng. Quy trình của skill chỉ báo phát hiện có độ tin ≥ 8; **cả hai** phát hiện được chấm 6–8 nên không vào
báo cáo của skill, nhưng đều là lỗi thật trong mã mới và nằm trong phạm vi D6 ("mỗi phát hiện sửa hoặc ghi"), nên
đã sửa kèm test.

| Phát hiện | Mức | Đã làm | Bằng chứng |
|---|---|---|---|
| **Chiếm tài khoản bằng đăng ký trước** (pre-account hijacking): kẻ tấn công đăng ký địa chỉ của nạn nhân bằng mật khẩu của mình; tài khoản `pending` giữ mật khẩu đó; khi nạn nhân tự đăng ký, mật khẩu của nạn nhân bị bỏ và link xác minh gửi tới nạn nhân kích hoạt **mật khẩu của kẻ tấn công** | Trung bình (nạn nhân tự khôi phục được bằng đặt lại mật khẩu) | Mỗi link xác minh mang băm mật khẩu và tên hiển thị của **chính lần đăng ký sinh ra nó** (`email_token.password_hash`, `display_name`, thêm vào `0012` — migration chưa áp lên CSDL thật nào); bấm link nào thì kích hoạt thông tin của lần đó; các link xác minh khác bị xoá khi địa chỉ được xác nhận; thông tin tạm trên link đã dùng bị xoá. Không chọn cách "ghi đè mật khẩu khi đăng ký lại" vì kẻ tấn công có thể đăng ký lại **sau** nạn nhân | `test_auth.py::test_auth03_preregistration_cannot_hijack_the_owner_of_the_address` |
| **IDOR qua tham số truy vấn** `GET /v1/analyses/{id}/suggestions?compare_with=<id>`: quy tắc route chỉ kiểm id trên đường dẫn; id thứ hai được đọc bằng `s.get` trần, nên người dùng khác dự án dò được id tồn tại (404 ↔ 422), dò chuỗi tile, và khi chuỗi trùng thì đọc xác suất từng ô của phân tích người khác (JSON và CSV) | Thấp–trung bình (cần biết UUID của phân tích, ví dụ thành viên đã bị gỡ) | `access.grant(request, 'analysis', other, 'viewer')` trước khi đọc — cùng cách `POST /v1/analyses/compare` đã làm với id trong body | `test_rbac.py::test_rbac02_compare_with_in_the_query_is_checked_like_the_path` (JSON + CSV trả đúng 404 của id không tồn tại) |
| Đã rà và **không** thấy lỗi | — | `enforce` tìm đúng quy tắc qua `_IncludedRouter` (Starlette 1.9 đặt `scope['route']` = route bên trong); HEAD/OPTIONS/sai phương thức không vượt qua; `resolve` loại lời mời chưa chấp nhận và dự án không chủ; thành viên/lời mời/hạn mức/admin; phiên và token (256 bit, lưu băm, hết hạn, dùng một lần, thu hồi khi đổi/đặt lại mật khẩu); xoá tài khoản chỉ đụng dự án mình sở hữu; demo Khách; worker FR-83; `safeReturnPath`; không SQL injection/path traversal | Ghi để lượt rà sau không lặp lại |

**Lỗi thứ ba, tìm bằng e2e thật (không phải bằng rà mã):** sau D5 mỗi lần tải trang gọi thêm `GET /v1/auth/me`;
sau proxy nginx mọi request của trình duyệt chung một địa chỉ client nên chung một bucket giới hạn tần suất, và lượt
e2e thật với npz (nhanh) hỏng ngẫu nhiên một ca mỗi lần vì 429 ("Too many requests" trong hộp thoại xoá dự án; lần
khác heatmap không hiện). Sửa: `GET /v1/auth/me` không tính vào bucket chung (`api/middleware.py::_bucket`), đăng nhập
và đăng ký vẫn có bucket riêng; test `test_auth01_who_am_i_does_not_spend_the_reference_budget`. Sau sửa npz e2e thật
18/18, LoRA-D 17 + 1 skip.

Tham số `calibrator` trong yêu cầu của Khách không bị chặn — không phải vấn đề bảo mật (vẫn chỉ chấm tile mẫu bằng
model mặc định), ghi nhận để cân nhắc ở D8.

## 39. Khối D, D8–D10 — profile `public`, giấy phép phân phối, vận hành — 30/11/2026 (plan-system 8.3–8.5, 8.7)

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Bỏ profile `vps`, thêm `compose.public.yml` | Tệp gốc không còn cổng công khai nào; bản demo là tệp chồng riêng, ghi **cứng** `DF_AUTH_MODE=accounts`, cookie `Secure`, thư SMTP, tắt tra cứu mạng, `DF_DEFAULT_MODEL_ID` rỗng, image `WITH_LORA=0` tag `backend:public`; SMTP/địa chỉ là biến bắt buộc (`:?`) | Kế hoạch cho phép "giữ `vps` hoặc đổi tên". Giữ `vps` thì vẫn có thể bật Caddy trước chế độ một người vận hành — mọi route mở ra Internet. Tách tệp làm điều đó không thể xảy ra; SEC-07 đọc tệp để giữ nguyên |
| Caddyfile riêng | `deploy/Caddyfile` gắn chỉ đọc thay cho `printf` trong lệnh; `handle /v1/admin*` → 403 trước `reverse_proxy`; HSTS, Permissions-Policy, nosniff, no-referrer, bỏ header `Server`; `request_body max_size 70MB`; **không** bật access log (log của Caddy chứa URI kèm query, NFR-09); `admin off` | Dễ đọc, dễ test hơn chuỗi `printf`; CSP vẫn do nginx gửi như ở local |
| nginx tin `X-Forwarded-For` từ mạng Docker | `set_real_ip_from` 172.16/12, 10/8, 192.168/16 + `real_ip_header` | Sau Caddy, nginx thấy địa chỉ của Caddy → mọi người dùng chung một bucket giới hạn tần suất. Caddy đặt lại header (bỏ giá trị client gửi), cổng web chỉ trên loopback, nên không giả mạo được từ ngoài. Hệ quả có lợi: allow-list trang admin trong API lại phân biệt được người ngoài (lớp thứ hai sau Caddy) |
| Kiểm trên máy local | `public-profile-local-2026-11-30.json`: chuyển hướng HTTPS, header, 403 admin ở biên và 200 qua loopback cho admin, Khách chỉ tile mẫu, `/v1/runs` 404, đăng ký → xác minh (link `https://localhost/verify#token=…`) → đăng nhập, cookie đủ cờ, chủ dự án được gán, token/địa chỉ không có trong log. Cổng 80/443 gắn loopback **trong lần thử** để không lộ ra LAN qua Docker Desktop | `nmap` không có trên máy; dùng `ss -ltn` |
| Image arm64 | `docker buildx --platform linux/arm64` (QEMU) build được image backend `WITH_LORA=0` (433 MB), nạp được các thư viện. **Không** đẩy lên registry: trên máy chủ ARM build tại chỗ (`DEPLOY.md` §6) | R-12 cấm đẩy image ra ngoài; build tại chỗ là native. Chưa chạy bộ test trong container arm64 |
| Giấy phép phân phối công khai (D9) | `servable_sources(public=True)` thêm điều kiện lớp giấy phép `open`/`attribution_required`; test PUB-01; ghi sổ `data/README.md` | Hiện mọi nguồn đang phục vụ đều đạt; điều kiện thêm để một cờ đặt nhầm không lọt ra bản công khai (R-6) |
| Trang quyền riêng tư/điều khoản | Đã làm từ D5 (`/privacy`, `/terms`, tóm tắt trước form đăng ký) | DEVIATIONS §37 |
| Quét tài khoản không hoạt động (AUTH-11) | Tác vụ mỗi giờ trong tiến trình API: báo ở ngày 25 cho chủ và thành viên dự án của họ (thư không nêu tên dự án), xoá ở ngày 30 theo FR-77; địa chỉ chưa xác nhận bị gỡ sau 30 ngày; **tài khoản admin được miễn** | Đúng D-S1 Q6. Miễn admin để người vận hành không mất quyền vào instance (ghi vào FR-78). Mẫu thư `member_notice` thêm vào `0012` (chưa áp ở đâu) |
| Sao lưu định kỳ | `ops/public-backup.sh` + `deploy/degron-backup.{service,timer}`: `ops/backup.py` → tar → `age` tới **khoá công khai** (khoá bí mật không nằm trên máy chủ) → tuỳ chọn `rclone` tới nơi Trọng cấu hình → giữ 7 ngày | Bước `ops/backup.py` đã chạy thật trên project thử ở schema `0012` (79,3 MB, 18 s, manifest nhất quán; bản thử đã xoá). **Bước `age` chưa chạy**: tải binary `age` bị chặn trong phiên, Trọng cài bằng `apt install age` |
| `DEPLOY.md` | Tạo tài khoản, budget alarm, máy A1, firewall, DNS, chép mã và dữ liệu tham chiếu (≈ 650 MB, không chép bản sao lưu local), `.env`, build/ETL/khởi động, tạo admin, SSH tunnel, kiểm trước khi công bố, sao lưu và thử khôi phục, cập nhật/rollback, gỡ bỏ hoàn toàn | Chưa có ai làm theo trên tài khoản mới — đó là D11 |

## 40. Rà giao diện trang kết quả và trang Model — 30/11/2026 (theo yêu cầu của Trọng, sau lượt critique `impeccable`)

Đo bằng Playwright trên stack thật (tile mẫu A6NMZ7/28) trước khi sửa, kiểm lại trên mock sau khi sửa. Ảnh chuẩn UX-01
cập nhật có chủ đích (`e2e/visual.spec.ts-snapshots/`).

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Ô chi tiết bị kéo dài khi bật lớp UniProt | `.hm-legends { width: 0; min-width: 100% }` để chú giải không làm cột ma trận phình; `.kv` đổi sang `fit-content(45%) minmax(0, 1fr)`, `overflow-wrap: break-word` | Trước: ô co còn 224 px, cao 2 083 px, chữ ngắt từng ký tự. Sau (mock, 1440 px, đủ ba lớp): 308 px, 856 px |
| Ô chi tiết dưới 1440 px | `position: sticky; bottom: 0; max-height: 45vh` | Trước: ở 390 px ô nằm cách ô vừa chọn khoảng 2 000 px |
| Thẻ Evaluation trang Model | `.dome-grid` 2 × 2 (1 cột dưới 900 px), `align-items: start` | Trước: 3 + 1 thẻ, Evaluation rộng 1/3, cao 1 469 px; hai thẻ hàng đầu trống ~60 % |
| Bảng Performance | Nhóm theo đoạn đầu của khoá; số thập phân > 4 chữ số hiện 4 chữ số có nghĩa, **giá trị gốc trong `title` và API không đổi**; khoá giữ nguyên văn (truy vết với hồ sơ) | `fmtMetricValue`, test UX-17 |
| Ô chi tiết thêm thông tin | Tên theo toạ độ protein (`p.G631R`), đổi nhóm tính chất chuỗi bên (`lib/aminoacids.ts`, phân nhóm sách giáo khoa, chỉ là ngữ cảnh), hạng trong 19 thay thế tại vị trí, thanh P nhỏ, nút "Xếp hạng vị trí n" lọc bảng xếp hạng; chia nhóm *Dự đoán* / *Bằng chứng ngoài model*; nút ghim đưa lên đầu | Không đổi backend; mọi số lấy từ `cells` đã có |
| Dấu ghim trên ma trận | Sao ở góc dưới trái của ô đã ghim, có trong chú giải và trong `aria-label` của ô ("…, pinned") | Yêu cầu của Trọng 30/11 |
| Lớp ΔPSI đo được | Viền 3 px → dấu góc trên trái (class `.measured-ring` giữ nguyên) | Tile đo đủ làm mọi ô có viền đen |
| Giảm chữ | Câu "dữ liệu train, không phải kiểm định" chỉ còn một dòng ngắn cạnh nút lớp (không còn đoạn riêng) và nhãn `training data` trong ô; chú giải ký hiệu thành một hàng ký hiệu; dòng phiên bản UniProt và câu "phủ cả tile" rút gọn với nguyên văn sau "?" | Các nhãn giới hạn trước số (domain, cảnh báo, evidence, R-1) **không đổi** |
| **Ghi công nguồn (W-6) — cần Trọng duyệt** | Cạnh nút lớp chỉ hiện một dòng ngắn: "ClinVar (NCBI) · research use, not for diagnosis", "UniProtKB/Swiss-Prot · CC BY 4.0"; nguyên văn ghi công và miễn trừ của nhà cung cấp nằm sau "?" (vẫn trong DOM, trong provenance và mọi export, không dịch). Ô chi tiết làm tương tự | Trước đây W-6 được hiểu là in nguyên văn (46 từ cho ClinVar). Dạng ngắn vẫn nêu nguồn và nghĩa vụ "không dùng để chẩn đoán" ở chỗ mở; nếu Trọng cho rằng W-6 đòi nguyên văn thì đảo lại trong `LayerToggles.tsx` |
| Hàng lọc bảng xếp hạng, footprint, bảng ghim | `ui-select` + nhãn cùng hàng; thanh footprint 120 → 72 px; bảng ghim cuộn trong panel ở 360 px | Bảng ghim làm trang tràn ngang 18 px ở 390 px (lỗi có từ trước, lộ ra khi có mục ghim) |
| Thanh bên "dừng ở 880 px" | Không sửa | Là ảnh chụp toàn trang của phần tử `sticky; height: 100vh`, không phải lỗi khi dùng |

Kiểm: `tsc`, ESLint sạch; Vitest **324/324** (thêm `tests/result-review.test.tsx`, 5 ca UX-17; sửa kỳ vọng ở 4 ca do đổi
câu chữ); Playwright mock **48/48** (gồm axe hai theme và 360 px), Firefox/WebKit matrix 2/2. **Chưa** build lại image
`web` của stack Docker đang chạy, chưa chạy e2e thật.

## 41. Thứ tự lưu của dataset và so sánh — migration `0013` — 29/11/2026

Thiết kế: [db-design.md](../db-design.md) §10k. Đánh số sau `0012` (§34) và các mục §35–§40 đã có trên main.

| Chủ đề | Đã làm | Vì sao / bằng chứng |
|---|---|---|
| Thêm `seq` cho `import_dataset`, `comparison`, `model_comparison` | Cột bigint do `next_seq()` điền như 0011; danh sách, chuỗi đồng thuận và package sắp theo `seq` | §10i để các bảng này theo `created_at`. `[ĐO]` Lùi `workspace_store.now` 1 giờ trước lần lưu thứ ba thì chuỗi đồng thuận đảo thứ tự — cùng kiểu hỏng của `test_cmp06` ngày 29/11 (§34) |
| Package khôi phục | Xuất cả năm bảng theo `seq`; `restore` chèn theo thứ tự đó | `[ĐO]` `restore` gán một `created_at` cho mọi dataset/so sánh, nên trước 0013 dự án nhập vào luôn có thứ tự theo UUID ngẫu nhiên |
| Không đổi `project` | Danh sách dự án sắp theo tên, số lượng hoặc `updated_at`, không phải thứ tự chèn | — |
| Kiểm `[ĐO]` | Ba test thứ tự mới **hỏng** khi bỏ phần sắp theo `seq` và qua khi có. Trên nền main `1e3e113` (có `0012` đã commit), 01/12, `make docker-test` tương đương trong project compose riêng `df-seq0013` (image/volume/mạng riêng, không mở cổng, repo mount chỉ đọc nên test realdata chạy): **PostgreSQL 16: 587 test, 566 pass/21 skip, 0 fail; SQLite: 587 test, 582 pass/5 skip, 0 fail**. Host SQLite (không có `data/`) 572 pass/15 skip; ruff sạch, mypy 71 tệp sạch. So với lượt 29/11 trên bản ghép WIP (547 test; PG 526/21, SQLite 542/5): thêm 40 test, đều pass, số skip giữ nguyên. `[DIỄN GIẢI]` Bản vá 0013 không đổi số test giữa hai lượt, nên 40 test thêm đến từ khối D (D3–D10) vào main sau lượt đó | Project tạm đã `down -v`, image tạm đã xoá; stack `degron-footprint` và CSDL thật không bị đụng. Chưa áp lên CSDL Docker thật (đang ở `0012`; cần `make backup` + Trọng đồng ý) |

## 42. Stack Docker local chạy chuẩn ở chế độ `accounts` — 02/12/2026 (đảo một phần R-11)

Quyết định của Trọng ngày 02/12 (trả lời trực tiếp trong phiên khối D, theo đề nghị của phiên master). Thiết kế khối D
(plan-blockD R-11, scope-change §7) giữ `local` là chế độ chuẩn của bản local; mục này đổi **chỉ stack Docker local**.

| Chủ đề | Đã làm | Vì sao / giới hạn |
|---|---|---|
| Mặc định stack Docker | `docker-compose.yml`: `DF_AUTH_MODE: ${DF_AUTH_MODE:-accounts}`; `make docker-up` (= `up`, `docker-up-accounts`) đặt `DF_AUTH_MODE=accounts` và tile mẫu `A6NMZ7:28` | Bản local thật đã chạy accounts từ 30/11; lệnh thường dùng nay khớp thực tế |
| Đường local giữ nguyên | `make docker-up-local` (`DF_AUTH_MODE=local`); `Settings.auth_mode` vẫn `local`, nên pytest, `make docker-test`, host dev và ma trận hai chế độ không đổi | Trọng chọn "chỉ stack Docker"; không xoá chế độ một người dùng |
| E2E thật | `e2e/real-auth.ts` (globalSetup khi `E2E_REAL=1`) đăng nhập bằng `E2E_EMAIL`/`E2E_PASSWORD`, ghi phiên + cờ onboarding vào `test-results/.auth/real-state.json` (git-ignore); `make docker-e2e` đọc thêm `E2E_ENV_FILE` (mặc định `~/.config/degron-footprint/e2e.env`, ngoài repo). Ca share link bỏ qua ở accounts | Mật khẩu không vào repo; tài khoản riêng `e2e@localhost` (admin) để dự án thử không lẫn với dự án của Trọng |
| Test cấu hình | `test_local_stack_defaults_to_accounts_and_keeps_the_local_switch` đọc compose + Makefile | Hỏng nếu ai đảo lại mặc định hoặc xoá đường local |
| Luận văn | Chưa sửa `report/`; danh sách câu cần sửa ở `system/handoff-blockD-2026-11-30.md` §5 | Agent khác đang sửa `report/` |
| Kiểm | `[ĐO]` 02/12: host pytest `DF_AUTH_MODE=local` **585 pass / 3 skip**, `accounts` **565 pass / 23 skip**, 0 fail; `test_deploy_config.py` 10/10 (thêm test mặc định stack); `tsc`/ESLint sạch. Vitest toàn bộ khi máy bị tải nặng bởi tiến trình khác (load ~70): 14–16 ca **hết thời gian chờ**; chạy lại riêng 6 tệp có ca hỏng: **77/77 pass** (thay đổi không đụng `src/` hay `tests/`). E2E thật trên stack Docker ở **accounts** (đăng nhập `e2e@localhost`, LoRA-D mặc định): lượt 1 bị gián đoạn vì stack bị dừng từ bên ngoài lúc ~16:48Z (9 pass, không phải lỗi chức năng); lượt 2 **16 pass + 2 skip** (share link: `/v1/runs` tắt ở accounts; NF-06: mặc định LoRA-D), 4,8 phút. Sau lượt chạy: 109 dự án thuộc `admin@localhost`, 4 thuộc `e2e@localhost` (MSEL-04, RPT, CMP và "E2E real 1796143558104" còn lại từ lượt 1 bị gián đoạn), 0 không chủ; schema `0013`. | Stack thật để lại ở `accounts` |

## 43. A-1, A-2 và gộp câu đếm của danh sách dự án — 05/12/2026 (theo quyết định của Trọng qua phiên master)

Từ [manual-checks-2026-12-05](manual-checks-2026-12-05.md). **W-6 (§40) đã được Trọng duyệt ngày 05/12**: ghi công nguồn dạng một dòng ngắn cạnh nút bật lớp, nguyên văn của nhà cung cấp sau "?"; không đảo lại. **Migration 0014 không tạo** (quyết định cùng ngày).

| Chủ đề | Đã làm | Vì sao / bằng chứng |
| --- | --- | --- |
| A-1 tên nút ở bảng Accounts | Mỗi nút Lock/Unlock/Make researcher/Make administrator/Limits/Reset code có `aria-label` = `{chữ hiển thị}: {email}` (khoá i18n `{action}: {who}`); chữ hiển thị đứng đầu tên (WCAG 2.5.3) | Trước: bốn tên trùng nhau ở mọi dòng. Test: không có hai nút nào cùng tên truy cập, và chữ hiển thị nằm trong tên (`tests/auth.test.tsx`) |
| A-2 focus sau khi đóng hộp thoại | `Dialog` (`components/ui/index.tsx`) ghi nhớ phần tử đang focus lúc mở và trả focus về đó khi đóng, cả khi `open` chuyển false lẫn khi cha gỡ hộp thoại khỏi DOM | Trước: hộp thoại Limits bị gỡ nên focus rơi về `<body>`. Sửa ở primitive nên mọi hộp thoại hưởng. Test Escape (sự kiện `cancel`)/Cancel/Save; test **hỏng khi bỏ bản sửa** (đã thử). Trong StrictMode của bản dev, cleanup mô phỏng có thể bỏ qua việc trả focus ở lần mở đầu — chỉ ở dev |
| Gộp câu đếm theo trang | `workspace_store.project_counts_many` (3 câu `GROUP BY` cho cả trang) dùng trong `list_projects`; `project_counts` và `project_dict(s, p)` giữ nguyên cho một dự án | `[ĐO]` bản sao cô lập: 77 → **5** câu lệnh mỗi trang; 113 dự án: 108 → **12 ms**; 5 000: 111 → 14 ms; 20 000: 162 → 30 ms (`sort=updated`); `sort=analyses` ở 20 000: 220 → 128 ms (còn lại là subquery sắp xếp, chưa đổi). Tệp [tests/results/projects-listing-perf-2026-12-05b.json](app/tests/results/projects-listing-perf-2026-12-05b.json); tệp 05/12 cũ giữ làm bản "trước". Test: `test_project_list_counts_a_page_in_three_statements_and_agrees_with_the_per_project_count` |
| Ba điểm P3 (A-3, A-4, A-5) | Để nguyên | Quyết định của Trọng; còn trong danh sách chưa sửa ở manual-checks |
| Vitest `a11y.test.tsx` | Không đổi | Ca "Result … every layer" mất 34 s và "typed sequence" 18,6 s trên máy rảnh, hạn 60 s: **hết giờ khi máy tải** (lượt toàn bộ 05/12 có 1–3 ca hỏng vì việc này, chạy lại riêng cả 3 tệp 32/32). Chưa sửa hạn |

## 44. Kiểm lại giao diện sau khi Trọng sửa thanh điều hướng — 06/12/2026

Navbar mới (thanh trên cùng: `AppShell.tsx`, `ShortcutHelp.tsx`, `ui.css`, `styles.css`, `shell.json`) do Trọng sửa ở phiên khác; lượt này chỉ kiểm và sửa các lỗi lộ ra.

| Chủ đề | Đã làm | Vì sao / bằng chứng |
| --- | --- | --- |
| Tên nút ngôn ngữ | `aria-label` = `EN · Switch language to Vietnamese` (mã hiển thị nằm trong tên) | axe `label-content-name-mismatch` (WCAG 2.5.3) làm hỏng **22** ca Playwright (axe trên mọi trang, AUTH-15, UC-19, VIZ-03, CMP…); sau sửa chỉ còn 8 ca ảnh chuẩn |
| Ảnh chuẩn UX-01 | Cập nhật có chủ đích 8 ảnh (`new-analysis`, `model-card`, `result-*`, `tile-picker`, `about`, `sign-in`) sau khi xem ảnh thực tế | Navbar đổi bố cục (thanh trên cùng thay cho thanh bên) |
| Bảng quản trị ở 360 px | Thêm `TableScroll` (`components/ui/index.tsx`): vùng cuộn là `role="region"`, `tabIndex=0`, tên `"{bảng}, cuộn được"`; dùng cho 4 bảng ở `/admin` | Trên stack thật, axe `scrollable-region-focusable` ×2 ở 360 px (sáng và tối). 8 chỗ `ui-table__scroll` còn lại (Agreement, Job, AnalysisPanels ×2, ImportPages, BatchInput, Candidates, ModelComparisonView, Members, bảng dùng chung trong `ui/index.tsx`) **chưa đổi** — chưa đo ở 360 px, cùng nguy cơ |
| Trang Model ở 360 px | `.card { overflow-wrap: break-word }` | Thẻ "Model card…" chứa chuỗi không ngắt (ví dụ tên `not_authorized_by_research_execution`) làm trang rộng 423 px; sau sửa `scrollWidth` = 360 |
| Hạn thời gian `a11y.test.tsx` | Ba ca nặng 60 s → 180 s | 20, 36 và 18 s trên máy rảnh; hết hạn khi máy tải |

Kiểm `[ĐO]`: `tsc`, ESLint sạch; Vitest **332/332** (thêm một ca `TableScroll`); Playwright mock **48/48** (desktop + 360 px, gồm axe), Firefox/WebKit matrix 2/2; stack thật `accounts` (web build từ cây làm việc): navbar ở 1440 và 360 px, theme sáng/tối, `/projects` `/admin` `/model` axe 0 vi phạm, không cuộn ngang, nút ngôn ngữ đổi `lang` bằng bàn phím, 0 lỗi console; A-1/A-2 12/12 đạt lại. Lượt toàn bộ có lúc 1 ca hết giờ hoặc chập chờn (`a11y.test.tsx` trước khi nâng hạn; `auth.test.tsx` "local mode is unchanged" một lần, chạy lại riêng và cả tệp 21/21, lượt toàn bộ kế tiếp sạch): chưa tìm ra nguyên nhân gốc của ca `auth` đó, nghi tải máy.

**Bổ sung cùng ngày (kiểm cuối phiên):** quét axe + cuộn ngang ở 360 px trên **14 trang dữ liệu thật** (`/projects`, `/about`, `/sources`, `/privacy`, `/terms`, `/account`, `/import`, dự án có nhiều phân tích/job/dataset, `/analyses`, `/jobs`, `/datasets`, `/model-comparisons`) tìm thêm một lỗi: ở `/model-comparisons/<id>` bản đồ nhiệt (`.heatmap-scroll`) và bảng "Largest disagreements" cuộn ngang nhưng không focus được. Sửa: `tabIndex=0` + `role="region"` + tên (`Difference heatmap, scrollable`) và `TableScroll` cho bảng; quét lại **14/14 sạch**. Các `ui-table__scroll` khác **không bị axe báo** ở 360 px trên dữ liệu thật nên giữ nguyên (đính chính dòng "8 chỗ chưa đổi" ở bảng trên: không cần đổi khi chưa có bằng chứng). Ca `auth.test.tsx` "local mode is unchanged" chập chờn ba lần chỉ trong lượt chạy toàn bộ: nguyên nhân là `waitFor` mặc định 1 s cho bước chuyển trang + vẽ trang nhập khi các worker tranh CPU → nâng lên 15 s. Các lượt Vitest toàn bộ khi máy bị phiên khác làm tải lên 20–48 (xelatex, v.v.) hỏng 12–13 ca ở nhiều tệp (hết giờ), chạy lại khi máy rảnh sạch. Kết quả cuối `[ĐO]`: Vitest **332/332** (hai lượt, một lượt `--maxWorkers=4`), Playwright mock **50/50** ở bốn project, `tsc`/ESLint sạch, stack thật: navbar 0 lỗi, A-1/A-2 12/12, quét 360 px 14/14.

## 45. Giao diện quản trị riêng (`/admin/*`) — 06/12/2026 (theo [plan-admin-console-2026-12-06.md](../plan-admin-console-2026-12-06.md); Trọng chọn D1-A, D2-A, D3-C, D4-B)

| Chủ đề | Đã làm | Vì sao / lệch so với thiết kế |
| --- | --- | --- |
| Khung riêng | `src/admin/` (`AdminApp`, `AdminShell`, 8 trang) là **chunk tải trễ**: `App.tsx` chỉ nạp khi đường dẫn bắt đầu bằng `/admin`; khung có sidebar trái, không dùng `AppShell`. CSS ở `styles/admin.css`, bảng màu tối dùng chung khối token tối (`.admin-root` thêm vào selector) | D1-A: cùng SPA, nhưng mã quản trị không nằm trong bundle chính. FR-85/FR-89 nói "administration view" chung; việc tách khung không đổi hành vi |
| Điều hướng sau đăng nhập | `homeForRole()`/`homeFor()` trong `lib/auth.ts`; đăng nhập không có `?next=` thì quản trị viên (chế độ `accounts`) vào `/admin`; nút "Open workspace" nhớ lựa chọn trong `sessionStorage` (`df.landing`) đến hết phiên trình duyệt; đăng nhập mới xoá lựa chọn. Chế độ `local` giữ nguyên (vào `/`) | D2-A. `?next=` hợp lệ vẫn được ưu tiên |
| Lối vào | Mục "Admin" bị gỡ khỏi thanh điều hướng chung ở chế độ `accounts`; quản trị viên dùng mục "Administration" trong menu tài khoản. Người vận hành `local` không có menu tài khoản nên **giữ** mục "Admin" trên thanh | Kế hoạch §6 bước 5; `tests/auth.test.tsx` (RBAC-13) vẫn kiểm mục Admin ở chế độ local |
| Bộ chặn | `AdminApp`: khách → `/sign-in?next=…`; không phải quản trị viên → trang "Not allowed" không có khung quản trị | Chỉ là tiện lợi; `/v1/admin/*` vẫn tự từ chối (RBAC-01) |
| API mới (D3-C) | `GET /v1/admin/sessions`, `DELETE /v1/admin/users/{id}/sessions` (audit `sessions_revoked`, không thu hồi phiên của chính mình → 409), `GET /v1/admin/usage?days=` (đếm theo ngày UTC từ `audit_log` và `analysis_job`), `GET /v1/admin/mail` (đếm hàng đợi thư; **không** có địa chỉ, link hay nội dung). Thêm bộ lọc `q`/`state`/`role` cho `/v1/admin/users` và `action`/`days` cho `/v1/admin/audit` | `openapi.yaml`, `access.py` (ADMIN) và `EXPECT_KIND` trong `test_rbac.py` đã cập nhật. Không đếm "từ chối do hạn mức" vì hiện không có sự kiện audit cho việc đó |
| Dữ liệu không có | Trang Usage không có dung lượng theo ngày và số từ chối hạn mức | Cần thêm bảng/sự kiện; ngoài phạm vi D3-C |
| Giả lập | `frontend/mock/accounts.ts` có sessions, usage, mail, lọc và thu hồi phiên | Dùng cho Vitest và Playwright mock |

Kiểm `[ĐO]`: xem hồ sơ nghiệm thu `acceptance-admin-console-2026-12-06.md`.

## 46. Đối chiếu với design system "Degron Footprint" — 10/12/2026

Design system được trích từ chính mã này (artifact `Hh2mokBCfSC8NeFt2T1RJW`, phiên "Design system extraction and pipeline training diagram"); lượt này sửa những chỗ app lệch khỏi quy tắc của nó.

| Chủ đề | Đã làm | Vì sao |
| --- | --- | --- |
| Một nút primary mỗi màn | Nút của trạng thái trống ở `/projects` và ba tab của trang dự án, và nút "Read score set" (MaveDB) ở `/import` → `default` | Nút đầu trang ("New project", "New analysis") và "Validate file" cùng hiện với chúng: hai primary trên một màn |
| Legend của cấu trúc 3D | Chế độ "Colour by footprint" có thanh màu + ba mốc (giới hạn in ra) + một câu nói rõ là trung bình theo residue, cùng thang và giới hạn của ma trận; hàm chung `structureScale()` | Quy tắc evidence 1: thang màu chỉ hiện kèm legend và giới hạn. Trước đây chỉ pLDDT có legend |
| **Lỗi màu seed spread trên cấu trúc 3D** | Chế độ spread tô bằng `spreadColor` (xám → `SPREAD_HIGH`) với giới hạn spread của tile | Trước đây `residueColors` tô spread bằng `rawScoreColor` (PuOr) với giới hạn của raw score: một độ phân tán đọc ra như điểm có dấu. Có ca Vitest mới |
| Ô tile map | 40 → 44 px (`--target`); ô không chấm được dùng `--muted`/`--line`/`--subtle` thay cho `opacity: 0.45`, giữ kiểu viền mang trạng thái | Mọi phần tử bấm được ≥ 44 px; quy tắc Button: disabled không mờ bằng opacity |
| Giá trị viết thẳng → token | Cỡ chữ lệch thang (0.65–0.9 rem, 1.1 rem, 1.35 rem, SVG 10/11 px) → `--text-xs/sm/lg/xl`; bo góc 4/6/8 px → `--radius-sm`/`--radius`; độ đậm 600/700 → `--weight-*`; bóng tooltip → `--shadow`; bỏ fallback thừa (`var(--x, …)`, gồm `#a15c00`); `--radius-2` không tồn tại → `--radius-sm`; màu xám ngoài tile chuyển sang `lib/colors.ts` (`OUTSIDE_TILE_GREY`) | README design system: thang 12·14·16·18·22·28, hai bán kính, một bóng; mã hex trong component thoát khỏi `contrast.test.ts` |
| CSS chết | Bỏ `.tabs` và `.tabs button[aria-selected]` (nền accent) trong `styles.css` | `.tabs--segmented` đã ghi đè hết; nếu dùng lại sẽ ra tab trái với hướng dẫn Tabs |
| Giữ nguyên | Swatch legend 3 px (tile thu nhỏ); nền backdrop dialog `rgb(0 0 0 / 0.45)`; màu pLDDT (§ mục 3D ở trên, theo AlphaFold); spinner `ui-spin` (cần Trọng chọn: design system ghi "nothing loops") | |

Kiểm `[ĐO]`: `tsc`, ESLint sạch; Vitest **361/361** (thêm 3 ca ở `structure.test.tsx`); Playwright mock chromium-desktop `design`/`matrix`/`flows`/`visual`: 20 đạt, 8 hỏng đều là ảnh chuẩn UX-01 — **cùng 8 ca hỏng trên mã chưa sửa** (ví dụ sign-in 360 px: ảnh chuẩn cao 900 px, thực tế 1098 px), nên ảnh chuẩn đã cũ từ trước lượt này; **chưa cập nhật ảnh chuẩn**. Xem ảnh chụp mock (sáng/tối): tile map, legend cấu trúc (prob và raw), `/projects` trống, `/import`. Canvas WebGL trống trong Chromium headless nên màu trên mô hình 3D chưa được xem bằng mắt; chưa chạy trên stack thật.
