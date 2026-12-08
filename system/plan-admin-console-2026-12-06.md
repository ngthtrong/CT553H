# Kế hoạch: giao diện quản trị (admin console) riêng — 06/12/2026

Trạng thái: **đã triển khai trong cây làm việc (06/12/2026)**, chưa commit; kiểm tra và lệch so với kế hoạch ghi ở [app/DEVIATIONS.md](app/DEVIATIONS.md) §45 và [app/acceptance-admin-console-2026-12-06.md](app/acceptance-admin-console-2026-12-06.md).

| Quyết định | Trọng chọn | Hệ quả so với đề xuất ban đầu |
|---|---|---|
| D1 | **A** — route `/admin/*` + `AdminShell` riêng | như đề xuất |
| D2 | **A** — admin vào `/admin` sau đăng nhập | như đề xuất |
| D3 | **C** — A + quản lý phiên và thống kê dùng | thêm mục Sessions và Usage (§3), 2–3 endpoint mới, +1 ngày |
| D4 | **B** — bảng điều khiển tối riêng | `AdminShell` có bộ token tối riêng, không đi theo công tắc sáng/tối của sản phẩm, +0,5 ngày; phải đạt tương phản/axe ở đúng bộ màu này |
Không đổi hợp đồng API, không đổi ma trận quyền (srs.md §bảng truy cập), không sửa FR-85 khi chưa được duyệt.

## 1. Hiện trạng (đo từ mã nguồn 06/12)

| Hạng mục | Hiện nay |
|---|---|
| Vào trang quản trị | Một mục "Admin" trong thanh điều hướng chung (`AppShell.tsx`, `NAV`, `need: 'admin'`) |
| Trang | `pages/AdminPage.tsx` (85 dòng: trạng thái, mô hình, worker/hàng đợi, bộ nhớ đệm) + `components/AdminUsers.tsx` (150 dòng) |
| Sau đăng nhập | Mọi vai trò, kể cả admin, vào `/projects` (không phân biệt) |
| API có sẵn | `GET /v1/admin/status`, `POST /v1/admin/registry/reload`, `GET /v1/admin/users`, `PATCH /v1/admin/users/{id}`, `PUT /v1/admin/users/{id}/quota`, `POST /v1/admin/users/{id}/reset-code`, `GET /v1/admin/audit`, `GET/PUT /v1/admin/settings` |
| Ràng buộc cứng | CON-8/SEC-06: profile `public` **từ chối `/v1/admin*` ở cổng vào**; quản trị chỉ qua đường hầm loopback. Admin **không đọc nội dung dự án**, không điều khiển mô hình phục vụ (FR-85, NFR-09) |
| Chế độ `local` | Người vận hành duy nhất tự là admin, không đăng nhập (`isAdmin`: `kind === 'local'`) |

Vấn đề: admin bị trộn vào giao diện nhà nghiên cứu, cùng khung điều hướng, cùng mật độ thông tin, và phải đi qua `/projects` mới tới được trang quản trị.

## 2. Quyết định lớn (chọn một phương án mỗi mục)

### D1 — Cách tách giao diện

| | Phương án | Ưu | Nhược |
|---|---|---|---|
| **A (đề xuất)** | Cây route `/admin/*` với **`AdminShell` riêng** (sidebar trái, không có thanh điều hướng sản phẩm) trong cùng SPA | Ít việc nhất; dùng lại token, i18n, auth, test; tách trực quan hoàn toàn | Mã giao diện admin vẫn nằm trong bundle công khai (không chứa dữ liệu; API vẫn bị cổng chặn) |
| B | Trang HTML thứ hai (`admin.html`, bundle riêng, nginx chỉ phục vụ trên loopback) | Mã admin **không** tới origin công khai; bề mặt tấn công nhỏ hơn | Thêm điểm build, nginx và test; đổi `compose`/Caddy |
| C | Container + cổng riêng (`admin-web`) | Tách mạng tuyệt đối | Quá nặng cho một người vận hành; thêm dịch vụ phải bảo trì |

### D2 — Đăng nhập xong thì đi đâu

| | Phương án |
|---|---|
| **A (đề xuất)** | Admin → `/admin` (tổng quan). Nút "Open workspace" ở góc sidebar để sang sản phẩm; nhớ lựa chọn gần nhất trong phiên. Đường quay lại `?return=` hợp lệ vẫn được ưu tiên |
| B | Luôn vào sản phẩm như nay, chỉ thêm nút "Admin console" nổi bật |
| C | Hỏi một lần sau lần đăng nhập đầu ("Vào Quản trị hay Không gian làm việc?") rồi nhớ |

Chế độ `local` giữ nguyên (vào sản phẩm), vì người vận hành đó không đăng nhập.

### D3 — Phạm vi chức năng pha đầu

| | Phương án |
|---|---|
| **A (đề xuất)** | Chỉ dùng API sẵn có, tổ chức lại thành 6 mục (xem §3) + **một endpoint chỉ đọc mới** `GET /v1/admin/mail` (số thư chờ/đã gửi/lỗi, **không** nội dung, không địa chỉ) — lý do: hôm nay thư xác minh nằm im trong `email_outbox` mà admin không thấy |
| B | Chỉ API sẵn có, không thêm endpoint |
| C | A + quản lý phiên đăng nhập (liệt kê/thu hồi), thống kê dùng theo ngày — cần thêm 2–3 endpoint và test RBAC |

### D4 — Phong cách

| | Phương án |
|---|---|
| **A (đề xuất)** | Cùng token sáng/tối của sản phẩm; sidebar trái cố định; mật độ cao hơn (bảng, hàng 36 px) vì tác vụ là thao tác lặp lại |
| B | Bảng điều khiển tối hoàn toàn, tách thương hiệu khỏi sản phẩm |

## 3. Cấu trúc thông tin (theo D3-A)

Sidebar trái, nhóm theo tác vụ:

1. **Overview** — sức khoẻ hệ thống: mô hình đang phục vụ + hash, hàng đợi/worker, thư (mới), dung lượng, số tài khoản/trần; cảnh báo cần xử lý ở đầu trang.
2. **Accounts** — bảng tài khoản (trạng thái, vai trò, số dự án/job/dung lượng); khoá/mở khoá, đổi vai trò, mã đặt lại một lần. Lọc + tìm + phân trang phía máy chủ.
3. **Limits** — hạn mức mặc định và theo người dùng; trần tài khoản.
4. **Models** — chỉ đọc: mô hình nạp/không nạp, hash, thời gian ước tính; nút tải lại registry (đã có). Không đổi mô hình phục vụ (FR-85).
5. **Jobs & workers** — hàng đợi, worker gần đây; chỉ đếm và trạng thái.
6. **Audit log** — lọc theo hành động/ngày, xuất CSV; không bao giờ có nội dung dự án, mật khẩu, token hay email trong log.
7. **Sessions** *(D3-C, mới)* — số phiên đang hoạt động theo tài khoản (không hiện token), thu hồi tất cả phiên của một tài khoản; ghi audit. Endpoint mới: `GET /v1/admin/sessions` (đếm), `DELETE /v1/admin/users/{id}/sessions`.
8. **Usage** *(D3-C, mới)* — thống kê theo ngày: đăng ký, đăng nhập, job, dung lượng, từ chối do hạn mức; chỉ số đếm. Endpoint mới: `GET /v1/admin/usage?days=`.

Nguyên tắc: không có liên kết nào dẫn tới nội dung dự án của người khác; mọi hành động quản trị hiện toast xác nhận và ghi audit (đã có).

## 4. Kỹ thuật

- **Định tuyến:** `/admin` → layout `AdminShell` (`<Outlet/>`) với route con `accounts`, `limits`, `models`, `jobs`, `audit`. `RequireAdmin` bọc cả cây; non-admin → 403 trang riêng, không lộ cấu trúc.
- **Điều hướng sau đăng nhập:** một hàm `homeFor(me)` duy nhất (admin → `/admin`, người dùng → `/projects`, local → `/`); dùng ở đăng nhập, sau xác minh, và logo.
- **Khung:** `AdminShell` có skip-link, landmark, sidebar thu gọn ở < 1100 px thành ngăn kéo; dùng lại `Banner`, `TableScroll`, `StatusPill`.
- **Cổng đăng nhập công khai:** ở profile `public` API admin bị chặn, nên `AdminShell` hiện trạng thái "Chỉ truy cập qua đường hầm loopback" thay vì lỗi trắng (đã có mẫu ở `AdminPage`).
- **i18n:** mọi chuỗi mới có mục tiếng Việt trong `i18n/vi/*.json` (test `i18n.test.ts` bắt thiếu).
- **Thêm endpoint (D3-A):** `GET /v1/admin/mail` chỉ đếm; thêm dòng vào bảng quyền (đường dẫn không có trong bảng sẽ làm test RBAC-01 hỏng, đúng thiết kế).

## 5. Kiểm thử

| Lớp | Việc |
|---|---|
| Vitest | `homeFor`; `RequireAdmin` (admin/người dùng/khách/local); từng trang admin ở trạng thái tải/lỗi/rỗng; thiếu chuỗi vi |
| pytest | Bảng quyền cho `/v1/admin/mail`; xác nhận không có địa chỉ/nội dung trong phản hồi |
| Playwright + axe | Đăng nhập admin → `/admin`; non-admin vào `/admin` → 403; axe 0 vi phạm sáng/tối; ảnh chụp 390/768/1280/1600 |
| Thủ công | Kiểm đường hầm loopback ở profile `public` (D11 đang hoãn nên chỉ ghi chú) |

## 6. Lộ trình (theo phương án đã chọn A/A/C/B; tổng khoảng 5–6 ngày công)

| Bước | Nội dung | Ước lượng |
|---|---|---|
| 1 | `homeFor`, `RequireAdmin`, `AdminShell` + route rỗng, chuyển hướng sau đăng nhập | 0,5 ngày |
| 2 | Chuyển Accounts/Limits/Audit từ `AdminUsers`/`AdminPage` sang trang riêng, thêm lọc và phân trang | 1 ngày |
| 3 | Overview, Models, Jobs & workers; endpoint `/v1/admin/mail` | 1 ngày |
| 3b | Sessions và Usage (3 endpoint mới, bảng quyền, test RBAC) | 1 ngày |
| 3c | Bộ token tối riêng của console (tương phản ≥ 4,5:1, focus ring, trạng thái) | 0,5 ngày |
| 4 | i18n, axe, ảnh chụp đa kích thước, Vitest/pytest/Playwright | 0,5–1 ngày |
| 5 | Gỡ mục "Admin" khỏi thanh điều hướng chung (thay bằng lối vào ở menu người dùng); ghi DEVIATIONS và hồ sơ nghiệm thu | 0,25 ngày |

## 7. Rủi ro

- **Spec:** FR-85/FR-89 mô tả "administration view" chung; việc tách shell không đổi hành vi nhưng nên ghi vào DEVIATIONS.
- **Phạm vi quyền:** tuyệt đối không thêm màn hình đọc nội dung dự án (NFR-09); mọi API mới phải qua kiểm bảng quyền.
- **D4-B:** giao diện tối cố định tách khỏi công tắc sáng/tối của sản phẩm; cần kiểm tương phản riêng và không để admin bị "kẹt" trong bộ màu khi mở lại sản phẩm (hai bộ token không được rò sang nhau).
- **D3-C:** thu hồi phiên là hành động phá huỷ; cần xác nhận hai bước và không cho admin tự thu hồi phiên hiện tại.
- Nếu sau này muốn D1-B/C, chúng kéo theo đổi `compose.public.yml`/Caddy và test SEC-07; chỉ chọn nếu Trọng muốn mã admin không tới origin công khai.
