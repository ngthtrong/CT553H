# Bàn giao khối D — tài khoản, phân quyền, bản demo công khai — 30/11/2026

**Cập nhật 30/11/2026: Trọng tạm hoãn D11.** Mục 1 dòng 6–8 chờ tới khi tiếp tục; luận văn chỉ được mô tả khối D là "đã cài đặt và kiểm thử, chưa triển khai công khai".

Theo [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) §13–§14. Khối D đã làm xong **D0–D10 và phần hệ thống của
D12**; **D11 cần Trọng** (tạo tài khoản đám mây, tên miền, SMTP, triển khai) theo R-12. Trọng uỷ quyền ngày 30/11
"tự chạy tiếp, dùng phương án đề xuất"; mọi chỗ chọn thay được ghi lại bên dưới để duyệt. **Không commit.**

## 1. Trọng cần làm hoặc duyệt

| # | Việc | Ở đâu |
| --- | --- | --- |
| 1 | Đọc và ký biên bản phục vụ profile `public` (npz mặc định, LoRA-D tắt) | [app/serving-decision-2026-11-30-public.md](app/serving-decision-2026-11-30-public.md) |
| 2 | Duyệt lựa chọn nơi chạy (Oracle Always Free A1 2 OCPU/12 GB; dự phòng AWS Free plan t3.small 6 tháng) | [deploy-options-2026-11-30.md](deploy-options-2026-11-30.md) |
| 3 | Duyệt 23 câu giới hạn/cam kết dữ liệu tiếng Việt mới (mục A…) | [app/i18n-review-2026-11-29.md](app/i18n-review-2026-11-29.md) |
| 4 | Duyệt các quyết định Claude chọn theo đề xuất trong lúc làm: bỏ profile `vps`; admin được miễn quét 30 ngày; link xác minh mang mật khẩu của chính lần đăng ký (sửa lỗi bảo mật); `/v1/auth/me` không tính vào bucket giới hạn; `/v1/demo` mặc định rỗng | DEVIATIONS §34–§39 |
| 5 | ~~Nâng bản local~~ — **đã làm 30/11**: sao lưu `backup-20261130T030147Z`, build lại cả `backend:1` và `web`, CSDL thật lên `0012`, e2e thật 17 pass + 1 skip | plan-system §10 |
| 6 | **D11:** tạo tài khoản Oracle, budget alarm (ảnh chụp), máy A1, DNS, SMTP; làm theo DEPLOY.md §1–§9; gửi lại kết quả các lệnh ở §8; tạo một tài khoản thử cho e2e (gửi mật khẩu qua biến môi trường, không vào repo) | [DEPLOY.md](DEPLOY.md) |
| 7 | Cài `age`, tạo khoá sao lưu trên laptop, bật timer sao lưu, **thử khôi phục trên máy khác** | DEPLOY.md §9 |
| 8 | Chọn 3–5 tile mẫu cho Khách (`DF_DEMO_TILES`) | DEPLOY.md §5 |
| 9 | (Tuỳ chọn) quyết định có cần đăng nhập cho CLI/client Python ở bản công khai không — hiện chưa có | DEVIATIONS §36 |
| 10 | GVHD: đã ghi nhận D-S1 (theo Trọng); chưa ghi nhận biên bản phục vụ `public` | — |

Sau khi Trọng gửi kết quả D11, Claude chạy e2e thật qua HTTPS, ma trận RBAC từ ngoài, đo latency thật trên ARM và lập
`app/acceptance-deploy-<ngày>.md`. **Trước biên bản đó, không ghi "đã triển khai" ở đâu cả.**

## 2. Thay đổi cần đưa vào luận văn (plan-report P-8, 6.1, 6.3, 6.4, 6.5) — chưa sửa `report/`

- **Ch.1 (yêu cầu):** sơ đồ use case tổng thể có ba actor Khách / Nhà nghiên cứu (vai trò Chủ/Biên tập/Xem trong dự án)
  / Quản trị viên, UC-14…19; bảng "Access model" của SRS §3; FR-71…89, NFR-25/26; CON-8 và §1.3 sau D-S1 (bản local
  vẫn là cấu hình chuẩn, bản công khai là profile riêng).
- **Ch.3 (thiết kế):** kiến trúc triển khai hai profile (local loopback; `public`: Caddy TLS → nginx → API/worker →
  PostgreSQL, admin qua SSH tunnel); lớp kiểm quyền một bảng quy tắc + truy vấn lọc theo thành viên trong CSDL;
  PDM thêm `app_user`, `user_session`, `email_token`, `email_outbox`, `audit_log`, `user_quota`, `app_setting`,
  `project_member`, `project.owner_id`, `analysis_job.submitted_by` (db-design §10j); luồng đăng ký–xác minh–đăng nhập
  và xoá tài khoản (chuyển dự án cho Biên tập lâu nhất).
- **Ch.4B (kiểm thử):** AUTH-01…15, RBAC-01…13, SEC-07, PUB-01; số liệu ở
  [acceptance-system-2026-11-30](app/acceptance-system-2026-11-30.md) và lượt cuối ở plan-system §10; kết quả rà bảo
  mật (2 lỗi sửa + 1 lỗi do e2e bắt); số đo tài nguyên `deploy-sizing-oracle-a1.json` (ghi rõ là mô phỏng x86).
  Kết quả D11 (8.6) chỉ đưa vào khi có biên bản triển khai; nếu không kịp hạn → Future Work (P-7).
- **Phụ lục A:** ảnh màn Đăng nhập (UX-01 `sign-in-*`), trang Khách, quản trị người dùng; hướng dẫn triển khai rút
  gọn từ DEPLOY.md.

## 3. Giới hạn còn mở

- Chưa triển khai; mọi số đo trên ARM, TLS thật, e-mail thật, sao lưu `age` và khôi phục trên máy mới đều chưa kiểm.
- CLI/client Python không đăng nhập được với instance `accounts`.
- Kiểm tay trình đọc màn hình cho các màn tài khoản chưa làm.
- Dung lượng hạn mức tính bằng duyệt thư mục mỗi lần kiểm (đủ cho vài chục người).
