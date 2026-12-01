# Kế hoạch thực thi khối D — tài khoản, phân quyền và triển khai công khai (nhóm 9 + nhóm 8) — 29/11/2026

Lập theo yêu cầu của Trọng ngày 29/11/2026 sau khi **D-S1 được xác nhận là có thực hiện**. Dùng để hướng dẫn một phiên
Sonnet 5.5 làm từng phase. Nguồn: [plan-system.md](../plan-system.md) §6c (nhóm 8), §6d (nhóm 9), §0 (R-1…R-12), §7
rủi ro; [tip-system.md](../tip-system.md) §2.5, §4; trạng thái code đo ngày 29/11 (dưới đây).

**Điều chỉnh sau D0 (29/11/2026):** Trọng chọn khác đề xuất ở Q2 (đăng ký tự do + xác minh email + trần tài khoản),
Q4 (có chia sẻ dự án), Q6 (30/5 ngày), Q8 (dịch vụ email). Các phase D1–D10 làm theo bảng điều chỉnh ở
[scope-change-2026-11-29.md](scope-change-2026-11-29.md) §3; khi hai tài liệu khác nhau, **biên bản D-S1 thắng**.

**Trạng thái 30/11/2026:** D0–D10 và phần hệ thống của D12 xong; **D11 tạm hoãn** theo quyết định của Trọng. Xem [handoff-blockD-2026-11-30.md](handoff-blockD-2026-11-30.md).

## 0. Đọc trước khi làm (bắt buộc)

1. `CLAUDE.md`, `plan-system.md` §0, §6c, §6d, §7, §8; `system/srs.md` §1.3, CON-8, NFR-09; `system/app/DEVIATIONS.md`
   §21 (lỗ phân quyền `/v1/admin` ở profile `vps`, đã chặn ở Caddy).
2. Biên bản mới nhất `system/app/acceptance-system-2026-11-29b.md` (head `0011`, PG 489 / SQLite 508, Vitest 301).
3. Quy tắc cứng của khối D:
   - **R-11:** profile local loopback là cấu hình chuẩn và **phải chạy y như cũ**: không bắt đăng nhập, không đổi
     contract cho client local. Mọi thứ mới bật bằng cấu hình `DF_AUTH_MODE=accounts` (mặc định `local`). Mọi bộ test
     chạy **cả hai** chế độ.
   - **R-12:** Claude **không** tạo tài khoản đám mây, tên miền, khoá API, không đẩy image/dữ liệu lên dịch vụ ngoài,
     không bấm triển khai. Claude viết cấu hình, script, checklist; **Trọng** làm các bước đó và gửi lại kết quả.
   - **R-4 contract-first, R-5 migration up/down trên SQLite và PG 16, R-8 không đổi model mặc định, R-10 DEVIATIONS +
     biên bản mới.** R-1/R-2 (nhãn trước số, thang màu) áp cho mọi màn mới.
   - Không mở cổng ra Internet khi 9.3 và 9.6 chưa pass (plan-system §7).
   - Không commit/push khi Trọng chưa yêu cầu; không sửa `.env`; không migrate CSDL Docker thật khi chưa `make backup`
     và chưa được Trọng đồng ý.
4. Dùng `mcp__ccd_turn__update_plan` theo từng phase; kết thúc mỗi phase bằng `wrap_up` và chờ Trọng cho qua phase sau.

## 1. Hiện trạng đo ngày 29/11 (điểm xuất phát)

| Thứ | Hiện có | Hệ quả cho khối D |
| --- | --- | --- |
| Xác thực | **Không có**. Mô hình "một người vận hành tin cậy" (CON-8) | Phải thêm từ đầu |
| Trang quản trị | `/v1/admin/*` mở theo `admin_allowed_networks` (mặc định `127.0.0.0/8`, `::1/128`); profile `vps` chặn `/v1/admin*` ở Caddy (SEC-06) | Ở chế độ `accounts`, thay bằng vai trò Administrator; giữ chặn Caddy làm lớp thứ hai |
| Chống ghi chéo trang | `api/middleware.py`: từ chối ghi khi `Sec-Fetch-Site: cross-site` hoặc `Origin` lạ; chỉ nhận `application/json` (SEC-03) | Nền tốt cho CSRF; cookie phiên cần `SameSite=Lax`/`Strict` + kiểm Origin như cũ |
| Giới hạn tần suất | `api/ratelimit.py`, theo client trong cửa sổ (`rate_limit_predict`, `rate_limit_reference`) | Mở rộng theo **người dùng** + IP; thêm bucket đăng nhập |
| Proxy công khai | Profile `vps`: `caddy:2-alpine`, cổng 80/443, `SITE_ADDRESS`, TLS tự động; **chưa từng triển khai** | Làm thành profile `public` đầy đủ (8.3) |
| Sở hữu dữ liệu | `project` không có chủ; `analysis_job`, `analysis_run`, `import_dataset`, `comparison`, `model_comparison` thuộc dự án; `prediction_run` (link chia sẻ) dùng token băm | Thêm `owner_id` ở `project`; mọi truy vấn lọc theo chủ |
| Migration | head `0011` | Khối D bắt đầu từ `0012` |
| Model | LoRA-D mặc định (p95 ≈ 28,1 s/tile, ~500 MiB RAM/worker); npz nhanh | Free tier nhỏ nhiều khả năng không phục vụ được LoRA-D (8.2) |

## 2. Phase D0 — Biên bản D-S1 và các quyết định (0,5 ngày) · Claude soạn, Trọng chốt

Tạo `system/scope-change-2026-11-<ngày>.md` (bảng D-S1 của plan-system §6c) và hỏi Trọng bằng `AskUserQuestion`
những điểm dưới đây; ghi phương án được chọn vào biên bản trước khi viết code. **Mặc định đề xuất** in đậm.

| # | Câu hỏi | Phương án | Hệ quả |
| --- | --- | --- | --- |
| Q1 | Mục đích bản công khai | **Demo bảo vệ + nhóm nghiên cứu nhỏ, có hạn** / dịch vụ mở cho mọi người | Quyết định hạn mức, thời gian chạy, chi phí |
| Q2 | Ai được đăng ký | **Mã mời do admin cấp** / tự đăng ký rồi admin duyệt / tự do | Chống lạm dụng; mã mời đơn giản nhất |
| Q3 | Khách (Guest) chạy demo không | **Có: chỉ tile mẫu có sẵn (ví dụ 3–5 tile), không lưu, không gõ chuỗi** / không | Có demo thì hội đồng xem được mà không cần tài khoản |
| Q4 | Chia sẻ dự án giữa người dùng | **Không ở đợt này** (mỗi dự án một chủ; link chia sẻ kết quả hiện có vẫn dùng được) / có (Chủ/Biên tập/Xem) | Có chia sẻ thì thêm `project_member` và ~2 ngày |
| Q5 | Model phục vụ ở bản công khai | **npz mặc định, LoRA-D tắt** (hoặc chỉ cho admin) / LoRA-D mặc định | Theo kết quả đo 8.2; cần biên bản phục vụ riêng theo `serving-policy.md` |
| Q6 | Thời hạn lưu dữ liệu người dùng | **Xoá tài khoản không hoạt động sau 90 ngày, báo trước 14 ngày; người dùng tự xoá bất kỳ lúc nào** / khác | Đưa vào trang quyền riêng tư (8.4) |
| Q7 | Đăng nhập bằng gì | **Mật khẩu (Argon2id) + phiên cookie** / OIDC (GitHub/Google) | OIDC cần đăng ký ứng dụng ở nhà cung cấp — việc của Trọng |
| Q8 | Gửi email (đặt lại mật khẩu) | **Không gửi email: admin đặt lại bằng mã một lần** / dịch vụ email | Không gửi email thì không cần SMTP/tài khoản ngoài |

Cập nhật trong cùng phase: `system/srs.md` §1.3 (phạm vi mới), CON-8 (thêm "trừ profile `public`"), NFR-09 (lưu trữ
khi có tài khoản), actor mới; ghi nhật ký plan-system §10. **GVHD ghi nhận riêng** — biên bản ghi "có" hoặc "chưa có".

Tiêu chí xong: biên bản có chữ ký Trọng; mọi Q1–Q8 có phương án; SRS và test-plan header khớp (TRACE-05 pass).

## 3. Phase D1 — 9.1 Mô hình quyền (0,5 ngày)

Bảng actor × quyền × tài nguyên trong `system/srs.md` (mục mới "Access model") và `system/db-design.md`:

| Tài nguyên / thao tác | Guest | Researcher (chủ) | Researcher (không phải chủ) | Administrator |
| --- | --- | --- | --- | --- |
| Model card, nguồn, About, điều khoản | xem | xem | xem | xem |
| Chấm tile mẫu (nếu Q3 = có) | có, không lưu | có | có | có |
| Chấm chuỗi tự do / tile bất kỳ | không | có (hạn mức) | có (hạn mức) | có |
| Dự án, phân tích, job, dataset, so sánh, gói dự án | không | CRUD của mình | **404** (không lộ là có tồn tại) | **không xem nội dung**; chỉ số đếm/trạng thái (như 4.2) |
| Link chia sẻ kết quả (`/v1/runs`) | xem nếu có token | tạo/xem | xem nếu có token | xem nếu có token |
| `/v1/admin/*`, quản trị người dùng, hạn mức | không | không | không | có |
| Đổi model mặc định | không | không | không | chỉ theo `serving-policy.md` (biên bản) — **không có nút trong giao diện** |

Ghi rõ: truy cập chéo trả **404**, không phải 403 (chống dò id). Use case mới: UC-14 Đăng ký/Đăng nhập, UC-15 Quản lý
tài khoản (đổi mật khẩu, xoá tài khoản + dữ liệu), UC-16 Quản trị người dùng (kích hoạt/khoá, cấp mã mời, đặt lại
mật khẩu), UC-17 Hạn mức. Tiêu chí xong: Trọng duyệt bảng; FR mới (FR-71…) có ID test `AUTH-`/`RBAC-` trong
test-plan; TRACE pass.

## 4. Phase D2 — 9.4 CSDL (1 ngày)

Migration `0012_accounts` (một migration, up/down sạch trên SQLite **và** PG 16, R-5):

- `app_user`: `user_id` (uuid), `email` (unique, chuẩn hoá chữ thường, `check_text`), `display_name`, `password_hash`,
  `role` (`researcher`|`admin`), `state` (`invited`|`active`|`locked`|`deleting`), `created_at`, `last_seen_at`,
  `failed_logins`, `locked_until`.
- `user_session`: `session_id_hash` (không lưu token thô), `user_id`, `created_at`, `expires_at`, `last_seen_at`,
  `user_agent_hash` (không lưu IP thô — NFR-09).
- `invite_code`: `code_hash`, `created_by`, `expires_at`, `used_by`, `used_at`.
- `audit_log`: `event_id`, `at`, `actor_id`, `action` (`login`, `login_failed`, `logout`, `user_activated`,
  `user_locked`, `role_changed`, `quota_changed`, `project_deleted`, `account_deleted`, `registry_reloaded`…),
  `target_id`, `detail` (JSON nhỏ, **không bao giờ chứa chuỗi protein, dữ liệu nhập hay mật khẩu**).
- `user_quota`: `user_id`, `max_projects`, `max_jobs_per_day`, `max_items_per_job`, `max_storage_bytes`.
- `project.owner_id` (FK `app_user`, **nullable** trong `0012` để dữ liệu local hiện có không vỡ; index
  `(owner_id, updated_at)`).
- Dữ liệu local khi chuyển sang `accounts`: lệnh vận hành `python -m ops.assign_owner --email <admin>` gán mọi dự án
  `owner_id IS NULL` cho một tài khoản admin (**không** làm trong migration; có `--dry-run`).

Test: `test_workspace_schema.py` thêm `test_migration_0012_up_and_down` (cả hai backend), các khẳng định head
`'0011'` → `'0012'` (`test_admin.py`, `test_backup.py`, `test_workspace_schema.py`); `ops/backup.py` gồm bảng mới;
`db-design.md` §10j. Gói dự án (3.6): **không** mang `owner_id`, nhập luôn gán cho người nhập.

## 5. Phase D3 — 9.2 Xác thực (2 ngày)

Contract trước (R-4): `openapi.yaml` thêm `POST /v1/auth/register` (mã mời), `POST /v1/auth/login`, `POST
/v1/auth/logout`, `GET /v1/auth/me`, `POST /v1/auth/password`, `DELETE /v1/auth/me` (xoá tài khoản, hai bước như
FR-33), schema lỗi `AUTH_REQUIRED` (401), `FORBIDDEN` (403 chỉ cho admin), `RATE_LIMITED`. Chế độ `local`: các
endpoint này trả 404 và `GET /v1/auth/me` trả người vận hành cục bộ (để frontend dùng một nhánh code).

Backend:
- Băm mật khẩu **Argon2id** (`argon2-cffi`, ghim phiên bản trong `requirements.txt`, ghi giấy phép), độ dài ≥ 12,
  kiểm danh sách mật khẩu phổ biến nhỏ đóng gói kèm (không gọi dịch vụ ngoài).
- Phiên: token ngẫu nhiên 32 byte, lưu **băm**; cookie `df_session` `HttpOnly`, `Secure` (khi `public`),
  `SameSite=Lax`, `Path=/`; hết hạn trượt 7 ngày, tuyệt đối 30 ngày; đăng xuất xoá phiên ở CSDL.
- Chống dò: bucket rate-limit riêng cho `/v1/auth/login` theo IP và theo email; sau 5 lần sai khoá 15 phút; thời gian
  trả lời không phụ thuộc email có tồn tại hay không; ghi `audit_log`.
- CSRF: giữ kiểm `Origin`/`Sec-Fetch-Site` hiện có cho mọi phương thức ghi; thêm yêu cầu header `X-Requested-With`
  hoặc token double-submit nếu Q7 chọn OIDC (redirect). Ghi lựa chọn vào DEVIATIONS.
- Dependency FastAPI `current_user` / `require_user` / `require_admin`; ở chế độ `local` trả người vận hành cục bộ.

Test `tests/test_auth.py` (`AUTH-01…`): đăng ký bằng mã mời đúng/sai/hết hạn/đã dùng; đăng nhập đúng/sai; khoá sau 5
lần; cookie đủ cờ; đăng xuất vô hiệu phiên; phiên hết hạn; đổi mật khẩu vô hiệu phiên khác; ký tự điều khiển trong
email/tên bị từ chối (REG-01); log và `audit_log` **không** chứa mật khẩu hay token; chế độ `local` không đổi hành vi
(chạy lại toàn bộ test hiện có với `DF_AUTH_MODE=local`).

## 6. Phase D4 — 9.3 Phân quyền ở tầng API (2 ngày)

- Mọi router (`projects.py`, `jobs.py`, `datasets.py`, `model_compare.py`, `predict.py`, `runs.py`, `reference.py`,
  `admin.py`) đi qua `require_user` hoặc được liệt kê **tường minh** là công khai (model card, nguồn, healthz, tile mẫu
  cho Guest).
- `api/workspace_store.py` và `api/repository.py`: mọi truy vấn theo dự án nhận `owner_id` và lọc ở **CSDL**
  (`WHERE project.owner_id = :uid`); tài nguyên con (job, run, dataset, comparison) kiểm qua dự án cha trong cùng truy
  vấn. Không lọc sau khi đã tải (tránh IDOR và rò số đếm).
- Worker (`api/jobs.py`): khi ghi kết quả kiểm `job.project.owner_id` không đổi và dự án chưa `deleting`.
- `/v1/admin/*`: `require_admin` khi `accounts`; vẫn giữ `admin_allowed_networks` khi `local`; Caddy vẫn chặn `/v1/admin*`
  trừ khi Trọng quyết định mở cho admin qua Internet (ghi DEVIATIONS).
- Hạn mức (UC-17): kiểm khi tạo dự án, gửi job, nhập dataset; vượt hạn mức trả 429/409 có mã riêng `QUOTA_EXCEEDED`.
- Admin **không** đọc được nội dung dự án người khác (chỉ số đếm) — test khẳng định.

Test `tests/test_rbac.py` (`RBAC-`): **ma trận endpoint × actor sinh tự động** từ `app.routes` (Guest, Researcher A,
Researcher B, Admin) — mỗi route phải nằm trong bảng kỳ vọng, route mới không có trong bảng làm test hỏng; truy cập
chéo trả 404; danh sách dự án của B không chứa dự án của A kể cả khi tìm theo tên (`q`); worker không ghi vào dự án
đã chuyển chủ/đang xoá.

## 7. Phase D5 — 9.5 Giao diện (1,5 ngày)

- Màn **Đăng nhập**, **Đăng ký (mã mời)**, **Tài khoản** (đổi mật khẩu, xoá tài khoản hai bước), **Quản trị người
  dùng** (danh sách, kích hoạt/khoá, vai trò, hạn mức, cấp mã mời, đặt lại mật khẩu bằng mã một lần) trong trang Admin.
- Thanh bên: tên người dùng + Đăng xuất khi `accounts`; ẩn mục theo vai trò (**bổ sung**, không thay kiểm quyền API).
- Trang công khai cho Guest: giới thiệu ngắn, tile mẫu (nếu Q3), model card, nguồn, điều khoản; nút Đăng nhập.
- Thông báo vượt hạn mức; 401 → chuyển về Đăng nhập giữ đường dẫn quay lại (chỉ đường dẫn nội bộ, chống open redirect).
- Song ngữ: mọi chữ mới qua `t()`/`tx()`, thêm bản dịch vào `src/i18n/vi/*.json`; `tests/i18n.test.ts` phải pass.
- Mock (`mock/handler.ts`) thêm chế độ có tài khoản để Playwright mock chạy được cả hai chế độ.

Test: Vitest cho từng màn (lỗi tại chỗ, focus, `aria-describedby`), e2e mock luồng đăng ký → đăng nhập → tạo dự án →
đăng xuất, axe hai theme, 360 px; ảnh chuẩn UX-01 thêm màn Đăng nhập (cập nhật có chủ đích).

## 8. Phase D6 — 9.6 Kiểm thử bảo mật (1 ngày)

- Chạy `/security-review` (skill có sẵn) trên diff D2–D5; mỗi phát hiện ghi DEVIATIONS hoặc sửa.
- Bổ sung test: phiên hết hạn, CSRF từ Origin lạ ở cả hai chế độ, cookie thiếu cờ ở `public`, open redirect, dò mật
  khẩu bị chặn, `audit_log` không chứa chuỗi (quét regex chuỗi 28 chữ amino acid như UX-06), xoá tài khoản xoá đủ dự
  án/tệp (dùng lại cơ chế FR-33).
- Ma trận RBAC pass ở PG và SQLite (`make docker-test`, cả hai backend).
- Biên bản `system/app/acceptance-system-<ngày>.{md,json}` cho D2–D6 (chưa triển khai). **Cổng:** không sang D8 khi
  phase này chưa sạch.

## 9. Phase D7 — 8.1 và 8.2 Chọn nơi chạy và đo tài nguyên (1,5 ngày)

- **8.1** `system/deploy-options-<ngày>.md`: bảng so sánh ứng viên (AWS EC2 free tier/credit, Oracle Cloud Always Free
  ARM, Google Cloud e2-micro, Hugging Face Spaces CPU, Render, Fly.io) theo RAM/CPU, đĩa, IP/tên miền/TLS, thời hạn
  miễn phí, rủi ro bị tính tiền, hỗ trợ Docker Compose/arm64. **Mỗi dòng phải có link điều khoản chính thức và ngày
  kiểm** — dùng WebSearch/WebFetch để đọc trang hiện hành, **không** dựa vào số trong plan-system. Đề xuất một
  phương án; **Trọng chọn**.
- **8.2** đo trên máy tương đương gói đã chọn bằng giới hạn container (`docker compose` với `cpus`/`mem_limit`): RAM
  đỉnh API, worker, PG với npz và LoRA-D; latency p50/p95 bằng `measure_latency_lora.py`; dung lượng đĩa cần (image +
  CSDL tham chiếu ~2,3 M dòng ClinVar + tệp AlphaFold). Ghi `tests/results/deploy-sizing-<gói>.json`. Image arm64 nếu
  chọn ARM (`docker buildx`, kiểm torch có wheel arm64).
- Theo kết quả: biên bản phục vụ cho profile `public` theo `serving-policy.md` (npz mặc định nếu LoRA-D không vừa).
  **Không** đổi mặc định của profile local.

## 10. Phase D8 — 8.3 Profile `public` (2 ngày)

Từ profile `vps` hiện có, tạo profile `public` (giữ `vps` để tương thích hoặc đổi tên — ghi DEVIATIONS):
- Caddy: TLS tự động cho `SITE_ADDRESS`, chỉ mở 80/443; header bảo mật (HSTS, CSP như nginx hiện có, `X-Content-Type-
  Options`, `Referrer-Policy`, `Permissions-Policy`); chặn `/v1/admin*` (trừ khi D1 quyết khác); giới hạn kích thước
  body; log không ghi body hay query.
- `db`, `api`, `worker` chỉ trong mạng nội bộ, không publish cổng; `web` chỉ sau Caddy.
- Biến môi trường mới: `DF_AUTH_MODE=accounts`, `DF_PUBLIC_ORIGIN`, `DF_SESSION_SECURE=true`, hạn mức, rate-limit theo
  người dùng; `.env.example` cập nhật (không chứa bí mật); bí mật chỉ qua biến môi trường/secret của nhà cung cấp.
- `DF_MAVEDB_FETCH`, `DF_ALPHAFOLD_FETCH` giữ `false` ở `public` (R-3).
- Kiểm trên máy sạch local trước: `docker compose --profile public up -d` với tên miền thử (`SITE_ADDRESS=localhost`
  hoặc `caddy` internal CA); quét cổng (`nmap` nếu Trọng cài, hoặc `ss -ltnp` trong VM) chỉ thấy 80/443.
- Test: `tests/test_compose.py` mở rộng SEC-06 đọc `docker-compose.yml`: profile `public` không publish cổng nào ngoài
  80/443, `api`/`db` không có `ports`, `DF_AUTH_MODE=accounts` được đặt.

## 11. Phase D9 — 8.4 Quyền riêng tư và giấy phép phân phối (1 ngày)

- Trang `/privacy` và `/terms` (song ngữ, hiện **trước** đăng ký và từ chân trang): dữ liệu lưu ở đâu, bao lâu (Q6),
  ai xem được (chủ; admin chỉ số đếm), cách xoá, không dùng để huấn luyện (R-7), không phải công cụ chẩn đoán.
- Bảng giấy phép **phân phối công khai** theo nguồn: chạy lại cổng ETL-03 với cờ `public`; nguồn `redistribution_ok:
  false` hoặc chưa rõ (ClinVar điều khoản NCBI, UniProt CC BY 4.0, AlphaFold CC BY 4.0, Zhang GEO/Mendeley, MaveDB theo
  từng score set) **không phục vụ** ở `public` — ghi lý do trong `data/README.md` cùng phiên (R-6).
- Test: trang hiện trước form đăng ký; nguồn bị chặn không xuất hiện trong `/v1/sources` ở `public`.

## 12. Phase D10 — 8.5 và 8.7 Vận hành và tài liệu (1,5 ngày)

- **8.5**: sao lưu định kỳ dùng lại `ops/backup.py` (cron trong container hoặc systemd timer trên máy), mã hoá bản sao
  lưu, đẩy ra nơi riêng **do Trọng cấu hình**; healthcheck + `restart: unless-stopped`; quy trình cập nhật (build →
  test → backup → deploy → smoke) và rollback (giữ image trước, `make restore`). Checklist billing alarm mức 0 đồng cho
  Trọng bật (Claude không làm).
- **8.7** `system/DEPLOY.md`: chọn gói, tạo máy, DNS, biến môi trường, tạo admin đầu tiên (`python -m ops.create_admin`
  — viết ở D3), triển khai, cập nhật, sao lưu/khôi phục, **gỡ bỏ hoàn toàn để không bị tính tiền**. Song ngữ không bắt
  buộc; tiếng Anh như INSTALL.md.
- Skill dự án `.claude/skills/deploy/` (H-7) **chỉ tạo sau** khi Trọng đã triển khai tay ổn định ít nhất hai lần.

## 13. Phase D11 — 8.6 Kiểm thử trên môi trường thật (1 ngày) · cần Trọng

Sau khi **Trọng** tạo máy, tên miền và triển khai theo DEPLOY.md:
- Smoke + `e2e/real.spec.ts` với `E2E_BASE_URL=https://<tên miền>` (thêm cấu hình đăng nhập cho e2e bằng tài khoản thử
  do Trọng tạo; không lưu mật khẩu vào repo — biến môi trường).
- Từ bên ngoài: kiểm TLS (chứng chỉ, chuyển hướng HTTP→HTTPS), header bảo mật, rate-limit, ma trận RBAC chạy lại qua
  HTTPS, `/v1/admin*` bị chặn, đo latency thật (p50/p95 cho tile npz).
- Thử khôi phục từ bản sao lưu trên máy mới (8.5).
- Biên bản `system/app/acceptance-deploy-<ngày>.{md,json}`. **Không viết "đã triển khai" ở đâu khi chưa có biên bản
  này** (plan-system §6c).

## 14. Phase D12 — 9.7 Đồng bộ hồ sơ (0,5 ngày cho hệ thống; luận văn để plan-report)

- Hệ thống: plan-system §6c/§6d đánh dấu từng mục, §10, §11; `srs.md`, `test-plan.md`, `db-design.md`, `ui-design.md`,
  `api-spec.md`, `INSTALL.md` (chế độ local không đổi), `DEVIATIONS.md`; `remaining-work` H-7.
- Luận văn (plan-report P-8, 6.1, 6.3, 6.4, 6.5): **không làm trong phiên này** trừ khi Trọng yêu cầu — ghi danh sách
  thay đổi cần đưa vào Ch.1 (use case có Khách/Nhà nghiên cứu/Quản trị viên), Ch.3 (kiến trúc + PDM có bảng người
  dùng), Ch.4B (test `AUTH-`/`RBAC-`, kết quả 8.6) vào một ghi chú bàn giao.

## 15. Thứ tự, ước lượng và cổng

```text
D0 quyết định ─> D1 bảng quyền ─> D2 CSDL ─> D3 xác thực ─> D4 phân quyền ─> D5 giao diện ─> D6 bảo mật ═╗
                                                   D7 chọn nơi chạy + đo (song song từ sau D1) ─────────╢
                                                                                                         ╚═> D8 profile public ─> D9 quyền riêng tư ─> D10 vận hành/tài liệu ─> [Trọng triển khai] ─> D11 ─> D12
```

| Phase | Ước lượng | Ai | Cổng ra |
| --- | --- | --- | --- |
| D0 | 0,5 ngày | Claude soạn, **Trọng chốt** | Biên bản D-S1 ký |
| D1 | 0,5 | Claude, **Trọng duyệt bảng** | TRACE pass |
| D2 | 1 | Claude | migration up/down 2 backend |
| D3 | 2 | Claude | `AUTH-` pass, test cũ pass ở `local` |
| D4 | 2 | Claude | ma trận `RBAC-` pass |
| D5 | 1,5 | Claude | Vitest, Playwright mock, axe, i18n pass |
| D6 | 1 | Claude | `/security-review` sạch; biên bản acceptance-system |
| D7 | 1,5 | Claude đo, **Trọng chọn gói** | sizing JSON, biên bản phục vụ `public` |
| D8 | 2 | Claude | profile `public` chạy trên máy sạch local, quét cổng |
| D9 | 1 | Claude | trang privacy/terms, nguồn bị chặn không phục vụ |
| D10 | 1,5 | Claude viết, **Trọng bật billing alarm** | DEPLOY.md làm theo được |
| D11 | 1 | **Trọng triển khai**, Claude kiểm | acceptance-deploy |
| D12 | 0,5 | Claude | hồ sơ đồng bộ |

**Tổng ≈ 16 ngày làm việc** (không tính thời gian chờ Trọng), sát ước lượng ≈ 20 ngày của plan-system §1. Nếu Q4 chọn
chia sẻ dự án: +2 ngày ở D2/D4/D5. **Phương án cắt** nếu gần hạn bảo vệ: làm D0–D6 (bản có tài khoản chạy local/LAN),
dừng trước D8; phần triển khai công khai ghi Future Work (plan-report P-7/P-8).

## 16. Mỗi phase kết thúc bằng (plan-system §8)

1. `make lint`, `make typecheck`, `make contract`; `npx tsc --noEmit`, `npx eslint .`, `npm run check:api`.
2. `make test-fast` ở **cả** `DF_AUTH_MODE=local` và `accounts` (thêm biến cho conftest ở D3).
3. Từ D2: `make docker-test` (PG) và `make docker-test DF_TEST_BACKEND=sqlite`.
4. Từ D5: `npx vitest run`, `npx playwright test` (mock, cả hai chế độ).
5. Từ D6 và trước D11: `make docker-e2e` với model mặc định của profile tương ứng.
6. DEVIATIONS mục mới; biên bản mới ở cuối D6, D10 (nếu có thay đổi đáng kể) và D11; plan-system §10 một dòng mỗi phase.

## 17. Rủi ro riêng của khối D

| Rủi ro | Phòng |
| --- | --- |
| Làm vỡ chế độ local | Mọi test hiện có chạy lại ở `local`; `DF_AUTH_MODE` mặc định `local`; không đổi contract của endpoint cũ ngoài việc thêm 401 ở `accounts` |
| IDOR / rò số đếm | Lọc theo chủ ở CSDL; 404 cho truy cập chéo; ma trận RBAC sinh từ `app.routes` để route mới không lọt |
| Bị tính tiền | Chỉ free tier; billing alarm mức 0 (Trọng); DEPLOY.md có phần gỡ bỏ hoàn toàn; ghi ngày hết hạn free tier |
| LoRA-D không vừa máy nhỏ | npz mặc định ở `public` theo biên bản phục vụ riêng (Q5, D7) |
| Dữ liệu tham chiếu không được phân phối công khai | Cổng ETL-03 với cờ `public` (D9); nguồn chưa rõ thì không phục vụ |
| Lộ dữ liệu người dùng qua log | Không log body/query; `audit_log` không có chuỗi; test quét regex |
| Phiên dài hết context | Mỗi phase một phiên; đầu phiên đọc mục 0 và biên bản phase trước |
