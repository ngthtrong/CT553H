# Biên bản bổ sung cấu trúc sai số — 02/12/2026 (P3)

Lượt **P3** theo yêu cầu của Trọng, sau [P0](report-validation-2026-12-02-zero-baseline.md),
[P1](report-validation-2026-12-02-regression.md), [P2](report-validation-2026-12-02-footprint.md). Phân tích **post-hoc,
mô tả** trên dự đoán OOF đã lưu; không train, không thêm nguồn, không đổi protocol. `development_not_gate_closure`,
D-4, L1–L10 và model phục vụ giữ nguyên. Không sửa `system/`, `data/`, `presentation/`, `reportTemplate/`. Không commit,
không push. Máy đọc được: [report-validation-2026-12-02-structure.json](report-validation-2026-12-02-structure.json).
Phân tích gốc: [research/error-structure-2026-12-02](../research/error-structure-2026-12-02/README.md).

## Thay đổi trong báo cáo

| Mục | Nội dung |
| --- | --- |
| §4.1.2 | Bảng 4.2 "Regression and footprint measures": định nghĩa và đơn vị trung bình hoá của chín độ đo hồi quy/footprint |
| §4.7.3 mới "Where the Residual Sits and What the Seed Spread Says" | Hình 4.8 (bản đồ sai lệch vị trí × amino acid, kèm trung bình biên), Hình 4.9 (a: phân bố Spearman theo peptide; b: MAE theo ngũ phân vị seed spread), Bảng 4.15 |
| `main.tex` | `\input{assets/ch4/structure-numbers}` |

## Kết quả đọc thẳng

- Bias của LoRA-D −0,079; cấu trúc theo vị trí và amino acid **yếu**: các trung bình nhóm giải thích 0,6% tổng bình phương so
  với 0,5% kỳ vọng khi không có cấu trúc. Chỉ có kiểu hình dự đoán thấp hơn tương đối ở giữa cửa sổ (−0,06 so với +0,06 ở hai đầu) và Pro (−0,034).
- Spearman theo peptide: trung vị 0,53, hai peptide âm, 13 dưới 0,2 (frozen-D: 4 và 18).
- Seed spread chỉ là cờ yếu và chủ yếu trùng với cỡ dự đoán: Spearman với |sai số| 0,17, riêng phần sau khi giữ cỡ dự đoán 0,08;
  chính |dự đoán| dự báo sai số tốt hơn (0,21). Chưa hiệu chuẩn, nên không phải khoảng bất định.

## Điều chỉnh khi làm

- Lần chạy đầu cho 344/560 nhóm "có ý nghĩa" vì so với 0 thay vì so với bias chung; đã tính lại tương đối so với bias chung (70/560, kỳ vọng 28).
- Spearman tính lại của LoRA-B lệch 7e-8 do cách gộp ba seed; đổi sang đúng cách gộp của bản đã công bố thì khớp 1e-9.
- Macro "lệch tối đa" ban đầu lấy từ sai số tuyệt đối (0,196, gồm bias chung) nên câu "không nhóm nào lệch quá" sai; sửa thành lệch tương đối (0,12).
- Nhãn "(a)/(b)" của hình đè lên chú giải; chuyển lên tiêu đề trục.

## Kiểm tra

| Kiểm tra | Cuối P2 | Cuối P3 |
| --- | --- | --- |
| `make all` | exit 0, 0 overfull | exit 0, 0 overfull |
| Số trang | 203 | **206** |
| Số hình / bảng | 49 / 73 | 51 / 75 |
| `make check` | PASS | PASS |
| `check_float_references.py` | PASS | PASS |
| `check_layout.py` | 0 chặn, 16 cảnh báo | 0 chặn, **14** cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 57, 97 ngoại lệ | 0 chặn, 57, 97 ngoại lệ |
| SHA-256 một mặt | `e6238f00…ecff` | `877f1fef…7763` |
| SHA-256 hai mặt | `6817979e…4e87` | `065d2265…17e6` |

Trang cảnh báo bố cục: `6, 14, 32, 56, 95, 179, 206`. Trang 16 không còn cảnh báo và p.14 (danh mục bảng) đổi từ 83% xuống 77%
do danh mục dài thêm; không sửa chữ nào ở chương 1. Đã xem ở kích thước đọc được: PDF p.116 và 139–141 (số trang in 93 và 116–118).

## Giới hạn và việc chưa làm

- Số nhóm có KTC loại bias chung không phải 560 kiểm định; không hiệu chỉnh đa kiểm định. Ba seed dùng chung một phân hoạch ngoài.
- Bảng 4.2 nằm ở PDF p.116, trang liền sau lần dẫn đầu tiên (p.115); hợp lệ theo quy tắc float.
- Hình 4.8 và 4.9 có chữ nhỏ ở kích thước in; đọc được khi phóng to.
- **Chưa làm:** cập nhật Kết luận (đoạn Program nhắc seed spread) và Bảng đánh giá câu hỏi; hiệu chuẩn seed spread; đối chiếu ddof với đường suy luận ứng dụng.
- Build không phải là nghiệm thu nghiên cứu.
