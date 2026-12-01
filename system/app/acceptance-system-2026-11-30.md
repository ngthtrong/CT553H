# Biên bản nghiệm thu — khối D, D2–D6: tài khoản, phân quyền, giao diện, kiểm thử bảo mật — 30/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-30.json](acceptance-system-2026-11-30.json). Kế hoạch:
[plan-blockD-2026-11-29.md](../plan-blockD-2026-11-29.md) §4–§8; quyết định phạm vi:
[scope-change-2026-11-29.md](../scope-change-2026-11-29.md). Biên bản trước
[acceptance-system-2026-11-29b](acceptance-system-2026-11-29b.md) giữ nguyên.

Nghiệm thu **phần mềm, chưa triển khai** (cổng ra của D6). Không đổi `scientific_status`
(`development_not_gate_closure`), không đóng G3, không đổi model mặc định của profile local
(`esm2-35m-lora-d-aa4fc2b7`, kiểm qua `/healthz`). **Migration mới `0012`**; CSDL ứng dụng thật **vẫn ở `0011`** —
mọi phép thử trên dữ liệu thật chạy trên **bản sao** volume (project Docker `degron-d6`, tag image riêng).

## 1. Đã làm gì

| Phase | Nội dung | Ghi lệch |
| --- | --- | --- |
| D2 | Migration `0012` (tài khoản, phiên, token email, hộp thư ra, nhật ký kiểm toán, hạn mức, cài đặt, thành viên dự án, `project.owner_id`, `analysis_job.submitted_by`); lệnh `admin_cli assign-owner` | DEVIATIONS §34 |
| D3 | `/v1/auth/*`: đăng ký tự do + xác minh email + trần tài khoản, đăng nhập (Argon2id, cookie `HttpOnly`/`SameSite=Lax`/`Secure` ở public, khoá sau 5 lần), đổi/đặt lại mật khẩu, xoá tài khoản chuyển/xoá dự án; thư qua outbox/SMTP nền; `admin_cli create-admin` | §35 |
| D4 | Bảng quy tắc cho mọi route + dependency toàn ứng dụng, lọc theo thành viên trong CSDL, 403/404 theo bảng D1, hạn mức, worker kiểm người gửi, route chia sẻ/lời mời/quản trị người dùng; `/v1/runs*` tắt ở `accounts` | §36 |
| D5 | Giao diện: đăng nhập/đăng ký/xác minh/quên–đặt lại/tài khoản, thành viên, quản trị người dùng, trang Khách, quyền riêng tư/điều khoản; mock có chế độ `accounts`; bản dịch | §37 |
| D6 | `/security-review` + lọc dương tính giả; sửa **hai lỗi bảo mật** (chiếm tài khoản bằng đăng ký trước; IDOR qua `compare_with`) và **một lỗi do e2e thật bắt** (`/v1/auth/me` tiêu bucket chung → 429) | §38 |

## 2. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với 29/11 (b) |
| --- | --- | --- |
| Tĩnh backend | ruff sạch; mypy 71 tệp; `openapi.yaml` valid; TRACE-01…05 | +8 tệp |
| Backend host nhanh, `DF_AUTH_MODE=local` | **557 pass**, 1 skip | 492 → 557 |
| Backend host nhanh, `DF_AUTH_MODE=accounts` | **537 pass**, 21 skip (20 ca `local_only`: link chia sẻ tắt và CLI chưa có đăng nhập; 1 skip sẵn có) | mới |
| Docker PostgreSQL 16 (`local`) | **554 pass**, 20 skip | 489 → 554 |
| Docker SQLite (`local`) | **573 pass**, 1 skip | 508 → 573 |
| Docker PostgreSQL 16 (`accounts`) | **534 pass**, 40 skip | mới |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch | — |
| Vitest | **319/319** (+18 AUTH-15/RBAC-13) — chạy ở D5; D6 không đổi frontend | 301 → 319 |
| Playwright mock | **50/50** (+4 luồng tài khoản với axe hai theme và 360 px, +4 ảnh chuẩn Đăng nhập; 24 ảnh cũ không đổi) — chạy ở D5 | 42 → 50 |
| E2E thật, LoRA-D mặc định, bản sao CSDL ở `0012` | **17 pass**, 1 skip (NF-06) — mã cuối | như 29/11 |
| E2E thật, npz mặc định, bản sao, **giới hạn 2 nhân/12 GB** | **18/18** sau bản sửa bucket; trước sửa 2 lượt mỗi lượt hỏng 1 ca vì 429 | như 29/11 |
| Migration `0012` trên dữ liệu thật (bản sao) | lên `0012`, 103 dự án giữ nguyên, 0 tài khoản | mới |

Phần các bộ test: AUTH-01…10, 12…14 (`tests/test_auth.py`), RBAC-01…12 (`tests/test_rbac.py`, ma trận **79 route ×
7 actor** sinh từ `app.routes`), test migration `0012` up/down và so cấu trúc với `0011`, `test_admin_cli.py`.

## 3. Rà bảo mật (D6)

`/security-review` trên mã khối D: một lượt tìm, mỗi phát hiện một lượt lọc riêng. Theo ngưỡng của skill (độ tin ≥ 8)
**không có phát hiện nào được báo**; hai phát hiện chấm 6–8 vẫn được sửa vì là lỗi thật:

| Phát hiện | Mức | Sửa | Test |
| --- | --- | --- | --- |
| Chiếm tài khoản bằng đăng ký trước địa chỉ của người khác | Trung bình | Link xác minh mang mật khẩu/tên của chính lần đăng ký sinh ra nó | `test_auth03_preregistration_cannot_hijack_the_owner_of_the_address` |
| IDOR qua `?compare_with=` (dò id, đọc xác suất từng ô của phân tích khác dự án) | Thấp–trung bình | Kiểm quyền id trong query như id trong đường dẫn | `test_rbac02_compare_with_in_the_query_is_checked_like_the_path` |

Danh sách những gì đã rà và không thấy lỗi ở DEVIATIONS §38.

## 4. Chưa kiểm / còn chờ

- **Chưa triển khai**; CSDL ứng dụng thật vẫn `0011`, image thật chưa build lại. Áp `0012` lên CSDL thật cần
  `make backup` và Trọng đồng ý (container `api` tự nâng khi khởi động).
- Chưa kiểm tay a11y các màn tài khoản (trình đọc màn hình); chỉ axe và kiểm tiêu điểm tự động.
- 23 câu giới hạn tiếng Việt mới chờ duyệt (`i18n-review-2026-11-29.md`, mục A).
- AUTH-11 (xoá sau 30 ngày) để D10; SEC-07 để D8; e2e thật ở chế độ `accounts` để D11.
- CLI/client Python chưa đăng nhập được với instance `accounts`.
- Số đo trên 2 nhân là mô phỏng x86, chưa đo trên ARM.
- Không commit.
