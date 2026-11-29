# Biên bản nghiệm thu — sửa lỗi kiểm tra ký tự điều khiển trong text người dùng — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23-control-chars.json](acceptance-system-2026-11-23-control-chars.json). Các biên bản trước giữ
nguyên ([18/11 lượt 1](acceptance-system-2026-11-18.md), [lượt 2](acceptance-system-2026-11-18b.md),
[đóng đợt 1–2](acceptance-system-2026-11-18c.md), [22/11](acceptance-system-2026-11-22.md)). Nghiệm thu **phần mềm**
cho đúng một lỗi; không đổi `scientific_status`, không đóng G2/G3, không đổi model phục vụ mặc định, không có
migration mới (vẫn `0008` trên nhánh này). Code chưa commit.

Phạm vi: lỗi kiểm tra đầu vào có sẵn làm ca fuzz hợp đồng
`tests/test_contract.py::test_api50_contract[POST /v1/projects]` thất bại không đều — đã làm hỏng cổng Docker hai lần
ngày 23/11/2026, cả hai lần với một `name` do schemathesis sinh ra có chứa ký tự NUL.

## 1. Tái hiện lỗi `[ĐO]`

Trên stack đang chạy (`degron-footprint`, PostgreSQL 16, mã của bản làm việc chính):

```
curl -s -X POST http://127.0.0.1:8080/v1/projects -H 'Content-Type: application/json' \
  --data-binary $'{"name": "a\u0000b"}'
→ HTTP 503  {"code":"SERVICE_UNAVAILABLE","message":"The database is unavailable. Try again later.","field":null}
log: ERROR api.errors database error: DataError
```

Cùng kết quả 503 khi NUL nằm ở `description`. Một dự án tên `a\u0007b\u001bc` (BEL + ESC) thì **được nhận 201** và
lưu nguyên ký tự điều khiển vào cột `project.name`; bản ghi thử này đã được xoá lại
(`DELETE /v1/projects/f1923f38-…?confirm=true` → 204).

**Phân loại chính xác lớp lỗi** (insert trực tiếp vào PostgreSQL 16 trong một CSDL nháp):

| Đầu vào | Ngoại lệ thô | Handler trả về |
| --- | --- | --- |
| NUL `U+0000` | `sqlalchemy.exc.DataError` | 503 `SERVICE_UNAVAILABLE` (handler `SQLAlchemyError`) |
| surrogate lẻ `U+D800` | `builtins.UnicodeEncodeError` | 500 `INTERNAL_ERROR` (handler `Exception`) |

Báo cáo lỗi ghi `IntegrityError`; lớp thực tế là `DataError` — cùng một handler, cùng 503. Trường hợp surrogate lẻ là
lỗi server **thứ hai**, khác lớp, mà `not_a_server_error` của schemathesis cũng bắt; nó cũng được đóng trong lượt này.
Cả hai đều không tái hiện trên SQLite vì SQLite nhận NUL trong giá trị text.

## 2. Thay đổi

| Tệp | Thay đổi |
| --- | --- |
| `backend/degron_footprint/validation.py` | thêm `find_control_char()` và `check_text()`: từ chối ký tự thuộc Unicode category `Cc` (C0/C1) và `Cs` (surrogate lẻ); `allow_newlines` cho phép đúng `\n` và `\t`. Chỉ kiểm ký tự — kiểu và độ dài vẫn do caller giữ |
| `backend/api/routers/projects.py` | `_text()` gọi `check_text()` sau các kiểm độ dài hiện có; `description` dùng `multiline=True` (ô textarea ở `ProjectsPage.tsx`) |
| `backend/api/importer.py` | `parse_metadata()` kiểm cả 10 trường metadata với code `IMPORT_INVALID` (prose `reference_description`/`rights_note` cho phép xuống dòng) — trước cả truy vấn `next_revision` dùng `name`; `_row()` loại dòng có ký tự điều khiển ở `peptide_id`, `replicate_id`, `missing_reason`, `uniprot_id`, `reference_release` với issue `CONTROL_CHARACTER`, trước khi `uniprot_id` đi vào tra cứu protein |
| `backend/api/jobs.py` | `input_id` của peptide và của protein nhập tay |
| `backend/api/routers/datasets.py` | `replicate_id` của comparison |

Giữ nguyên giới hạn độ dài cũ và **tập mã lỗi trong `system/openapi.yaml`**: dùng `INVALID_REQUEST` (422) và
`IMPORT_INVALID` (422) đã có; không thêm mã mới (`make contract` vẫn valid). `CONTROL_CHARACTER` là code của
`ValidationIssue` theo dòng, mà schema khai báo là string tự do, không thuộc enum của `Error`.

**Quy tắc đã chọn:** `\r` bị từ chối ở cả `description` (không tự ý chuẩn hoá CRLF → LF, vì sẽ sửa thầm nội dung
người dùng lưu). Trình duyệt trả về `\n` cho giá trị textarea nên giao diện hiện tại không bị ảnh hưởng; một client
khác gửi CRLF sẽ nhận 422 có tên trường.

## 3. Kết quả kiểm thử `[ĐO]`

| Nhóm | Lệnh | Kết quả |
| --- | --- | --- |
| Hai tệp theo yêu cầu | `.venv/bin/python -m pytest tests/test_workspace_api.py tests/test_contract.py -q` | **90 pass** |
| Backend đầy đủ, SQLite | `python -m pytest` | **373 pass**, 14 skip (135 s) |
| Backend container, PostgreSQL 16 | `make docker-test` (trừ một ca, xem §5) | **366 pass**, 20 skip, 1 deselect (224 s) |
| Tĩnh backend | `ruff check`, `mypy`, kiểm `openapi.yaml` | ruff sạch; mypy **58 tệp** không lỗi; `openapi.yaml` valid |

Ca hồi quy mới (REG-01 của `system/test-plan.md` §6.2):

- `tests/test_workspace_api.py::test_hist01_control_characters_refused` — 6 ký tự × 2 trường × (POST, PATCH): NUL,
  BEL, ESC, DEL, VT, surrogate lẻ. Khẳng định **câu trả lời của API** (422, `INVALID_REQUEST`, đúng tên trường, body
  khớp schema `Error`) và **không có bản ghi nào được tạo** / tên cũ không đổi — không khẳng định hành vi của CSDL,
  nên đúng trên cả SQLite và PostgreSQL.
- `::test_hist01_newlines_only_in_the_description` — `\n`/`\t` hợp lệ ở `description`, bị từ chối ở `name`; `\r` bị
  từ chối ở cả hai.
- `::test_control_characters_refused_in_the_other_text_fields` — `peptides[].input_id`, `protein.input_id`,
  `replicate_id`.
- `tests/test_import.py::test_imp01_control_characters_in_metadata_and_rows` — `metadata.name` → 422
  `IMPORT_INVALID`; `rights_note` nhiều dòng → 201; 4 dòng upload → 3 bị loại `CONTROL_CHARACTER`, 1 hợp lệ,
  `committable` false, commit bị từ chối 409 `IMPORT_INVALID` (không phải 5xx).

## 4. Kiểm end-to-end trên PostgreSQL thật `[ĐO]`

Mã của nhánh này chạy bằng uvicorn trên một CSDL nháp `nulcheck` của container `db` (PostgreSQL 16), cổng 8099; CSDL
nháp đã bị **DROP** sau khi đo, CSDL ứng dụng `degron` không bị chạm:

| Request | Trả về |
| --- | --- |
| `{"name": "a\u0000b"}` | **422** `INVALID_REQUEST` — `"name" must not contain control characters; position 2 holds U+0000.`, `field: name` |
| `{"name":"ok","description":"a\u0000b"}` | **422**, `field: description` |
| `{"name": "a\u0007b\u001bc"}` | **422**, `U+0007` (trước đây 201) |
| `{"name": "a\ud800b"}` | **422**, `U+D800` (trước đây 500) |
| `{"name":"Follow-up of GENE1","description":"line one\nline two"}` | **201**, description giữ đúng xuống dòng |
| `GET /v1/projects` sau đó | `total: 1` — chỉ dự án hợp lệ |

Thông điệp lỗi chỉ nêu **một** codepoint và vị trí, theo đúng quy ước `_show()` đã có cho `sequence`; không trả lại
chuỗi đầu vào (SEC-02/NFR-09).

## 5. Chưa kiểm / cần biết

- **`tests/test_workspace_schema.py::test_migrations_on_postgres` bị deselect** trong lượt Docker. Nguyên nhân có
  trước và không liên quan thay đổi này: bản làm việc chính có hai migration **chưa commit** (`0009_clinvar_snapshots`,
  `0010_uniprot_features`) và đã stamp CSDL bảo trì `postgres` ở revision `0010`
  (`select * from alembic_version` → `0010`), còn nhánh này chỉ có tới `0008`, nên `downgrade(cfg, 'base')` báo
  `Can't locate revision identified by '0010'`. Chạy lại được sau khi nhánh có hai migration đó. Lỗi không nằm ở
  CSDL ứng dụng (`DF_TEST_PG_URL` trỏ CSDL bảo trì `postgres`).
- **Lỗ tương tự trong phần việc chưa commit, ngoài phạm vi nhánh này:** `POST /v1/projects/package`
  (plan-system 3.6, `package.restore`) tạo `Project` từ tên nằm trong manifest của tệp `.zip` người dùng tải lên —
  cũng là text của client đi thẳng vào cột text. Nhánh này không có `api/package.py` nên không sửa được ở đây; khi
  nhập phần đó, gọi `check_text(name, 'project.name')` (hoặc `allow_newlines=True` cho `description`) trước khi
  `restore()` ghi dòng.
- Không chạy Vitest / Playwright / `make docker-e2e`: thay đổi chỉ ở backend và không đổi hợp đồng. Giao diện chưa
  được kiểm lại cho thông điệp 422 mới (ô `name`/`description` hiện chỉ hiển thị `message` từ API).
- Không kiểm tay accessibility (vẫn như biên bản 22/11).
- `make docker-test` lượt đầu đã **tạo lại container `degron-footprint-db-1`** (compose coi cấu hình từ worktree là
  khác); volume `dbdata` và mật khẩu không đổi, sau đó `/healthz` = ok và danh sách dự án còn nguyên. Lượt thứ hai
  không tạo lại.
- Đã sao `.env` của bản làm việc chính vào `system/app/.env` của worktree (chmod 600, đã nằm trong `.gitignore`) để
  `make docker-test` dùng đúng mật khẩu của container `db` đang chạy; nếu không muốn giữ bản sao bí mật này thì xoá
  nó, nhưng `make docker-test` trong worktree sẽ tự sinh `.env` mật khẩu khác và không kết nối được.

## 6. Tài liệu đã cập nhật

- `system/test-plan.md` §6.2 — thêm ca **REG-01** (ngày 23/11/2026), trỏ tới NFR-08 và các id HIST-01, IMP-01, SEC-02.
- `system/srs.md` NFR-08 — "Input safety" nay nêu rõ việc từ chối ký tự điều khiển trước khi text vào lưu trữ, và
  tham chiếu REG-01.
- Các biên bản nghiệm thu cũ **không bị ghi đè**.

## 7. SHA-256 tệp đã sửa

```
630551c895688e12ad03014ae1b20ec08c85902a71e66ed5c0d5823c89ca46a9  backend/degron_footprint/validation.py
e22613925f45e36e44932ace9a9d0310827edcd1a66ce866dd47f94092bf8b20  backend/api/routers/projects.py
a8ffbf8c9addacb3e2d44c5111b2918ff1f11160a93ba654ac6ff0aa4342c2fd  backend/api/importer.py
7adb66490d69c1d72d1d0554d3e4d929de90997979eb8868ef953605bd00abcf  backend/api/jobs.py
d2ddc0fd370c8ab4609fa02d3ea7666b6455825ee2fcb22c4267f22b626491a3  backend/api/routers/datasets.py
9195c6cac4aef8f1c9343e5b2f0c0d234bbf42fe0df31c5b42d197f93987568c  tests/test_workspace_api.py
135f3f86523a5155115adfd1c95baf6e30c5f0a119d844b7fc601e6bcb06678e  tests/test_import.py
```
