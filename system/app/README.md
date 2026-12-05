# system/app

**Trạng thái hiện tại (05/12/2026).** Mã ứng dụng đã triển khai các chức năng workspace, job, import/comparison và profile tài khoản `public`. Stack Docker local chuẩn chạy `accounts`, schema `0013`, LoRA-D mặc định; kiểm khởi động 05/12 và hồ sơ nghiệm thu 02/12 được ghi tại [acceptance-system-2026-12-02.md](acceptance-system-2026-12-02.md). Profile `public` chỉ được kiểm cấu hình trên máy local ngày 30/11 ([DEVIATIONS.md](DEVIATIONS.md) §39), chưa triển khai công khai; D11 tạm hoãn. Quyết định cổng miền A+B của Trọng đã triển khai, còn GVHD chưa ghi nhận theo hồ sơ hiện có ([plan-system.md](../../plan-system.md) mục 1.6). Kiểm tay 05/12 và giới hạn của từng kết quả: [manual-checks-2026-12-05.md](manual-checks-2026-12-05.md).

> Historical context (29 Oct 2026): the sections below retain baseline implementation notes and older checks. Current implementation and dated local evidence are summarized above and in [current scope/status](../README.md). Public sharing and external hosting are outside the current acceptance; the separately checked `public` profile is not a public deployment.


Code of the degron-footprint tool. Read [../README.md](../README.md) for the design first.

**Historical status note (3 Nov 2026):** this paragraph records the state at that date. Later dated implementation and verification are described in the current status above; the [Workspace UI v2 review](../design/workspace-ui-v2/README.md) remains a separate fixture prototype. R3 retains the existing gate and adds the A+B transfer warning; this does not establish scientific validation or close `scientific_status`.

| Part | State (22 Oct 2026) |
|---|---|
| [backend/](backend/README.md) | Written and tested on SQLite: API, ETL, migration, tests. PostgreSQL and Docker not run |
| `frontend/` | Written by the frontend task; `docker-compose.yml` expects `./frontend/Dockerfile` |
| [DEVIATIONS.md](DEVIATIONS.md) | Where the code departs from, or must choose beyond, the design documents; open items |

The Makefile uses Bash and `.venv/bin/` paths: run its targets under Linux/WSL, using the app's own environment. The root Windows `.venv` and `.cmd` launchers belong to research training. Node/npm commands for the frontend are documented in [frontend/README.md](frontend/README.md).

Backend checks are `make test`, `make test-fast`, `make lint`, `make typecheck` and `make contract` from this directory. Frontend scripts include `npm test`, `npm run typecheck`, `npm run lint`, `npm run build` and `npm run e2e`. Historical pass counts in the subdirectory READMEs do not validate planned v0.2 routes or establish that the current expanded contract/types are in sync.

Common tasks: `make -C system/app help`. Development API for the frontend:
`make -C system/app dev-api` (http://127.0.0.1:8000, CORS for http://localhost:5173).
