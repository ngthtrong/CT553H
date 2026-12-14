# Rút gọn bài — 13/12/2026 (lượt 2)

Trọng yêu cầu làm các mục C, E, F, G, H, D trong đề xuất rút gọn (sau mục [5] của nhận xét GVHD).
Giữ nguyên mọi số liệu, kết quả âm, tiêu chí định trước và giới hạn bằng chứng; mọi con số vẫn đến từ
macro. Không đổi tài sản sinh tự động trong `assets/ch4/`.

## Đã làm

| Mục | Thay đổi | Tệp |
|---|---|---|
| E | Bỏ hình TikZ *The research pipeline* (trùng Hình 3.1 tổng quan mới) và hình *Group-aware selection and evaluation* (trùng Hình 2.9 và hình nested chi tiết); câu chú thích riêng của hình sau (T chỉ chấm bằng recipe cố định trước) chuyển vào văn bản. Tham chiếu chuyển sang `fig:research-overview`. | `chapters/03-solution-design.tex`, `chapters/sections/campaign-methods.tex` |
| G | Bỏ Bảng 2.1 (thuật ngữ sinh học); các nghĩa riêng của bảng (thang PSI 1–6, dấu ΔPSI, WT/mutant, T không độc lập) gộp vào bảng thuật ngữ, thêm ba mục 36–38 (mutation cell, saturation/scanning, protein group). | `chapters/02-theoretical-background.tex`, `frontmatter/glossary.tex` |
| F | Bốn ảnh ở A.3 gộp thành hai hình hai panel (a)/(b), xếp dọc, giữ nguyên cỡ ảnh cũ. Bản thử xếp ngang bị bỏ vì chữ trong ảnh quá nhỏ. Đính chính: các ảnh này không trùng ảnh Ch.3 như đề xuất ban đầu ghi. | `appendices/a-installation-user-guide.tex`, `chapters/03-solution-design.tex` |
| H | §4.10.1 dẫn về Bảng 4.31 thay vì liệt kê lại chức năng; rút §4.11.4–4.11.5; bỏ một rủi ro trùng (đánh giá chỉ trên development benchmark, đã có ở threats). Giữ đủ đề mục theo mẫu Khoa. | `chapters/04-testing-evaluation.tex` |
| D | §4.9.4: năm đoạn nhắc lại từng RQ thay bằng một đoạn tổng hợp; giữ "Relation to earlier work", "What is not claimed", "Threats to validity". §4.9.3 gộp thành mục "Design boundaries" trong danh sách threats. | `chapters/04-testing-evaluation.tex` |
| C | RQ1: §4.3.3–4.3.5 gộp thành một tiểu mục *Coverage on the Restricted Benchmark*; bỏ hình learning curve (cùng số liệu với Bảng 4.5); hai bảng verdict gộp thành một bảng hai panel. RQ2: §4.4.4–4.4.7 gộp thành *Architectures on the Restricted Benchmark*; bảng AUROC và bảng per-seed gộp thành một bảng hai panel. RQ3: ba tiểu mục ngắn thành đoạn. Mọi verdict, kể cả "not decided", seed lật dấu, Degformer rò rỉ và các thiết kế không đạt tiêu chí, được giữ. | `chapters/sections/rq{1,2,3}-*.tex` |

## Kiểm tra

| Lệnh | Kết quả |
|---|---|
| `make -C report all` / `check` | 224 trang mỗi bản (228 → 224); A4, phông nhúng; 65 hình, 74 bảng, đánh số và danh mục khớp |
| `check_layout.py` | 0 chặn; 40 cảnh báo. Trang trống mới rơi vào cuối Ch.2 (PDF 72), cuối Ch.4 (184) và cuối mục lục, đều là khoảng trống cuối chương/danh mục có chủ đích |
| `check_submission_text.py` (chỉ nguồn) | 0 chặn, 19 cảnh báo, 51 ngoại lệ đã duyệt |
| Xem ảnh render | PDF 72, 129 (Bảng 4.6 hai panel), 135 (Bảng 4.9 hai panel), 198–199 (Hình A.1, A.2) |

PDF một mặt `fb83b0da60ca5953dd4e1bd1801d579b3de8ca1514da0bb178bd22a6ce973adf`,
hai mặt `0512fd4f86f1d18ef8e1d264a8efcf79978378c839601c4cf372c53fe6e14879`.
`build/content/BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` đã chép lại.

## Ghi chú

- Thân bài giảm khoảng 5 trang in (Kết luận bắt đầu ở trang 160 thay vì 165); tổng giảm 4 trang PDF.
- Số hình và số bảng sau các vị trí đã bỏ bị dịch; slide chưa đồng bộ. Chưa commit.
- Mục A (phụ lục B.9) và B (đặc tả use case) chưa làm.
