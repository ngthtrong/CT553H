# Cấu trúc của sai số: vị trí × amino acid, phân bố theo peptide, seed spread — 02/12/2026

Phân tích **post-hoc, mô tả** trên dự đoán OOF đã lưu của bốn recipe lõi (W: 235 peptide, 221 nhóm, 122 412 ô).
Không train, không thêm nguồn, không nạp model. `development_not_gate_closure` giữ nguyên; không đóng G2/G3,
không đổi model phục vụ, không đổi D-4 và L1–L10.

Chạy: `.venv/bin/python -I research/error-structure-2026-12-02/analyze.py`. Kết quả: [results.json](results.json).
Script assert MAE và Spearman theo peptide khớp bản đã công bố, và bias khớp `regression-metrics-2026-12-02`.
Giao thức viết trong docstring trước khi tính.

## Ba phần

- **A. Bản đồ sai lệch** (LoRA-D): sai số có dấu trung bình (dự đoán − đo) trong 28 × 20 nhóm; KTC bootstrap theo nhóm
  protein, **tính tương đối so với bias chung** (độ lệch đồng đều không phải cấu trúc).
- **B. Phân bố Spearman theo peptide**, thay cho con số trung bình duy nhất.
- **C. Seed spread** (SD ba seed của một ô, đại lượng ứng dụng hiển thị) so với sai số tuyệt đối của trung bình ba seed,
  trong từng peptide; kèm tham chiếu |dự đoán| và tương quan riêng phần.

## Kết quả [ĐO] (LoRA-D, trừ khi ghi khác)

- Bias chung −0,079. Trung bình theo vị trí tương đối từ −0,06 (giữa cửa sổ) đến +0,06 (hai đầu); theo amino acid nhỏ
  (lớn nhất 0,034, Pro −0,034). 70/560 nhóm có KTC loại bias chung (kỳ vọng ngẫu nhiên 28); không nhóm nào lệch quá 0,12.
  Các trung bình nhóm giải thích 0,6% tổng bình phương sai số, so với 0,5% kỳ vọng khi không có cấu trúc.
- Spearman theo peptide: trung vị 0,53 (IQR 0,41–0,67), 2 peptide âm và 13 dưới 0,2 (frozen-D: 4 và 18). Tương quan giữa
  Spearman và độ biến thiên của đo trong peptide yếu (−0,09). Trung bình theo tầng WT PSI từ 0,66 (4–5) xuống 0,46 (>5).
- Seed spread so với |sai số|: Spearman 0,17 [0,15; 0,18]; |dự đoán| so với |sai số| 0,21; spread so với |dự đoán| 0,48;
  riêng phần 0,08 [0,07; 0,09]. MAE theo ngũ phân vị spread tăng từ 0,30 lên 0,48. Frozen: 0,08–0,09, riêng phần 0,02.

## [DIỄN GIẢI]

- Sai số còn lại chủ yếu đặc thù theo ô; hiệu chỉnh theo vị trí hoặc amino acid không loại được nó. Có một kiểu hình rõ duy nhất:
  dự đoán thấp hơn tương đối ở giữa cửa sổ và Pro.
- Thích nghi dịch phần thân của phân bố nhiều hơn là cắt đuôi.
- Seed spread chủ yếu theo cỡ dự đoán; hữu ích như cờ cho dự đoán lớn, không phải khoảng bất định đã hiệu chuẩn.

## Giới hạn

- Số nhóm có KTC loại bias chung không được đọc như 560 kiểm định; không hiệu chỉnh đa kiểm định, các KTC dùng chung bootstrap.
- Ba seed dùng chung một phân hoạch ngoài, nên spread chỉ phản ánh ngẫu nhiên huấn luyện.
- SD tính với ddof = 0 (thứ hạng không đổi khi đổi ddof); chưa đối chiếu ddof của đường suy luận ứng dụng.
- Post hoc, mô tả, trên quần thể đã được xem nhiều lần.
- Phụ (không đưa vào báo cáo): MAE ô của một seed 0,378 so với 0,365 của trung bình ba seed (LoRA-D).

Biên bản: [report-validation-2026-12-02-structure.md](../../report/report-validation-2026-12-02-structure.md).
