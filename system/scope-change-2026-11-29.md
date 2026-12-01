# Biên bản đổi phạm vi D-S1 — tài khoản, phân quyền và bản demo công khai — 29/11/2026

Lập theo [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) §2 (Phase D0) và bảng D-S1 của
[plan-system.md](../plan-system.md) §6c. Trọng xác nhận ngày 29/11/2026 rằng D-S1 **có thực hiện** và chốt từng
phương án dưới đây trong cùng phiên (câu hỏi có lựa chọn, phương án đề xuất của kế hoạch đặt đầu). Biên bản này đi
**trước** mọi dòng mã của khối D; chưa có migration, endpoint hay màn hình nào được viết.

Phạm vi biên bản là **phần mềm**. Không đổi `scientific_status` (`development_not_gate_closure`), không đóng G3, không
đổi model phục vụ mặc định của profile local (`esm2-35m-lora-d-aa4fc2b7`). Model của profile `public` (Q5) cần biên
bản phục vụ riêng theo [serving-policy.md](serving-policy.md) sau khi đo ở D7.

## 1. Thay đổi gì

| Trước (SRS v0.3, 22/11) | Sau D-S1 |
| --- | --- |
| §1.3 loại triển khai công khai/từ xa, hosting/TLS, tài khoản, đa người dùng | Thêm **profile `public`**: bản demo có hạn, TLS, tài khoản, phân quyền, chia sẻ dự án. Vẫn loại SLA, dịch vụ đại trà, SSO/OIDC, hạ tầng trả phí |
| CON-8: một instance chỉ loopback | Profile local loopback **vẫn là cấu hình chuẩn**, chạy y như cũ (R-11). Profile `public` là ngoại lệ duy nhất, bật bằng `DF_AUTH_MODE=accounts`, chỉ mở 80/443 qua proxy TLS, **không mở ra Internet khi 9.3 và 9.6 chưa pass** |
| NFR-09: không chuỗi/quan sát trong log, URL, telemetry | Giữ nguyên, thêm: thời hạn lưu khi có tài khoản (Q6), không mật khẩu/token/email trong log, email gửi đi chỉ chứa link |
| CON-11: truy cập dịch vụ ngoài là opt-in, chỉ gửi định danh | Thêm một ngoại lệ có giới hạn ở profile `public`: dịch vụ email nhận **địa chỉ người nhận và nội dung thư** (link một lần), không bao giờ chuỗi, quan sát hay kết quả |
| Một actor: nhà nghiên cứu cục bộ kiêm người vận hành | Ở `public`: **Khách**, **Nhà nghiên cứu** (vai trò trong dự án: Chủ/Biên tập/Xem), **Quản trị viên**. Ở local: giữ một actor |

## 2. Quyết định Q1–Q8 và hai câu hỏi phát sinh

| # | Câu hỏi | Đề xuất của kế hoạch | **Trọng chọn** | Khác đề xuất? |
| --- | --- | --- | --- | --- |
| Q1 | Mục đích bản công khai | Demo bảo vệ + nhóm nghiên cứu nhỏ, có hạn | **Demo bảo vệ + nhóm nghiên cứu nhỏ, có hạn** | — |
| Q2 | Ai được đăng ký | Mã mời do admin cấp | **Tự do** (chống lạm dụng theo Q9) | **Khác** |
| Q3 | Khách chạy demo không | Có: chỉ tile mẫu có sẵn (3–5 tile), không lưu, không gõ chuỗi | **Có: chỉ tile mẫu, không lưu, không gõ chuỗi** | — |
| Q4 | Chia sẻ dự án giữa người dùng | Không ở đợt này | **Có: Chủ / Biên tập / Xem** | **Khác** |
| Q5 | Model phục vụ ở bản công khai | npz mặc định, LoRA-D tắt (hoặc chỉ cho admin) | **npz mặc định, LoRA-D tắt** | — |
| Q6 | Thời hạn lưu dữ liệu người dùng | 90 ngày không hoạt động, báo trước 14 ngày; tự xoá bất kỳ lúc nào | **30 ngày không hoạt động, báo trước 5 ngày; tự xoá bất kỳ lúc nào** | **Khác** |
| Q7 | Đăng nhập bằng gì | Mật khẩu (Argon2id) + phiên cookie | **Mật khẩu (Argon2id) + phiên cookie** | — |
| Q8 | Đặt lại mật khẩu | Không gửi email; admin cấp mã một lần | **Dùng dịch vụ email** | **Khác** |
| Q9 *(phát sinh từ Q2 + Q8)* | Chống lạm dụng đăng ký tự do, không dùng CAPTCHA ngoài | — | **Xác minh email bằng link một lần + trần tổng số tài khoản (cấu hình được; đạt trần thì tạm khoá đăng ký) + rate-limit đăng ký theo IP** | mới |
| Q10 *(phát sinh từ Q4)* | Chủ thêm thành viên thế nào | — | **Nhập email của tài khoản đã có; người được mời phải chấp nhận; trả lời giống nhau dù email có tồn tại hay không** | mới |
| Thời hạn | Bản công khai chạy bao lâu | — | **Đến khi hết free tier** của gói chọn ở D7, rồi gỡ hoàn toàn theo `DEPLOY.md` | mới |

Q9 và Q10 không có trong kế hoạch; hỏi thêm vì ảnh hưởng bảo mật và dữ liệu người dùng (quy tắc của phiên).

### 2.1 Hệ quả của từng lựa chọn khác đề xuất

- **Q2 tự do + Q9.** Đăng ký mở, nên Q1 "nhóm nhỏ, có hạn" được giữ bằng **trần tổng số tài khoản** (cấu hình, ví dụ
  `DF_MAX_ACCOUNTS`) cộng hạn mức theo người dùng (UC-17) và rate-limit đăng ký theo IP. Tài khoản ở trạng thái chờ
  cho tới khi bấm link xác minh; link hết hạn và chỉ dùng một lần, lưu **băm**. Trả lời đăng ký giống nhau dù email đã
  có tài khoản hay chưa (chống dò tài khoản). Admin vẫn khoá/mở được mọi tài khoản. Bảng `invite_code` của kế hoạch
  **không cần**; thay bằng bảng token email (xác minh, đặt lại mật khẩu) ở D2.
- **Q4 chia sẻ.** Thêm `project_member` (vai trò `owner` | `editor` | `viewer`, trạng thái `pending` | `active`) ở
  D2; mọi truy vấn lọc theo **thành viên** chứ không chỉ theo chủ. Quyền đề xuất để D1 chốt trong bảng quyền: **Xem**
  đọc mọi thứ trong dự án và xuất; **Biên tập** thêm chạy phân tích/job, nhập dataset, so sánh; **Chủ** thêm đổi tên,
  xoá dự án, quản lý thành viên, xuất/nhập gói dự án. Một dự án có đúng một Chủ; khi Chủ xoá tài khoản thì dự án **chuyển cho Biên tập lâu nhất**, không có Biên
  tập thì xoá (Trọng chốt ở D1, xem §7). Hạn mức tính cho **Chủ** dự án. Người không phải thành viên vẫn nhận **404**.
  Kế hoạch ước +2 ngày ở D2/D4/D5.
- **Q6 30 ngày / báo 5 ngày.** "Không hoạt động" tính từ `last_seen_at` của tài khoản. Ngày thứ 25 gửi email báo;
  ngày thứ 30 xoá tài khoản cùng mọi dự án nó là Chủ, file workspace và phiên (dùng lại cơ chế xoá hai bước FR-33).
  Người dùng tự xoá bất kỳ lúc nào. Gỡ bản công khai (hết free tier) xoá toàn bộ dữ liệu. Ghi lên trang quyền riêng
  tư ở D9.
- **Q8 dịch vụ email.** Dùng cho: xác minh email (Q9), đặt lại mật khẩu, lời mời dự án (Q10, tuỳ chọn), báo trước
  khi xoá (Q6). Cấu hình qua biến môi trường (máy chủ SMTP, cổng, tài khoản, mật khẩu, địa chỉ gửi); bí mật **không**
  vào repo hay image. **Trọng** tạo tài khoản dịch vụ email và khoá (R-12). Ở local và trong mọi test, thư đi vào một
  **hộp thư ra nội bộ** (không gửi mạng); test chứng minh không có kết nối ra ngoài, như `DATA-02`. Link đặt lại mật
  khẩu chỉ dùng một lần, hết hạn ngắn, đổi mật khẩu thì vô hiệu mọi phiên khác. Admin vẫn có lối đặt lại bằng mã một
  lần khi email không tới được.
- **Thời hạn đến khi hết free tier.** Ngày hết hạn ghi vào biên bản D7 và `DEPLOY.md`; billing alarm mức 0 (Trọng bật).

## 3. Điều chỉnh kế hoạch khối D theo các lựa chọn trên

| Phase | Kế hoạch gốc | Điều chỉnh |
| --- | --- | --- |
| D1 | Actor × quyền; UC-14…17 | Thêm cột vai trò trong dự án (Chủ/Biên tập/Xem); UC-14 gồm xác minh email; UC-15 gồm đặt lại mật khẩu qua email; thêm UC cho **chia sẻ dự án** (mời, chấp nhận, đổi vai trò, rời/xoá thành viên) |
| D2 | `invite_code` | Bỏ `invite_code`; thêm `email_token` (mục đích `verify` / `reset` / `project_invite`, lưu băm, hết hạn, dùng một lần), `project_member`, hàng đợi thư ra (`email_outbox`, không chứa chuỗi hay kết quả) |
| D3 | Đăng ký bằng mã mời; không email | Đăng ký tự do + xác minh + trần tài khoản; `POST /v1/auth/verify`, yêu cầu/xác nhận đặt lại mật khẩu; lớp gửi thư có hai backend (hộp thư nội bộ cho local/test, SMTP cho `public`); test không có kết nối mạng |
| D4 | Lọc theo `owner_id` | Lọc theo **thành viên + vai trò**; ma trận RBAC thêm Biên tập, Xem, người được mời chưa chấp nhận |
| D5 | Màn đăng ký bằng mã mời | Màn xác minh email, quên/đặt lại mật khẩu, thành viên dự án, lời mời |
| D6 | — | Thêm: token email dùng lại / hết hạn, dò tài khoản qua đăng ký/đặt lại/mời, thư không chứa chuỗi |
| D8 | — | Biến môi trường SMTP, trần tài khoản; thư ra cổng 587/465 là kết nối **đi**, không mở cổng vào |
| D9 | Thời hạn 90/14 ngày | 30/5 ngày; nêu dịch vụ email nhận địa chỉ người nhận |
| D10 | — | Job định kỳ xoá tài khoản không hoạt động và gửi báo trước; checklist tạo tài khoản dịch vụ email cho Trọng |

Ước lượng: kế hoạch ≈ 16 ngày; +2 ngày chia sẻ dự án (Q4); +≈1,5 ngày email, xác minh, đặt lại, báo trước khi xoá
(Q8, Q9, Q6) → **≈ 19,5 ngày** làm việc, không tính thời gian chờ Trọng. Phương án cắt của kế hoạch §15 giữ nguyên
(D0–D6 rồi dừng trước D8).

## 4. Điều không đổi

- Profile local loopback chạy **y như cũ**: không bắt đăng nhập, không đổi contract của endpoint cũ, mọi bộ test chạy
  ở cả `DF_AUTH_MODE=local` (mặc định) và `accounts` (R-11).
- Model mặc định của profile local vẫn LoRA-D; npz ở `public` là cấu hình riêng có biên bản riêng (R-8, CON-9).
- Nhãn giới hạn đứng trước con số, thang màu khoa học, ghi công nguồn (R-1, R-2).
- Không train lại; dữ liệu người dùng không vào benchmark, không dùng để huấn luyện (R-7).
- Nguồn tham chiếu phục vụ ở `public` phải qua cổng giấy phép phân phối công khai (ETL-03, D9); nguồn chưa rõ thì không
  phục vụ (R-6).
- Admin **không** xem nội dung dự án của người khác, chỉ số đếm và trạng thái.
- Claude không tạo tài khoản đám mây, tên miền, dịch vụ email, khoá API; không đẩy image/dữ liệu ra ngoài; không bấm
  triển khai (R-12). Không mở cổng ra Internet khi 9.3 và 9.6 chưa pass.

## 5. Xác nhận

| Người | Trạng thái | Ngày |
| --- | --- | --- |
| Trọng (tác giả) | **Chốt** Q1–Q10 và thời hạn chạy trong phiên | 29/11/2026 |
| GVHD TS. Hồ Quang Thái | **Đã ghi nhận** (theo Trọng; chưa có văn bản của GVHD trong repo) | báo ngày 29/11/2026 |

Cập nhật cùng phiên: [srs.md](srs.md) (đầu tệp, §1.3, §2.2, CON-8, CON-11, mở đầu §3, NFR-09),
[test-plan.md](test-plan.md) (dòng phạm vi), [plan-system.md](../plan-system.md) (§1, §6c, §6d, §10, §11).
UC-14…, FR-71… và ID test `AUTH-`/`RBAC-` thêm ở D1.

## 6. Kiểm cuối Phase D0 `[ĐO]` — 29/11/2026

Chỉ đổi tài liệu, không đổi mã. `tests/test_traceability.py` **5/5 pass** (TRACE-01…05, gồm dòng phạm vi của
test-plan); `make lint` (ruff) sạch; `make typecheck` (mypy 63 tệp) sạch; `make contract` `openapi.yaml` valid;
`make test-fast` **492 pass**, 1 skip, 16 deselected; frontend `tsc --noEmit`, ESLint, `check:api` sạch.
**Chưa chạy:** chế độ `DF_AUTH_MODE=accounts` (chưa tồn tại, thêm ở D3); `make docker-test` (bắt đầu từ D2); Vitest,
Playwright (từ D5). Không có mục DEVIATIONS mới vì chưa có lệch thiết kế nào trong mã. Không commit.

## 7. Quyết định bổ sung ở Phase D1 — 29/11/2026

Khi đối chiếu 54 thao tác của `openapi.yaml` với bảng quyền, bốn điểm kế hoạch chưa chốt và chạm bảo mật/dữ liệu
người dùng; Trọng chọn trong phiên:

| # | Câu hỏi | Trọng chọn | Đề xuất? |
| --- | --- | --- | --- |
| D1-a | Admin vào trang quản trị ở `public` thế nào | **Giữ chặn `/v1/admin*` ở Caddy; admin vào qua SSH tunnel tới cổng loopback**, vẫn phải đăng nhập vai trò admin | đề xuất |
| D1-b | Khách đọc API tham chiếu đến đâu | **Chỉ của protein/tile mẫu**; tìm protein và tile khác cần đăng nhập | đề xuất |
| D1-c | Link chia sẻ cũ `/v1/runs*` ở `accounts` | **Tắt (404)**; local giữ nguyên | đề xuất |
| D1-d | Chủ xoá tài khoản (hoặc bị xoá sau 30 ngày) | **Chuyển dự án cho Biên tập lâu nhất** (`accepted_at` sớm nhất); không có Biên tập thì xoá | **khác** đề xuất (xoá + báo) |

Các điểm Claude tự đặt khi viết bảng — **Trọng duyệt cùng bảng quyền ngày 29/11/2026** (SRS §3 "Access model"):

- **403 cho thành viên thiếu quyền.** Kế hoạch ghi 403 "chỉ cho admin"; bảng dùng 403 `FORBIDDEN` cả khi Xem/Biên tập
  ghi vượt vai trò, vì họ đã biết dự án tồn tại nên 403 không lộ gì. Mọi truy cập chéo khác vẫn **404**.
- **Chỉ Chủ** xoá phân tích/dataset, đổi tên/xoá dự án, xuất gói dự án và quản lý thành viên; **Biên tập** lưu phân
  tích, gửi/huỷ job, nhập dataset, so sánh; **Xem** đọc và xuất từng phân tích/job/so sánh.
- Lời mời chưa chấp nhận **không** cho quyền gì (404). Chủ không phải một dòng trong `project_member` mà là
  `project.owner_id`, nên "đúng một Chủ" đúng theo cấu trúc; chuyển chủ là đổi `owner_id` và xoá dòng thành viên của
  người nhận trong cùng giao dịch.
- Job do thành viên gửi tính hạn mức cho **Chủ**; chuyển chủ không bị chặn vì hạn mức. Thêm
  `analysis_job.submitted_by` để worker dừng ghi khi người gửi bị gỡ hoặc hạ xuống Xem (FR-83).
- Admin là một nhà nghiên cứu bình thường với dự án của chính mình; với dự án người khác nhận **404** như mọi người
  ngoài, chỉ thấy số đếm trong trang quản trị.

Kết quả D1: UC-14…19, bảng "Access model", FR-71…89 (mức ưu tiên **P**), NFR-25/26 trong [srs.md](srs.md); ca
AUTH-01…15, RBAC-01…13, SEC-07 trong [test-plan.md](test-plan.md) §6.3; thiết kế dữ liệu
[db-design.md](db-design.md) §10j và một dòng ở §9. Chưa có mã, chưa migration.

