# Vị trí float và trang ngang — 13/12/2026 (lượt 4)

Trọng yêu cầu: Hình 3.3 (và sau đó 3.4) không được chèn giữa một đoạn văn; Hình 3.11 (CDM) trình bày trên
trang A4 ngang cho ảnh đủ lớn. Không đổi số liệu, hình, bảng hay chú thích, trừ một câu dẫn tới hình RQ ở §3.1.

## Đã làm

| Việc | Thay đổi | Tệp |
|---|---|---|
| Trang ngang | CDM là một float `[p]` riêng trang, nội dung (cả caption) trong `\rotatebox{90}`; lệnh mới `\LandscapePage` ghi `/Rotate 90` để trình xem PDF hiển thị trang ngang. Ảnh rộng 21 cm (trước 15,5 cm). Hai cách thử trước (`pdflscape`+`afterpage`: mất float; `rotating`: khung lệch ra ngoài giấy) đã bỏ. | `template/packages.tex`, `chapters/03-solution-design.tex` |
| Hình ma trận RQ (nay 3.2) | Chuyển từ mở đầu §3.2 vào §3.1, đặt trước §3.1.3 với `[!htb]` và `\FloatBarrier`; §3.1 thêm câu dẫn tới hình. | `chapters/sections/design-rationale.tex` |
| Hình dữ liệu (nay 3.3) | `[!htb]` và `\FloatBarrier` trước §3.2.1. Trang 54 (PDF 79) trống 37 % phía dưới: hình không vừa phần còn lại kể cả khi thu 0,8 và rút caption, nên giữ cỡ và caption gốc, chấp nhận khoảng trống để không cắt đoạn. | `chapters/03-solution-design.tex`, `chapters/sections/campaign-methods.tex` |
| Hình 3.6 (final training) | `[!htb]` và `\FloatBarrier` trước §3.2.6. | `chapters/03-solution-design.tex` |
| Dời về cuối đoạn | Mã nguồn float đặt ngay sau đoạn nó từng cắt, `[!htb]`: Hình 3.1 (tổng quan), 4.3 (forest RQ2/3), Bảng campaign-core, Hình epoch, Hình regression, Hình calibration/transfer limits, Hình transfer-strata, Bảng Koren, Bảng executed test suites. | các tệp `chapters/sections/*.tex`, `chapters/04-testing-evaluation.tex` |
| Trình kiểm bố cục | `check_layout.py`: (1) nhận trang xoay qua toạ độ chữ vượt bề ngang trang và quy đổi về khung dọc trước khi kiểm lề; (2) thêm kiểm *topsplit* (cảnh báo): float đầu trang nằm giữa hai nửa một đoạn văn chạy từ trang trước, bỏ qua khối caption/bảng và bảng dài "Continued on next page". | `scripts/check_layout.py` |

## Kiểm tra

| Lệnh | Kết quả |
|---|---|
| `make -C report all` / `check` | 225 trang mỗi bản; A4, phông nhúng; đánh số và danh mục khớp |
| `check_layout.py` | 0 chặn; 0 tràn lề (kể cả trang ngang PDF 99); 0 float cắt giữa trang; topsplit 18 cảnh báo (9 mỗi bản) ; khoảng trống > ⅓: 22 trang mỗi bản, mới so với lượt 3 là PDF 79 (37 %, lý do ở trên) và PDF 103 (34 %, sát ngưỡng) |
| `check_submission_text.py` (chỉ nguồn) | 0 chặn, 19 cảnh báo, 51 ngoại lệ đã duyệt |
| Xem ảnh | PDF 74 (Hình 3.1), 77 (Hình 3.2), 79–80 (Hình 3.3), 81 (Hình 3.4), 86 (Hình 3.6), 99 (trang ngang CDM) |

Chương 3 không còn float chen giữa đoạn. Còn 9 chỗ topsplit mỗi bản, đều ở Chương 4 (PDF 148, 152, 160,
162–164, 166, 182) và một cảnh báo giả ở Phụ lục B (PDF 203, dòng bảng). Các chỗ ở Chương 4 một phần do dời
float ở lượt này đẩy dịch trang; chưa xử lý, chờ Trọng chọn cách.

PDF một mặt `fdbc23c3d2fcd61fc248e47d1e7254b886052fb9b4d1ff5d6a972555c1b772f6`,
hai mặt `0a99e1a012c7b460a14334808482e3110c0e53d15468542513ee626e4584a817`.
`build/content/BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` đã chép lại. Slide chưa đồng bộ. Chưa commit.

## Lượt 5 — Chương 4 và Phụ lục B (cùng ngày)

Trọng chọn sửa từng chỗ. Dời mã nguồn float về ngay sau đoạn nó cắt, `[!htb]`; giữ thứ tự gốc khi hai
float về cùng chỗ:

| Float | Đặt sau đoạn / chặn |
|---|---|
| Hình bias-map | đoạn seed spread (§4.7.3) |
| Bảng transfer-main, transfer-contrasts | đoạn khoảng tin cậy hai contrast (§4.7.5) |
| Bảng campaign-calibration | cuối §4.8.1, `\FloatBarrier` trước §4.8.2 |
| Bảng footprint | đoạn "at least one shared top-3 position" (§4.8.2) |
| Hình footprint | `\FloatBarrier` trước §4.8.3 |
| Bảng priority-contrasts, Hình priority-budget | các đoạn tương ứng ở §4.8.3 |
| Bảng calmetrics, calutility | đoạn "fraction of positive" (§4.8.4) |
| Bảng executed test suites | đoạn "largest recorded workload" (§4.14) |
| Bảng B.1 (recluster) | đoạn "The test is weaker than its name suggests" (B.2), lỗi thật |

Kết quả: `check_layout.py` 0 chặn; **topsplit 0** ở cả hai bản; 0 tràn lề; khoảng trống > ⅓: 22 trang mỗi bản.
So với lượt 3, mới có PDF 79 (37 %), 103 (34 %) và 161 (35 %); cả ba là chỗ float không vừa phần còn lại
của trang và được giữ ở ranh giới đoạn/tiểu mục thay vì chen giữa đoạn. `make check` PASS; 225 trang; 65 hình,
74 bảng; `check_submission_text.py` 0 chặn. Xem ảnh: PDF 152, 161, 163.

PDF một mặt `26dc6cd33dcf7c16c94d5b1f55eb1492d90e1462bc52bf3c6fd75a486555309e`,
hai mặt `1332d8ce9f95a8724f0a2c41fa52792afa46b1f4eed60a66b7bed1affadeca19` (thay hash ở trên).
`BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` đã chép lại. Chưa commit.
