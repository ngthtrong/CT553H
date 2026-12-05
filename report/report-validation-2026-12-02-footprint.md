# Biên bản bổ sung đánh giá footprint theo vị trí — 02/12/2026 (P2)

Lượt **P2** theo yêu cầu của Trọng, sau [P0](report-validation-2026-12-02-zero-baseline.md) và
[P1](report-validation-2026-12-02-regression.md). Phân tích **post-hoc, mô tả** trên dự đoán OOF đã lưu của bốn recipe
lõi; không train, không thêm nguồn nhãn, không đổi protocol. `development_not_gate_closure` giữ nguyên; quyết định D-4
và giới hạn L1–L10 không đổi; không đổi model phục vụ. Không sửa `system/`, `data/`, `presentation/`, `reportTemplate/`.
Không commit, không push. Dữ liệu máy đọc được: [report-validation-2026-12-02-footprint.json](report-validation-2026-12-02-footprint.json).
Phân tích gốc: [research/footprint-position-2026-12-02](../research/footprint-position-2026-12-02/README.md).

## Phân tích mới

`analyze.py` đọc OOF lõi và OOF đã hiệu chuẩn, **assert** MAE tính lại khớp giá trị chiến dịch, và ghi `results.json`.
Giao thức (ngưỡng ≥ 10 ô/vị trí, ≥ 20 vị trí/peptide, chỉ số chính, quy tắc chọn ví dụ) được viết trong docstring trước
khi tính. Báo cáo sinh bảng/hình/macro qua `assets/ch4/build_footprint_assets.py`.

## Kết quả đưa vào báo cáo

| Đại lượng | Giá trị |
| --- | --- |
| Spearman footprint LoRA-D | 0,594 [0,562; 0,625]; frozen-D 0,545 |
| Positional prior (chỉ số vị trí) | 0,067 [0,032; 0,105] |
| Trần từ hai nửa thí nghiệm | 0,973 |
| Top-3 trùng khớp LoRA-D | 1,65 (ngẫu nhiên 0,32; gấp 5,1 lần) |
| LoRA − frozen | +0,049 [0,034; 0,063] (D); +0,053 [0,038; 0,068] (B) |
| Footprint xác suất LoRA-D | 0,475 |
| Peptide tương quan âm | 3 (LoRA-D); 6 (frozen, LoRA-B) |

Điểm cần đọc thẳng: footprint là tín hiệu thật nhưng còn xa trần; tỉ lệ peptide có ≥ 1 vị trí trùng top-3 **không**
tăng khi thích nghi (89% so với 90%); dự đoán phẳng hơn đo (SD 0,247 so với 0,395); ở peptide phân vị 90 mô hình bỏ sót
vùng ổn định mạnh quanh vị trí 3–12.

## Thay đổi trong báo cáo

| Mục | Nội dung |
| --- | --- |
| §4.8.3 mới "Position-Level Footprint" (trong RQ6) | Bảng 4.24, Hình 4.11 (ma trận 20×28 đo/dự đoán cho phân vị MAE 10/50/90 + đường footprint) |
| `main.tex` | `\input{assets/ch4/footprint-numbers}` |
| Kết luận, Bảng 4.26 | **Chưa cập nhật** để không làm vỡ bố cục; nêu trong phần việc chưa làm |

## Điều chỉnh khi làm

Giả định "mọi peptide ≥ 20 vị trí" sai (11 peptide thiếu vị trí, 7 bị loại) nên đổi thành loại trừ có đếm; trung vị ban
đầu rơi vào peptide Spearman không xác định nên quy tắc ví dụ giới hạn vào peptide chấm được (trước khi vẽ). Hình lần đầu
có đường footprint bị cắt và ô wild type trông như ΔPSI ≈ 0; đã sửa (xám riêng, trục theo từng hàng). Tên macro chứa chữ
số làm LaTeX lỗi; đổi sang chữ cái. Câu cuối và khoảng tin cậy lồng ngoặc được viết lại sau khi xem bản dựng.

## Kiểm tra

| Kiểm tra | Cuối P1 | Cuối P2 |
| --- | --- | --- |
| `make all` | exit 0, 0 overfull | exit 0, 0 overfull |
| Số trang | 201 | **203** |
| Số hình / bảng | 48 / 72 | 49 / 73 |
| `make check` | PASS | PASS |
| `check_float_references.py` | PASS | PASS |
| `check_layout.py` | 0 chặn, 16 cảnh báo | 0 chặn, **16** cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 57, 97 ngoại lệ | 0 chặn, 57, 97 ngoại lệ |
| SHA-256 một mặt | `56a37f9b…cb63e` | `e6238f00…ecff` |
| SHA-256 hai mặt | `e53a94d5…b506b` | `6817979e…4e87` |

Trang cảnh báo bố cục: `6, 14, 16, 32, 56, 95, 176, 203` (so với `…174, 201`; chỉ dịch chỉ số). Đã xem ở kích thước đọc
được: PDF p.151–153 (mục mới, bảng, hình). Các trang còn lại chỉ qua script kiểm tra.

## Giới hạn và việc chưa làm

- Trần footprint giả định hai nửa hoán đổi được với nhiễu độc lập; hiệu chỉnh Spearman–Brown trên trung bình macro là xấp xỉ.
- Positional prior chỉ dùng chỉ số vị trí; mốc mạnh hơn chưa thử. Ba ví dụ chỉ minh hoạ.
- **Chưa làm:** P3 (heatmap sai lệch vị trí × amino acid, phân bố Spearman theo peptide, bảng độ đo ở §4.1.2); cập nhật
  Kết luận và Bảng 4.26 cho footprint.
- Build không phải là nghiệm thu nghiên cứu.
