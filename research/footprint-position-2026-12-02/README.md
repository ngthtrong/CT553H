# Footprint theo vị trí trên OOF full-PSI — 02/12/2026

Phân tích **post-hoc, mô tả**, đọc lại dự đoán OOF đã lưu của bốn recipe lõi
(`esm2_35m-{frozen,lora}-{B,D}`) trên quần thể phát triển W (235 peptide, 221 nhóm protein). Không train,
không thêm nguồn nhãn, không nạp model, không đổi protocol. Trạng thái giữ nguyên
`development_not_gate_closure`; **không** đóng G2/G3, **không** đổi model phục vụ, không đổi quyết định D-4
và giới hạn L1–L10.

Chạy: `.venv/bin/python -I research/footprint-position-2026-12-02/analyze.py`
Kết quả: [results.json](results.json) (hash SHA-256 của mọi tệp đầu vào). Giao thức viết trong docstring của
script **trước khi** tính số; không chỉnh gì sau đó, trừ hai điều chỉnh ghi ở mục "Điều chỉnh".

## Vì sao làm

Footprint (trung bình tác động của các thay thế tại từng vị trí) là đầu ra trung tâm của ứng dụng, nhưng
chương 4 chỉ đánh giá theo ô. Câu hỏi: mô hình có chỉ ra đúng *vị trí* nhạy cảm không?

## Cách làm

- Footprint thô của một vị trí = trung bình ΔPSI dự đoán (hoặc đo) trên các thay thế quan sát được; vị trí cần
  ≥ 10 ô, peptide cần ≥ 20 vị trí.
- **Chỉ số chính:** Spearman giữa footprint dự đoán và footprint đo trong từng peptide, trung bình trên peptide;
  KTC 95% bootstrap 5 000 lần theo nhóm protein (seed 17).
- **Phụ:** footprint xác suất (trung bình `p_plus` đã hiệu chuẩn so với tỉ lệ ô có ΔPSI ≥ 1, chỉ peptide có tỉ lệ
  không hằng); trùng khớp top-3 vị trí (ngẫu nhiên: 9/28 = 0,32); tỉ lệ peptide có ≥ 1 vị trí trùng.
- **Mốc không mô hình:** "positional prior" = trung bình ΔPSI đo theo chỉ số vị trí trên các peptide của các fold
  ngoài còn lại (chỉ mang hiệu ứng vị trí dọc cửa sổ, không có thông tin trình tự).
- **Trần đo:** footprint của hai nửa thí nghiệm, hiệu chỉnh Spearman–Brown, lấy căn bậc hai.
- **Ví dụ minh hoạ:** peptide có MAE ô của LoRA-D gần nhất phân vị 10/50/90 trong số peptide được chấm; chọn theo MAE,
  không theo mức khớp footprint.

## Kết quả [ĐO]

| Nguồn footprint | Spearman [KTC 95%] | Spearman xác suất | Top-3 | ≥ 1 trong 3 | Peptide âm |
| --- | --- | --- | --- | --- | --- |
| Frozen-B | 0,539 [0,509; 0,568] | 0,399 | 1,46 | 90% | 6 |
| Frozen-D | 0,545 [0,514; 0,576] | 0,397 | 1,46 | 90% | 6 |
| LoRA-B | 0,591 [0,558; 0,623] | 0,479 | 1,59 | 85% | 6 |
| LoRA-D | 0,594 [0,562; 0,625] | 0,475 | 1,65 | 89% | 3 |
| Positional prior | 0,067 [0,032; 0,105] | – | 0,29 | 26% | – |
| Ngẫu nhiên / trần | trần 0,973 | – | 0,32 | – | – |

Quần thể chấm: 228 peptide (7 peptide < 20 vị trí bị loại; 11 peptide có < 28 vị trí), 195 cho footprint xác
suất. LoRA − frozen: +0,049 [0,034; 0,063] (D), +0,053 [0,038; 0,068] (B).

## [DIỄN GIẢI]

- Footprint là tín hiệu thật, không do chỉ số vị trí: 0,594 so với 0,067; top-3 gấp 5,1 lần ngẫu nhiên.
- LoRA cải thiện so với frozen cùng chiều với kết quả theo ô; nhưng còn xa trần 0,973.
- Footprint xác suất yếu hơn (0,475); dự đoán phẳng hơn đo (SD 0,247 so với 0,395), tương ứng với thiếu phân tán ở
  mục chẩn đoán hồi quy ([regression-metrics-2026-12-02](../regression-metrics-2026-12-02/README.md)).
- Tỉ lệ ≥ 1 trong 3 **không** tốt hơn khi thích nghi (89% LoRA-D so với 90% frozen-D); 3 peptide vẫn có tương quan âm với LoRA-D.
- Ví dụ phân vị 90 (ANKZF1 5): vùng ổn định mạnh quanh vị trí ~3–12 phần lớn bị bỏ sót.

## Giới hạn

- Trần dựa trên giả định hai nửa hoán đổi được, nhiễu độc lập; hiệu chỉnh Spearman–Brown áp lên trung bình macro
  của tương quan hạng chỉ là xấp xỉ.
- Positional prior chỉ dùng chỉ số vị trí; một mốc mạnh hơn (ví dụ composition trình tự) chưa được thử.
- Footprint xác suất chỉ xác định cho peptide có tỉ lệ ô dương thay đổi giữa các vị trí; 7 peptide bị loại.
- Ba ví dụ minh hoạ, không phải mẫu đại diện. Phân tích mô tả, post hoc, trên quần thể đã được xem nhiều lần.

## Điều chỉnh trong lúc làm (đã ghi để không âm thầm)

1. Giả định ban đầu "mọi peptide có ≥ 20 vị trí" sai (11 peptide thiếu); đổi thành loại trừ có đếm (7 peptide).
2. Ví dụ trung vị ban đầu rơi vào peptide có Spearman không xác định; quy tắc chọn được giới hạn vào peptide
   chấm được, **trước** khi vẽ hình (ghi trong docstring).

Báo cáo: [report-validation-2026-12-02-footprint.md](../../report/report-validation-2026-12-02-footprint.md).
