# Giao diện quản trị riêng — kiểm tra ngày 06/12/2026

Theo [plan-admin-console-2026-12-06.md](../plan-admin-console-2026-12-06.md) (Trọng chọn D1-A, D2-A, D3-C, D4-B); lệch và quyết định kỹ thuật ở [DEVIATIONS.md](DEVIATIONS.md) §45. **Chưa commit, chưa phải nghiệm thu của GVHD; D11 (triển khai công khai) vẫn hoãn.**

| Hạng mục | Kết quả `[ĐO]` |
| --- | --- |
| Vitest (toàn bộ, máy rảnh) | **36 tệp, 358/358 pass** (có `admin-console.test.tsx`: 21 ca, gồm axe 8 trang quản trị và bản tiếng Việt). Một lượt chạy trước, khi máy đang dựng Docker đồng thời, có 11 ca hết thời gian chờ và 1 lỗi thật (`contrast.test.ts` tìm khối `html[data-theme='dark'] {`); lỗi thật đã sửa, các ca còn lại chạy lại pass |
| `tsc`, ESLint | sạch |
| pytest, `DF_AUTH_MODE=accounts`, không `slow`/`realdata` | lượt đầy đủ: **1 fail** — `test_contract.py::test_api50_contract[POST /v1/predict]`: fuzz gửi `uniprot_id: []` làm `check_guest_predict` gọi `.upper()` trên danh sách → 500. Lỗi có sẵn từ trước, không do thay đổi này; đã sửa (`isinstance` trong `access.py`). Chạy lại `test_contract.py`, `test_rbac.py`, `test_auth.py`: pass. **Chưa chạy lại toàn bộ sau sửa này** |
| Test backend mới | `test_rbac10b` (sessions: đếm, phiên hết hạn không tính, thu hồi, không tự thu hồi, audit; usage 7 ngày và biên 0/91; mail: đếm, không lộ địa chỉ/nội dung), `test_rbac10c` (lọc tài khoản và audit, `%` là ký tự thường); `EXPECT_KIND` có 4 route mới |
| Stack Docker thật (`accounts`) | đăng nhập `e2e@localhost` → **vào `/admin`**; chụp ảnh `/admin`, `/accounts`, `/sessions`, `/usage`, `/audit` ở 1440 px và `/admin`, `/admin/accounts` ở 390 px: không cuộn ngang, nền và chữ đúng bảng màu tối |

**Chưa làm / chưa kiểm:** Playwright (mock và thật) chưa chạy lại; axe chỉ chạy trong jsdom với `color-contrast` tắt (như các test hiện có), tương phản của bảng màu tối chưa đo bằng công cụ trên trình duyệt; trang Usage không có dung lượng theo ngày và số lần từ chối hạn mức (không có dữ liệu); e2e `flows.spec.ts` vẫn liệt kê `/admin` trong danh sách quét axe nhưng chưa chạy.

**Lưu ý dữ liệu:** tài khoản `e2e@localhost` hiện có **52 phiên đang hoạt động** do các lượt đăng nhập tự động; không thu hồi vì quản trị viên không được tự thu hồi phiên của mình.
