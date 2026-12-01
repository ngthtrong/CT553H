# Cập nhật tên đề tài chính thức (D-1/D-3) — 29/11/2026

Tác giả cung cấp ngày 29/11/2026 tên đề tài **đã đăng ký với hội đồng**, làm tên
chính thức của dự án. Giữ đúng từng chữ và cách viết hoa tác giả đưa, kể cả
`Degron` viết hoa trong tên tiếng Việt.

- **Tiếng Anh (mới):** Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application
- **Tiếng Anh (cũ, 17/11):** Predicting Single-Residue Mutation Effects on PSI in Degron Reporter Assays and Development of a Web Application
- **Tiếng Việt (mới):** Dự đoán tác động của các đột biến đơn amino acid lên chỉ số PSI trong thử nghiệm báo cáo Degron và phát triển ứng dụng web
- **Tiếng Việt (cũ, 17/11):** Dự đoán ảnh hưởng của đột biến amino acid đơn lên chỉ số PSI trong assay reporter degron và xây dựng ứng dụng web

## Tệp đã sửa

| Tệp | Thay đổi | SHA-256 sau sửa |
| --- | --- | --- |
| `report/config/metadata.tex` | `\ThesisTitle`, `\ThesisTitleVI`, chú thích nguồn tên; `\ThesisRunningTitle` → `EFFECTS OF SINGLE-RESIDUE MUTATIONS ON PSI` cho khớp cách diễn đạt mới | `47203ad13b88f714da743843b751607f17e649b7f2c2dc3db8887f1fdce26785` |
| `report/build/content/content.pdf` | dựng lại | `d6ae2d97d802d7f106207508db1516b2cd5cd4ee35d466bf6acb89be0a7d4ec0` |
| `report/build/content-twoside/content.pdf` | dựng lại | `79dde2d306e65de282a7b8c951cb952b95c378d8aad60e96d3e17f159ac3f1dc` |

Ngoài ra: `report/README.md` (tên hiện hành) và `plan.md` (D-1, D-3, nhật ký).
Abstract/Tóm tắt không chứa tên đề tài nguyên văn nên không sửa.

## Kết quả kiểm [ĐO 29/11/2026]

| Kiểm | Kết quả |
| --- | --- |
| `make -C report all` | PASS (exit 0), references resolved |
| `make -C report check` | PASS — 171 trang một mặt, 171 trang hai mặt, smoke 9 trang; A4; phông nhúng |
| `scripts/check_float_references.py` | PASS — 41 hình, 64 bảng, khớp cả hai bản |
| Metadata PDF (`pdfinfo` Title) | khớp từng ký tự `\ThesisTitle` ở cả hai bản |
| Bìa, cam kết, trang xác nhận chỉnh sửa, đầu trang | mang tên/đầu trang mới (`pdftotext`) |
| Bìa ngoài, trang 1, render 60 dpi | tên ngắt hai dòng cân đối, không tràn khung |

## Chưa làm

- **Slide** (`presentation/research-report/`) chưa dựng lại, vẫn mang tên cũ;
  `manage.py` đọc tên từ `metadata.tex` nên lần dựng deck sau sẽ nhận tên mới.
- Các biên bản cũ (08/11, 16/11, 17/11) giữ nguyên làm lịch sử.

## Phạm vi

Chỉ đổi tên đề tài và đầu trang. Không đổi số liệu, hình, bảng, giới hạn bằng
chứng; không chạy campaign; không commit/push. Build PDF không đồng nghĩa nghiệm
thu nghiên cứu.
