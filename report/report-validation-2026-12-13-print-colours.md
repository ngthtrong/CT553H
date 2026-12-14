# Giảm màu sơ đồ và đơn giản sơ đồ use case — 13/12/2026 (lượt 3)

Trọng yêu cầu: giảm màu các sơ đồ đơn giản để tiết kiệm khi in; sơ đồ use case chỉ giữ liên kết include
và extend. Không đổi số liệu, kết quả hay nội dung đặc tả use case.

## Đã làm

| Việc | Thay đổi | Tệp |
|---|---|---|
| Bảng màu chung | Giữ hai màu nhấn Okabe–Ito: đỏ cam (đột biến, degron, cảnh báo) và cam (trọng số được huấn luyện). Sky, Green, Yellow, Blue, Purple chuyển sang các sắc xám, nên nền tô in thành xám nhạt. Áp dụng cho mọi sơ đồ TikZ dùng `style.tex`; giá trị gốc ghi trong chú thích của tệp. | `assets/figures/style.tex` |
| Sơ đồ use case | Bỏ toàn bộ mũi tên phụ thuộc không chuẩn UML (uses, supplies, continues, may use, affects, restricted form of, set through, checked in), các ghi chú nghiêng tóm tắt phụ thuộc, và các use case ngoài gói chỉ nối bằng mũi tên đó (predict: UC-03; evidence: UC-02, UC-11; accounts: UC-01, 06, 07; operate: UC-08, 09, 10, khung hệ thống thu hẹp). Include/extend vẽ màu đen. Liên kết actor–use case giữ nguyên vì đó là quan hệ UML bắt buộc. Các phụ thuộc vẫn nằm ở dòng Relationships của từng bảng đặc tả. | `assets/figures/app-usecases-{predict,evidence,accounts,operate}.tex` |
| Chú thích và câu dẫn | Bỏ "blue dashed", "orange dotted" trong năm caption sơ đồ use case và câu dẫn Ch.1; ghi chú màu trong hình group-split đổi thành "Orange / dark grey / light grey". | `chapters/01-problem-description.tex`, `assets/figures/group-split.tex` |

## Không đổi

- Biểu đồ số liệu ở Chương 4 (PDF từ matplotlib), hình PNG đã duyệt (tổng quan, a/b/c), ảnh chụp giao diện.
- Sơ đồ CDM/LDM/PDM: nền trắng, màu chỉ ở viền khung để phân nhóm, caption có giải thích; gần như không tốn mực.
- Logo công nghệ nhỏ trong sơ đồ kiến trúc vẫn giữ màu thương hiệu.

## Kiểm tra

| Lệnh | Kết quả |
|---|---|
| `make -C report all` / `check` | 224 trang mỗi bản; A4, phông nhúng; đánh số và danh mục hình/bảng khớp |
| `check_layout.py` | 0 chặn, 40 cảnh báo (như lượt 2) |
| `check_submission_text.py` (chỉ nguồn) | 0 chặn, 19 cảnh báo, 51 ngoại lệ đã duyệt |
| Xem ảnh | preview bốn sơ đồ use case gói, group-split, app-architecture, ups-pathway; trang PDF 38 (Hình 1.2) |

PDF một mặt `70c8d711da1e5893bc472af5c5b9257c8783f4e1022c11293cb3779a3d983191`,
hai mặt `b0e5a3d2d2121447ef0818ee3133e78f842edbe765abc0fa2d1a188706fd0e86`.
`build/content/BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` đã chép lại. Slide chưa đồng bộ. Chưa commit.
