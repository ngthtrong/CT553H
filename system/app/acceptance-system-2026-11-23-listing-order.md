# Biên bản nghiệm thu — thứ tự "newest first" của danh sách job và lịch sử (migration 0009) — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23-listing-order.json](acceptance-system-2026-11-23-listing-order.json).
Các biên bản trước giữ nguyên (gần nhất: [22/11](acceptance-system-2026-11-22.md)). Nghiệm thu **phần mềm** cho một
lượt sửa duy nhất; không đổi `scientific_status`, không đóng G2/G3, không đổi model phục vụ, không chạm dữ liệu
nghiên cứu. **Có migration mới** (`0009`, xem §4 về xung đột số hiệu). Code chưa commit.

Tên tệp có hậu tố `-listing-order` vì cùng ngày 23/11 có việc khác đang làm trong bản làm việc chính
(migration `0009_clinvar_snapshots` và `0010_uniprot_features`, chưa commit); hai lượt không được ghi chung một biên
bản.

## 1. Lỗi được sửa `[ĐO]`

Hai danh sách của API hứa "mới nhất trước" nhưng sắp theo `created_at DESC` với khoá phá thế bằng UUID của hàng —
UUID ngẫu nhiên, không mang thứ tự — nên các hàng ghi trong **cùng một tick đồng hồ** trả về theo thứ tự tuỳ ý:

| Danh sách | Nguồn thế bằng | Hậu quả trước khi sửa |
| --- | --- | --- |
| `GET /v1/projects/{id}/jobs` (`backend/api/jobs.py`) | Hai job gửi liên tiếp có thể trùng `created_at` (micro giây, nhưng là một tick trên máy nhanh) | `tests/test_jobs.py::test_job_listing` hỏng ngắt quãng (quan sát 23/11/2026 trong một lượt `-p no:randomly` đầy đủ) |
| `GET /v1/projects/{id}/analyses` (`backend/api/workspace_store.py`) | **Mọi** analysis worker lưu trong cùng một giây: `analysis_run.created_at` là mốc snapshot (`generated_at`), bị cắt về giây có chủ đích | Đo được: 8 analysis của một job 8 item **đều** trùng `created_at`, lịch sử xếp theo UUID (ví dụ lưu thứ 5, 7, 6 lên đầu) thay vì mới nhất trước |

Hai lần đo trên bản chưa sửa, cùng tập hàng, so với thứ tự chèn:

* job (8 job, `created_at` bị đặt bằng nhau bằng SQL để tái lập thế bằng): thứ tự cũ **≠** thứ tự chèn;
* analysis (1 job 8 item, worker `drain()`): thứ tự cũ **≠** thứ tự chèn, ba hàng đầu là analysis lưu thứ **5, 7, 6**;
  sau khi sửa là **8, 7, 6** (đúng đảo thứ tự lưu).

Không nới lỏng test: cả hai danh sách vẫn phải trả về đúng thứ tự "mới nhất trước".

## 2. Cách sửa

Cột `seq` (bigint, NOT NULL, server default 0) trên `analysis_job` và `analysis_run` mang **thứ tự chèn**.
`db/models.py::next_seq()` điền nó như column default: micro giây từ epoch, lấy từ một đồng hồ không lặp lại và không
lùi trong một process. Hai danh sách sắp theo `seq DESC` và giữ id của hàng làm khoá phá thế cuối, nên thứ tự là toàn
phần trong mọi trường hợp. Hai index liệt kê theo project chuyển từ `created_at` sang `seq`.

Chọn `seq` thay vì hai hướng còn lại vì `analysis_run.created_at` **phải** giữ độ phân giải giây (đó là mốc snapshot
đã đưa vào `result`/`provenance` và bản xuất): tăng độ phân giải mốc thời gian sẽ đổi ngữ nghĩa snapshot, còn khoá phá
thế phụ thì không có cột nào phản ánh thứ tự chèn. Giới hạn đã ghi: `seq` so sánh được giữa các process đến micro
giây nhưng chỉ bảo đảm tăng ngặt trong **một** process; hàng chèn ngoài ORM giữ default 0 và rơi về khoá phá thế id.
Hàng cũ được backfill 1..N theo `created_at` từng bảng, thấp hơn mọi giá trị đồng hồ nên giữ thứ tự tương đối và vẫn
cũ hơn hàng chèn sau.

**Không chạm:** index hàng đợi `(state, created_at)` và `worker.py` — worker vẫn nhận job cũ nhất theo `created_at`,
tính công bằng của hàng đợi không đổi. Các danh sách `created_at DESC, id` khác (`project`, `import_dataset`,
`comparison`, `model_comparison`) để nguyên: mốc của chúng lấy từ `workspace_store.now()` đủ micro giây và chỉ có một
process ghi, nên cùng thế bằng đòi hai lần chèn trong một micro giây. `created_at`, snapshot và OpenAPI không đổi;
`seq` không lộ ra API.

Tệp đổi: `backend/db/models.py`, `backend/api/jobs.py`, `backend/api/workspace_store.py`,
`backend/migrations/versions/0009_insertion_order.py` (mới), `system/db-design.md` §10e, và bốn test mới cùng ba
khẳng định `schema_revision` 0008 → 0009 (`tests/test_jobs.py`, `tests/test_workspace_api.py`,
`tests/test_workspace_schema.py`, `tests/test_admin.py`, `tests/test_backup.py`).

## 3. Kết quả kiểm thử `[ĐO]`

| Nhóm | Lệnh | Kết quả |
| --- | --- | --- |
| Backend host, SQLite | `.venv/bin/python -m pytest -p no:randomly` | **362 pass**, 14 skip (161 s) |
| Backend host, PostgreSQL 16 (`df-pg-dev`, cổng 55432) | tương đương `make test-pg` | **356 pass**, 20 skip — ba lượt liên tiếp (248 s / 384 s / 269 s) |
| Backend trong image, PostgreSQL 16 | `docker compose --profile tools run --rm --no-deps test` (CSDL riêng, xem §4) | **356 pass**, 20 skip (227 s) |
| Backend trong image, SQLite | cùng lệnh, `DF_TEST_BACKEND=sqlite` | **362 pass**, 14 skip (167 s) |
| Tĩnh | `ruff check backend etl tests ops`, `mypy … --explicit-package-bases`, kiểm `openapi.yaml` | ruff sạch; mypy **58 tệp** không lỗi; `openapi.yaml` valid |

Image dùng sẵn `degron-footprint/backend-dev:1` (không dựng lại; mã nguồn được bind-mount từ worktree). Stack đang
chạy của người dùng **không bị dựng lại hay khởi động lại**: lượt trong container chạy với `--no-deps` trên container
`db` đã healthy.

Test hồi quy mới (đều fail trên thứ tự cũ, trừ ca migration):

* `tests/test_jobs.py::test_job_listing_is_newest_first_within_one_clock_tick` — 8 job, `created_at` bằng nhau, kiểm
  cả phân trang;
* `tests/test_jobs.py::test_saved_analyses_of_one_job_are_listed_newest_first` — 8 analysis worker lưu trong một giây;
* `tests/test_workspace_api.py::test_hist02_history_is_newest_first_within_one_second` — 5 lần lưu liên tiếp qua API;
* `tests/test_workspace_schema.py::test_migration_0009_insertion_order_up_and_down` — lên/xuống, hoán index, và
  backfill 1..N đúng thứ tự `created_at`.

## 4. Xung đột số hiệu migration — **cần quyết định trước khi gộp**

Bản làm việc chính (`/home/ngthtrong/CT553H`, chưa commit) **đã có** `0009_clinvar_snapshots.py` và
`0010_uniprot_features.py`; worktree này dựa trên commit chưa có hai tệp đó, nên migration ở đây cũng mang số `0009`.
Hai nhánh không thể gộp nguyên trạng. Khi gộp, lượt này phải đổi số:

1. đổi tên `backend/migrations/versions/0009_insertion_order.py` → `0011_insertion_order.py`, đặt `revision = '0011'`,
   `down_revision = '0010'`;
2. đổi ba khẳng định `schema_revision`/`migration_head` `'0009'` → `'0011'`
   (`tests/test_workspace_schema.py::test_head_has_all_workspace_tables`, `tests/test_admin.py`,
   `tests/test_backup.py`) và tên test `test_migration_0009_*`;
3. đổi tiêu đề `## 10e` trong `system/db-design.md` và các chỗ ghi "0009" trong biên bản này.

Không tự ý đổi trong worktree này vì `0010` không tồn tại ở đây (alembic sẽ không giải được `down_revision`).

**Hệ quả đã quan sát:** một lượt PostgreSQL trên host hỏng ở `test_migrations_on_postgres`
(`Can't locate revision identified by '0010'`), và lượt trong container cũng hỏng đúng ca đó. Nguyên nhân là
`test_migrations_on_postgres` hạ/nâng **chính CSDL dùng chung** trỏ bởi `DF_TEST_PG_URL`, mà CSDL `postgres` và
`degron` của stack compose đang bị đóng mốc `0010` bởi việc đang làm kia (đã xác nhận bằng `psql`). Không liên quan
đến thay đổi của lượt này: chạy lại trên một CSDL riêng (`df_gate_insertion_order`, đã tạo rồi **xoá** sau khi đo)
thì đủ 356 pass. Hai phiên làm việc dùng chung một server PostgreSQL sẽ còn đụng nhau ở ca test này.

## 5. Chưa kiểm / chưa làm

- **Chưa commit** và chưa push; nhánh `claude/jovial-heisenberg-da5245`.
- Chưa chạy frontend (Vitest/Playwright/e2e): thay đổi nằm hoàn toàn ở backend và không đổi hợp đồng OpenAPI, nhưng
  cổng giao diện của plan-system §8 **chưa** chạy lại trong lượt này.
- Chưa đo lại độ trễ (`make latency`) và chưa chạy `/security-review`.
- `project`, `import_dataset`, `comparison`, `model_comparison` vẫn phá thế bằng UUID (xem §2); chưa đo thế bằng thực
  tế trên bốn bảng đó.
- Thứ tự nhận job của worker (`worker.py`, `priority desc, created_at, job_id`) **không** đổi trong lượt này; nếu
  muốn FIFO theo thứ tự chèn thì phải sửa riêng kèm bằng chứng riêng.
- Backfill viết một câu `UPDATE` cho mỗi hàng; đúng với CSDL cục bộ cỡ luận văn, chưa đo trên bảng lớn.

## Bổ sung 29/11/2026 — đánh lại số khi gộp vào `main`

Khi gộp nhánh `claude/jovial-heisenberg-da5245` vào `main`, migration được đổi thành
`0011_insertion_order.py` (`revision = '0011'`, `down_revision = '0010'`) đúng theo §4; các khẳng định
`schema_revision`/`migration_head`, tên test `test_migration_0011_insertion_order_up_and_down` và mục `## 10i`
trong `system/db-design.md` đổi theo. Các chỗ ghi "0009" ở trên là trạng thái lúc lập biên bản.
