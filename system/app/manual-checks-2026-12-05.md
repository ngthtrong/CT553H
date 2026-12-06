# Kiểm tay và rà bảo mật — 05/12/2026

Giao từ phiên master (Trọng đã duyệt giao). Mọi số dưới đây là `[ĐO]` trên stack Docker thật ở `accounts` (mã `main` =
`c3fa7f1`, schema `0013`, model mặc định LoRA-D `esm2-35m-lora-d-aa4fc2b7`) trừ khi ghi khác. Chỉ đo và báo: **không sửa
code ứng dụng, migration hay CSDL thật**; ngoại lệ duy nhất là một dòng quyền tệp ở mục 4 (F1). Không commit.
Hồ sơ nghiệm thu ghi lại số 02/12: [acceptance-system-2026-12-02](acceptance-system-2026-12-02.md).

## 1. Accessibility các màn tài khoản và quản trị (3a)

Công cụ: Playwright + axe-core (`wcag2a/2aa/21a/21aa/22aa` + `best-practice`), bàn phím, cây truy cập (`ariaSnapshot`).
Màn: `/sign-in`, `/register`, `/forgot-password`, `/privacy`, `/terms`, `/account`, `/admin` (có bảng Accounts), theme sáng
và tối, 1280 px; đăng nhập chỉ bằng bàn phím. **Không dùng trình đọc màn hình thật (NVDA/Orca)** — mục đó vẫn chưa kiểm.

| Hạng mục | Kết quả |
| --- | --- |
| axe, 15 lượt (7 màn × 2 theme + lỗi đăng nhập) | **0 vi phạm** ở mọi lượt |
| Nhãn, `autocomplete`, ngôn ngữ trang | mọi ô có nhãn nhìn thấy và `autocomplete` đúng (`email`, `name`, `current-password`, `new-password`); `h1` duy nhất; một `main`, một `nav`, có liên kết "Skip to main content" |
| Thứ tự Tab | hợp lý ở mọi màn, không bẫy; không phần tử nào mất vòng focus; có 9–10 điểm dừng ở thanh bên trước nội dung (đã có liên kết bỏ qua) |
| Lỗi biểu mẫu | đăng ký bỏ trống: 4 ô `aria-invalid`, mỗi lỗi một `role="alert"`, focus chuyển vào ô lỗi đầu tiên; đăng nhập sai: `role="alert"` đọc ra, focus ở lại ô mật khẩu, **không** đặt `aria-invalid` (có chủ ý, không tiết lộ tài khoản có tồn tại) |
| Bảng quản trị | cả 4 bảng có `caption` và `th` đủ; ô số có `inputmode="numeric"` |
| Hộp thoại "Limits" | mở bằng Enter, focus vào trong hộp thoại, Escape đóng được |

Điểm cần sửa (chưa sửa):

| # | Mức | Vấn đề | Đề xuất |
| --- | --- | --- | --- |
| A-1 | P2 | Bảng Accounts: nút ở mọi dòng có tên trùng nhau ("Lock", "Make researcher", "Limits", "Reset code"), không có `aria-label`/`aria-describedby` nêu tài khoản; người dùng trình đọc màn hình nghe "Lock" lặp lại mà không biết dòng nào | thêm tên tài khoản vào tên truy cập, ví dụ `aria-label="Lock {email}"` |
| A-2 | P2 | Sau khi đóng hộp thoại "Limits" bằng Escape, focus rơi về `<body>` (đầu trang) thay vì về nút "Limits" đã mở nó (WCAG 2.4.3) | trả focus về nút kích hoạt khi đóng |
| A-3 | P3 | `/account`: ô mật khẩu của mục "Delete the account" có nhãn chỉ là "Password (required)", không nêu hành động; mục tiêu đề nằm ngoài nhãn | thêm `aria-describedby` tới tiêu đề/đoạn cảnh báo, hoặc nhãn "Password to delete the account" |
| A-4 | P3 | Vài liên kết trong câu nhỏ hơn 24 px (79×15 "Privacy notice", 57×19 "Register"); axe không báo (ngoại lệ liên kết trong dòng chữ) | tăng vùng bấm nếu muốn đạt WCAG 2.2 AA rõ ràng |
| A-5 | P3 | Chân thanh bên (theme, ngôn ngữ, "Privacy notice") nằm trước nội dung chính trong DOM nhưng ở cuối thanh về thị giác | chấp nhận được vì có liên kết bỏ qua; ghi nhận |

Chưa kiểm: trình đọc màn hình thật, thông báo trạng thái sau các hành động quản trị (khoá, đặt giới hạn, mã đặt lại — **không bấm** để khỏi đổi dữ liệu), tương phản vòng focus ở theme tối ngoài những gì axe tính.

## 2. Hiệu năng danh sách dự án trên bản sao cô lập (3b)

Cách làm: `pg_dump -Fc` chỉ đọc từ CSDL thật → compose project riêng `dfperf` (chỉ Postgres 16, mạng `internal`,
**không publish cổng**, dữ liệu trên `tmpfs`) → `pg_restore` → thêm dự án tổng hợp (chủ `admin@localhost`, 0–12 phân
tích với JSON rỗng, 15 % có job, 2 % có dataset) → gọi **chính** `api.workspace_store.list_projects` (limit 25,
`user_id` = admin) trong image `degron-footprint/backend:1`, trung vị của 7 lần. Xong: `docker compose down -v`, xoá
dump; không còn container/volume/mạng `dfperf`; CSDL thật vẫn **113 dự án**. Số liệu thô và kế hoạch truy vấn:
[tests/results/projects-listing-perf-2026-12-05.json](tests/results/projects-listing-perf-2026-12-05.json).

| Dự án trong bản sao | `updated` | `name` | `analyses` | `analyses`, trang sâu | chỉ câu lệnh `analyses` | đếm tổng |
| --- | --- | --- | --- | --- | --- | --- |
| 1 000 | 91 ms | 92 ms | 110 ms | 98 ms | 8 ms | — |
| 5 000 | 97 ms | 95 ms | 146 ms | 187 ms | 43 ms | 3,8 ms |
| 20 000 | 108 ms | 137 ms | **396 ms** | 244 ms | 98 ms | 16,7 ms |

Phần lớn thời gian ở quy mô thực tế **không** do sắp xếp hay thiếu chỉ mục `name`, mà do `project_dict` gọi
`project_counts` cho **từng dòng**: 25 dòng × 3 câu đếm = 75 câu mỗi trang, ≈ 100 ms không đổi theo số dự án (đo riêng:
100,4 ms ở 5 000 và 98,3 ms ở 20 000). Với 113 dự án thật, trang đầu mất cỡ 90 ms, gần hết là phần này.

| Phát hiện | Bằng chứng | Đề xuất |
| --- | --- | --- |
| Đếm theo từng dòng (N+1) chiếm gần hết thời gian ở quy mô nhỏ | ≈ 100 ms/trang, độc lập số dự án | gộp thành một câu `GROUP BY project_id` cho cả trang — **chỉ đổi mã, không cần migration** |
| `sort=analyses` tăng tuyến tính | 8 → 43 → 98 ms; kế hoạch: quét tuần tự mọi dự án của chủ rồi 19 996 lần `Index Only Scan` | chỉ cần ở vài chục nghìn dự án; nếu cần: cột đếm phi chuẩn hoá hoặc join đã nhóm |
| `sort=name`: `lower(name)` không có chỉ mục biểu thức | 3,6 → 7,4 → 29 ms; kế hoạch: `Seq Scan` + top-N heapsort | chỉ mục `(owner_id, lower(name), project_id)` — **đề xuất migration 0014, chưa tạo, cần Trọng duyệt** |
| `ILIKE '%…%'` không dùng được chỉ mục B-tree | tìm tên 12 → 32 → 135 ms | cần `pg_trgm` + GIN nếu vượt vài chục nghìn dự án mỗi chủ; cần quyền tạo extension, ngoài phạm vi hiện tại |
| Lọc `updated` (mặc định) | dùng `project_updated_idx`, 3 ms phần câu lệnh | không cần làm gì |

Ở quy mô dự kiến (vài chục người, mỗi người vài chục đến vài trăm dự án) **không chỉ mục nào cần ngay**; việc đáng làm nhất
là gộp câu đếm, rẻ và không đụng schema. Giới hạn: dòng tổng hợp có JSON rỗng (dòng thật nặng hơn, nhưng danh sách chỉ đọc
số đếm), một máy, cấu hình Postgres mặc định, `tmpfs`, tên ngẫu nhiên nên độ chọn lọc của `ILIKE` khác tên thật; đo cả mã
API và cơ sở dữ liệu trong Docker, không đo trình duyệt. Tải máy lúc đo ≈ 1,9 trên 12 nhân.

## 3. Xem 3D AlphaFold trên stack thật (3c)

Playwright (Chromium, SwiftShader), đăng nhập `e2e@localhost` (mật khẩu đọc từ tệp ngoài repo, không in, không ghi),
LoRA-D mặc định. Luồng: `/protein/P04040` → danh sách tile → chọn tile 3 (47–74) → hộp "This model is slow" → "Predict
this tile" (**47 s**) → mở khung cấu trúc. Ảnh: thư mục scratchpad của phiên (`viz/`), không đưa vào repo.

| Kiểm | Kết quả `[ĐO]` |
| --- | --- |
| Trước khi mở khung không có yêu cầu `/structure` nào | **đạt** (0 yêu cầu) |
| Ghi công và nguồn | **đạt**: `AF-P04040-F1 (AlphaFold v6, model of 2025-08-01)`, CC BY 4.0, release tham chiếu 2026_03 |
| Vẽ mô hình | **đạt**: canvas 1472×832, ảnh có 171 màu mẫu (không phẳng); tile tô vàng theo footprint, phần còn lại xám |
| Tô theo pLDDT | **đạt**: chú giải "AlphaFold confidence bands" hiện, ảnh đổi (180 màu) |
| Chọn residue trong ma trận → mô hình | **đạt**: ảnh mô hình đổi khi chọn ô V6E |
| Bấm residue trên mô hình → ma trận | **đạt**: một lần bấm ở (0,5; 0,6) chuyển chọn từ V6E sang P24D (vị trí 24); thử 1 điểm trong lưới 35 điểm |
| CSP / lỗi | **đạt**: 0 vi phạm CSP, 0 lỗi console/pageerror; mọi yêu cầu `/structure` (2) tới chính instance |
| axe trên khung cấu trúc | **đạt**: 0 vi phạm |
| Canvas | `role="img"` + `aria-label` nêu protein, đoạn residue và cách tô; không có tương tác bàn phím trong canvas (chức năng chọn residue có đủ ở ma trận) |
| O15050 (không có model) | **đạt**: API `state: absent_from_alphafold`; giao diện hiện "AlphaFold holds no prediction for this accession." và không vẽ canvas |

Lưu ý: phép thử `getContext('webgl')` trả `false` vì canvas đã giữ ngữ cảnh khác loại; việc có WebGL được chứng minh bằng
ảnh vẽ được. Nhận xét giao diện (P3): với protein dài (P04040, 527 aa) khung hình ban đầu chứa cả protein và tile 28
residue chỉ là một vệt nhỏ; chưa "zoom vào tile" như chú thích trong mã mô tả. Chưa thử ca fragment (3 protein chỉ có fragment).

## 4. Rà bảo mật thay đổi hệ thống `1e3e113..HEAD` (4)

**Kỹ năng `security-review` không còn trong danh mục của phiên này** (danh mục skill đã đổi), nên đây là rà thủ công theo
cùng cách (đọc diff, tìm sink và quyền): **không phải** kết quả `/security-review`. Phạm vi: 23 tệp (432 dòng thêm) của
`1e3e113..HEAD` — migration `0013` (`seq` cho dataset/so sánh), đổi thứ tự liệt kê, `docker-compose.yml`/`Makefile`
(mặc định `accounts`, `docker-up-local`), `e2e/real-auth.ts`, `playwright.config.ts`, test và tài liệu. Lượt sửa giao diện
trang kết quả/Model 30/11 **nằm trong chính commit `1e3e113`** (cùng với toàn bộ giao diện khối D, 84 tệp), nên nằm ngoài khoảng
`1e3e113..HEAD`; mình rà riêng phần đó (mục cuối bảng). **Không có lỗi mức cao hoặc nghiêm trọng.**

| # | Mức | Phát hiện | Xử lý |
| --- | --- | --- | --- |
| F1 | Thấp | `e2e/real-auth.ts` ghi `test-results/.auth/real-state.json` — cookie phiên của tài khoản **admin** e2e — với quyền mặc định `0644` (đo: 644; thư mục 755) và để lại sau lượt chạy. Tệp bị git bỏ qua (đã kiểm `git check-ignore`) nhưng đọc được bởi người dùng khác trên máy | **Đã sửa tối thiểu, chưa commit:** `writeFileSync(..., { mode: 0o600 })` + `chmodSync(0o600)` và thư mục `0o700` trong `real-auth.ts`; đã `chmod 600/700` tệp và thư mục hiện có; `tsc` và ESLint sạch. Còn nên thêm `globalTeardown` xoá tệp |
| F2 | Thấp | `make docker-e2e` nạp `E2E_ENV_FILE` bằng `. "$(E2E_ENV_FILE)"` (shell thực thi nội dung tệp): mật khẩu có `$`, dấu backtick hay ngoặc sẽ bị shell diễn giải; Makefile không kiểm chủ sở hữu/quyền tệp. Tệp thật `~/.config/degron-footprint/e2e.env` có quyền 600, chủ đúng, ngoài repo, không có trong `git ls-files` | chưa sửa; đề xuất đọc `KEY=VALUE` không qua shell hoặc ghi rõ phải đặt giá trị trong dấu nháy đơn |
| F3 | Thông tin | `e2e@localhost` là **Administrator** có mật khẩu dùng cho tự động hoá trên cùng stack với dữ liệu thật (113 dự án); chỉ truy cập loopback | nếu e2e không cần quyền admin cho mọi ca, dùng tài khoản Nhà nghiên cứu cho phần còn lại |
| F4 | Thông tin (tích cực) | Mặc định `DF_AUTH_MODE=accounts` trong compose siết mặc định so với `local`; cổng web chỉ `127.0.0.1`; cookie phiên `HttpOnly`, `SameSite=lax`, `Secure` theo cấu hình (không bật qua http loopback — theo thiết kế). `make docker-up-local` vẫn mở chế độ không đăng nhập cho mọi tiến trình/người dùng trên máy tại `127.0.0.1:8080` (CON-8 đã chấp nhận) | không đổi; nhắc khi dùng `docker-up-local` trên máy nhiều người dùng |
| F5 | Thông tin | Migration `0013`: SQL ghép chuỗi chỉ dùng hằng số trong từ điển `TABLES` (không có đầu vào người dùng); `downgrade` xoá cột `seq` (mất thứ tự chèn, chấp nhận); backfill UPDATE từng dòng — một giao dịch dài nếu có hàng chục nghìn dòng (vấn đề vận hành, không phải bảo mật) | không đổi |
| F6 | Thông tin | Đổi `ORDER BY` sang `seq` trong `agreement`, `datasets`, `model_compare`, `package`: truy vấn vẫn lọc theo `project_id`/`analysis_id` như cũ; không thêm route, không đổi kiểm quyền. `next_seq()` có thể trùng giữa hai tiến trình worker nhưng chỉ ảnh hưởng thứ tự (đã có khoá phụ theo id) | không đổi |
| F7 | Không có lỗi | Giao diện 30/11 (trang kết quả/Model; nằm trong `1e3e113`): không có `dangerouslySetInnerHTML`/`innerHTML`/`eval`/`new Function` trong `frontend/src` (grep); chữ ghi công của nhà cung cấp, `title` của giá trị metric và nhãn nhóm axit amin đều là nút văn bản React; mã mới không gửi yêu cầu mạng nào; trạng thái lưu cục bộ chỉ có id và số vị trí (NFR-09) | không đổi |

Chưa chạy: `npm audit` và quét phụ thuộc Python (cần mạng ra registry, ngoài phạm vi giao), Semgrep/CodeQL, kiểm thử
xâm nhập. Ma trận RBAC 79 route × 7 actor vẫn là kết quả của 30/11 (`tests/test_rbac.py`), không đo lại ở đây.

## 5. Sau khi sửa (05–06/12/2026)

W-6 đã được Trọng duyệt; migration 0014 không tạo; A-3, A-4, A-5 và F2, F3 để nguyên. **A-1** (tên nút theo tài khoản) và **A-2** (trả focus khi đóng hộp thoại) đã sửa, xem DEVIATIONS §43; kiểm bằng Vitest (tên duy nhất, chữ hiển thị nằm trong tên, focus sau Escape/Cancel/Save) và axe trong jsdom — và **đã kiểm lại trong trình duyệt thật ngày 06/12** trên stack `accounts` (`web` build từ bản xuất sạch của HEAD `9003cf2`): `/admin` axe 0 vi phạm ở theme sáng và tối, 9 nút có tên duy nhất, chữ hiển thị nằm trong tên, focus về đúng nút `Limits: e2e@localhost` sau Escape, Cancel và Close dialog (12/12). Câu đếm danh sách dự án đã gộp: [projects-listing-perf-2026-12-05b](tests/results/projects-listing-perf-2026-12-05b.json) (77 → 5 câu/trang; 12 ms ở 113 dự án, 30 ms ở 20 000). pytest 06/12 tuần tự: `local` 587 pass/3 skip, `accounts` 567 pass/23 skip.
