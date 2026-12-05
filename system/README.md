# System: Degron Footprint Tool

**Trạng thái hiện tại (05/12/2026).** Stack Docker local chuẩn chạy ở chế độ `accounts`, schema `0013` và mặc định LoRA-D. Hồ sơ 02/12 ghi kiểm thử và E2E. Lượt kiểm khởi động 05/12 xác nhận lại cấu hình này. Profile `public` đã qua kiểm cấu hình trên máy local ngày 30/11. Triển khai công khai D11 vẫn tạm hoãn. Cổng miền R3 có thêm cảnh báo chuyển giao theo lựa chọn A+B của Trọng ngày 22/11. Hồ sơ hiện có chưa ghi nhận ý kiến GVHD về lựa chọn này. [Biên bản 02/12](app/acceptance-system-2026-12-02.md) · [Kiểm tay 05/12](app/manual-checks-2026-12-05.md) · [Kế hoạch hệ thống §1.6](../plan-system.md)

**Current software scope: v0.2, confirmed on 29 Oct 2026; status reconciled on 3 Nov 2026.** One local web application, React + TypeScript and FastAPI, for researchers prioritising single-amino-acid substitutions for experimental follow-up. The first-release requirements include single-peptide analysis, peptide batches, whole-protein tiling, ClinVar and approved reference annotations, experimental-data import for comparison, and persistent projects and analysis history.

This directory records requirements and design, **not acceptance of the planned extensions**. The baseline service wraps the frozen `m3-ext4.0-platt-v1` model. The [v3 research campaign](../research/README.md) has Kaggle development results and an unfinished local expansion; it has not promoted a replacement serving model or closed G2/G3. The working thesis is [../report/](../report/README.md); the proposal remains a historical draft.

The current visual review is [Workspace UI v2, 1 Nov](design/workspace-ui-v2/README.md), replacing the 31 Oct design direction. It is a separate HTML/CSS/JavaScript prototype with synthetic fixtures and tab-memory state, not the React baseline or an implemented persistent workspace. It is not connected to the backend or Figma.

## 1. Scope confirmed on 29 Oct 2026

| Topic | First-release scope | Boundary |
|---|---|---|
| Platform | React + TypeScript (Vite), FastAPI, local PostgreSQL 16; SQLite remains a test/baseline-development backend | One product and one local workspace; no account system or multi-tenant deployment |
| Operation | Browser and backend on the same computer, bound to loopback; CPU inference | No public website, hosting/VPS, domain, TLS or Internet availability acceptance requirement; reference downloads are a separate preparation step |
| Single peptide | 28 standard amino acids; 532 substitutions, matrix, ranking, CSV/JSON | Same mutation-level ΔPSI task and assay domain |
| Batch | A list/FASTA of 28-residue peptides; a background job with per-item outcomes | Configurable bounded input, cancellation, restart recovery and partial-failure reporting |
| Whole protein | One loaded human UniProt accession or one supplied protein FASTA; full 28-residue windows, step 23 | Report uncovered residues and unsuitable tiles; no full-protein biological-effect claim; keep overlapping tile contexts separate |
| Annotations | ClinVar missense, UniProt mapping and approved GPS reference evidence | Source version, attribution, reference-residue checks; unavailable/ambiguous mappings are explicit; no disease-probability inference |
| Experimental comparison | CSV/TSV import, validation preview, explicit commit into a project, aligned prediction/measurement comparison | Keep assay, units, replicates and provenance; no automatic relabelling, pooling or retraining |
| Projects and history | Create, rename, reopen, delete; save immutable analysis snapshots and imported datasets locally | Explicit save/submit consent; retain until deleted, no 30-day expiry for project history; no public sharing |
| Evidence | Model card, domain assessment and provenance in results and exports | Development benchmark is not independent validation; training-data overlays are labelled |

Whole-protein mode changes the number of inference tiles, not the model's 28-residue prediction unit. Imported observations are project data, not new training labels or proof of external validation.

## 2. Documents and status

The entries below preserve the scope and document map as of their dates; the later implementation and local-check status is summarized at the start of this file and in the dated records linked there.

| File | Current role |
|---|---|
| [srs.md](srs.md) | **v0.3 (22/11/2026)**: UC-01…13, FR-01…64 (FR-20 retired; FR-37…64 marked V3), NFR-01…24, CON-1…11 và truy vết. Tài khoản/triển khai công khai vẫn ngoài phạm vi (chờ D-S1) |
| [db-design.md](db-design.md) | Baseline DDL plus explicitly planned workspace/job/import migration (§11) |
| [openapi.yaml](openapi.yaml) | Baseline contract plus planned v0.2 operations marked `x-implementation-status`; legacy sharing deprecated |
| [api-spec.md](api-spec.md) | Validation, domain, batch, import, persistence and export behaviour |
| [ui-design.md](ui-design.md) | Existing single-tile screens plus first-release workspace, job and import screens |
| [test-plan.md](test-plan.md) | Local acceptance plan, including pending v0.2 cases |
| [implementation-plan-2026-11-16.md](implementation-plan-2026-11-16.md) | Detailed v0.2 work breakdown (WP0–WP12) traced to UC/FR/test IDs; planning only, not acceptance |
| [chapter-sync.md](chapter-sync.md) | Record of the scope changes applied to the thesis; remaining implementation work |
| [app/](app/README.md) | Baseline implementation and its historical checks; planned v0.2 extensions remain open |
| [design/](design/README.md) | Current Workspace UI v2 review prototype and earlier design research |

Read this README, SRS, data design, API contract/specification, UI design, then test plan. English design documents feed the English thesis; its Vietnamese abstract states the same scope.

## 3. Design decisions

| ID | Decision | Reason |
|---|---|---|
| D-1 | React + TypeScript and FastAPI, one local instance with PostgreSQL | Confirmed stack; interactive matrix and reusable Python inference |
| D-2 | Unsaved single-tile previews are transient; project saves, batch submissions and committed imports are persisted explicitly | Reopening projects and history requires durable storage and clear retention |
| D-3 | Compute scores on demand; save completed run snapshots, not all possible reference predictions | Traceability without precomputing the reference proteome |
| D-4 | 28-residue tiles, step 23, 1-based coordinates | Preserve the baseline feature domain and coordinate convention |
| D-5 | Domain status is attached to every tile; refuse known out-of-domain tiles by default, allow explicit warned override; unknown/borderline results carry warnings | Gate evidence and implementation must agree; R3 integration remains open |
| D-6 | Custom sequences are not silently matched to a canonical protein | Protein mapping requires an explicit, validated accession/release; annotations can be unavailable |
| D-7 | Public sharing and its expiring token flow are outside the accepted release | A local project workspace replaces sharing as the persistence use case |
| D-8 | Distinguish training observations, imported observations and predictions | Comparison does not itself establish independent validation |
| D-9 | Keep independent inference/runner calculations for numerical checks | Avoid checking one implementation against itself |
| D-10 | ClinVar is mandatory in release 1; record the loaded scope and snapshot | Show empty, unavailable and mapping-conflict states separately |
| D-11 | Licence/source gates apply to reference ETL; private project imports remain segregated | Import does not grant permission to redistribute or train |
| D-12 | Generate frontend types from the contract when implementing v0.2 | Documentation alone does not make the baseline client support new routes |
| D-13 | Durable jobs, run snapshots, dataset hashes and local deletion | Batch recovery and reproducible history require more than browser state |

## 4. Baseline evidence and outstanding work

The following are **historical records from the 22–23 Oct documents, not re-executed tests for v0.2**:

| Part | Recorded baseline evidence |
|---|---|
| Backend | 149 pytest cases; runner agreement on 92,337 cells; SQLite, ruff and mypy checks |
| Reference ETL | SQLite load: 20,431 proteins, 482,216 tiles, 92,337 training cells and 2,338,863 ClinVar variants; reported idempotence |
| Frontend | 131 vitest cases; Chromium mock/build/backend runs; single-tile UI and source/model pages |
| Contract | Baseline 13-path contract was reconciled with the code; new planned paths are not part of those results |

**Branch 2 implementation, 16–17 Nov 2026:** projects/history, durable peptide and whole-protein jobs with a separate
worker, experimental import/comparison, expanded exports, the R3 gate, local PostgreSQL 16 and the 13 v0.2 screens are
implemented; all 24 workspace operations are `implemented` in `openapi.yaml`. Measured results and open items:
[app/acceptance-2026-11-17.md](app/acceptance-2026-11-17.md) (backend 292 pass / coverage 96 %, Vitest 171, e2e mock 28,
e2e real backend 14, DEP-01/DEP-02 pass; PostgreSQL rerun, manual accessibility pass, LoRA-D serving and screenshots
remain open). The historical counts above are kept as history only.

**R3 gate integrated (16 Nov 2026):** screen PSI goes through the frozen logistic (tier 1) and typed/unscreened sequences through tier 2, with `measured_borderline`/`predicted_borderline`; the 4.0 comparison is gone (app/DEVIATIONS.md §7). Status remains `development_not_gate_closure`. Tile/reference mapping outside the training peptides and source terms remain data-quality checks, not hosting tasks.

## 5. Local operation and acceptance

There is one local application, not separate public/internal editions. Target components are the browser frontend, FastAPI, a local job worker using the same inference package, PostgreSQL and a local workspace file directory. Bind application listeners to `127.0.0.1`; allow only the configured loopback frontend origin. No third-party API receives user sequences.

Docker Compose packages these same local components; it is not a second deployment target and is not required for public hosting. Existing VPS/Caddy configuration is legacy code outside this release's acceptance scope. **17 Nov 2026:** every component runs in Docker (`db`, `api`, `worker`, `web`, `etl`; dev override with hot reload), ports bound to `127.0.0.1`; the optional LoRA-D model is a non-default frozen model (`WITH_LORA=1`). Record: [app/docker-validation-2026-11-17.md](app/docker-validation-2026-11-17.md); commands in [app/Makefile](app/Makefile) and [app/INSTALL.md](app/INSTALL.md) §0.

Acceptance is a clean local installation and execution of UC-01…10, close/reopen recovery of saved work, numerical agreement, import/annotation correctness and measured local resource use. Record the actual OS, CPU, RAM, dataset sizes and dependency versions; the old VPS sizing is not a requirement. Performance and input-limit defaults in the SRS are proposed until measured locally.

## 6. Documentation maintenance

Keep requirements, data design, API, screens and tests consistent. New routes and migrations are labelled planned until implemented and tested. [chapter-sync.md](chapter-sync.md) records the thesis scope update on 29 Oct; it does not imply that later v3 research or the review prototype has been integrated. Historical checks below and in the app READMEs were not rerun for the 3 Nov documentation reconciliation.
