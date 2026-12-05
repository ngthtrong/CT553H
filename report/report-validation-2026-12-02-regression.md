# Biên bản bổ sung chẩn đoán hồi quy — 02/12/2026 (P1)

Lượt **P1** theo yêu cầu của Trọng sau lượt P0 ([mốc dự đoán 0](report-validation-2026-12-02-zero-baseline.md)).
Phân tích **post-hoc, mô tả** trên dự đoán OOF đã lưu của bốn recipe lõi; không train, không thêm nguồn nhãn, không đổi
protocol, `development_not_gate_closure` giữ nguyên, quyết định D-4 và giới hạn L1–L10 không đổi. Không sửa `system/`,
`data/`, `presentation/`, `reportTemplate/`. Không commit, không push. Dữ liệu máy đọc được:
[report-validation-2026-12-02-regression.json](report-validation-2026-12-02-regression.json). Phân tích gốc:
[research/regression-metrics-2026-12-02](../research/regression-metrics-2026-12-02/README.md).

## Phân tích mới

`research/regression-metrics-2026-12-02/analyze.py` (đọc `output/local/ef138c84579c842e/jobs/collect-core/*-oof.parquet` và
`saturation-cells.parquet`, chỉ ghi `results.json` cạnh nó). Script **assert** rằng MAE, RMSE và Spearman tính lại khớp bản
đã công bố (1e-10; Spearman 1e-9), và rằng nhãn đúng bằng trung bình hai nửa thí nghiệm, nên các chỉ số mới không đứng trên
đầu vào khác với bản luận văn đang dùng. Khoảng tin cậy: bootstrap 5 000 lần theo nhóm protein, seed 17.

## Kết quả đưa vào báo cáo

| Đại lượng | Giá trị |
| --- | --- |
| Slope hiệu chuẩn (giá trị đo theo giá trị dự đoán), LoRA-D | 0,956 [0,905; 1,006] |
| Slope, 4 recipe | 0,920 / 0,952 / 0,963 / 0,956; CI của 3 trên 4 chứa 1,0 (chỉ frozen-B dưới 1) |
| SD dự đoán so với SD đo | 0,358 so với 0,620 (LoRA-D) |
| Sàn MAE từ hai nửa thí nghiệm | **0,1384** [0,1330; 0,1436] (LoRA-D: 0,3650, gấp 2,6 lần) |
| Spearman giữa hai nửa | 0,7024; độ tin cậy Spearman–Brown 0,8252; **trần tương quan 0,9084** (LoRA-D: 0,5283) |
| Sai số của LoRA-D so với sàn, theo lớp hiệu ứng | \|Δ\|<1: gấp 2,0; Δ≥1: gấp **7,0**; Δ≤−1: gấp **5,7** |
| Hai nửa đồng thuận | tốt hơn ở ô Δ≥1 (0,2430) so với ô trung tính (0,2809) |
| Tầng WT PSI>5, giá trị đo trung bình so với dự đoán | −0,118 so với +0,044 (LoRA-D), +0,253 (frozen-B) |

**Chẩn đoán đúng là *thiếu phân tán*, không phải *sai thang* và không phải *nhiễu nhãn*.** Slope xấp xỉ 1 nghĩa là một dự
đoán lớn đáng tin; nhưng mô hình hiếm khi đưa ra dự đoán lớn, và ở các ô hiệu ứng mạnh sai số gấp 5,7–7,0 lần sàn nhiễu, trong
khi hai nửa thí nghiệm lại đồng thuận hơn ở đó. Câu cũ trong báo cáo ("consistent with underestimating effect magnitude,
không phân biệt được co rút mô hình với nhiễu đo") đã được sửa để dẫn tới mục mới thay vì để ngỏ.

## Hai điều đã sửa trong lượt này

Cả hai là lỗi của chính bản nháp đầu của tôi, phát hiện khi xem lại bảng ở kích thước đọc được, trước khi chấp nhận PDF:

1. **Trần tương quan.** Bản nháp ghi hệ số Spearman–Brown (0,8252) là trần Spearman. Hệ số đó là *độ tin cậy*, tức bình phương
   tương quan giữa nhãn trung bình và giá trị thật; trần tương quan là căn bậc hai của nó, **0,9084**. Bản nháp làm trần thấp
   hơn thực tế, tức đánh giá dư địa thấp hơn mức đúng.
2. **Cột bảng.** Hàng "Measurement floor" đặt giá trị MAE (0,1384) vào cột RMSE. Bảng nay có cột MAE riêng; hàng đổi tên
   *Measurement ceiling* vì chứa cả sàn sai số và trần tương quan.

Một thay đổi diễn giải cũng đã xảy ra: ban đầu tôi kết luận "thang dự đoán không bị nén và sai số ở hiệu ứng lớn là nhiễu".
Sàn theo từng lớp hiệu ứng bác bỏ nửa sau, nên kết luận được viết lại thành thiếu phân tán và sai số của mô hình.

## Thay đổi trong báo cáo

| Mục | Nội dung |
| --- | --- |
| §4.6 mới, "Predicted Scale and the Measurement Floor" | Hình 4.7 (a: ŷ–y mật độ log kèm đường đồng nhất, đường bình phương tối thiểu và trung bình theo bin; b: MAE theo lớp hiệu ứng kèm sàn của từng lớp) và Bảng 4.13 (MAE, RMSE, Spearman, $n_0$, slope, SD, hàng Measurement ceiling) |
| Mục chẩn đoán residual | Bỏ vế "không phân biệt được co rút mô hình với nhiễu đo", dẫn sang mục mới |
| §4.1.2 Evaluation Metrics | Một câu giới thiệu hai đại lượng chỉ dùng để chẩn đoán |
| Bảng 4.26 (RQ4, RQ1) | Đã có từ P0; không thêm ở P1 để không làm vỡ `longtable` |
| Kết luận | Một mệnh đề: sai số còn lại là của mô hình, không phải của nhãn (sàn 0,1384). Bỏ mệnh đề "ba seed dùng chung một phân hoạch ngoài" khỏi Findings vì Limitations đã nêu nguyên văn |

## Kiểm tra

| Kiểm tra | Cuối P0 | Cuối P1 |
| --- | --- | --- |
| `make all` | exit 0, 0 overfull | exit 0, 0 overfull |
| Số trang | 198 | **201** |
| Số hình / bảng | 47 / 71 | 48 / 72 |
| `make check` | PASS | PASS |
| `check_float_references.py` | PASS | PASS |
| `check_layout.py` | 0 chặn, 16 cảnh báo | 0 chặn, **16** cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 57 | 0 chặn, 57, 97 ngoại lệ |
| SHA-256 một mặt | `1ac20a7f…8238` | `56a37f9b…cb63e` |
| SHA-256 hai mặt | `fef1d259…9bb8` | `e53a94d5…b506b` |

Tập trang cảnh báo bố cục: cuối P0 `6, 14, 16, 32, 56, 95, 171, 198`; cuối P1 `6, 14, 16, 32, 56, 95, 174, 201`. Hai trang
cuối chỉ dịch chỉ số; p.174 là phần kết chương 4 (86% trắng), cùng loại với p.171 trước đó.

Hai bản dựng trung gian có một trang gần trắng (hai dòng cuối chương Kết luận tràn sang trang mới). Đã sửa bằng cách rút
ngắn phần thêm vào, không dùng `\newpage`, khoảng cách âm hay đổi cỡ chữ.

**Chưa giải thích được:** p.16 (chương 1) có khoảng trắng 251 pt so với 271 pt cuối P0. Không sửa chữ nào ở chương 1; nguyên
nhân chưa xác định. Cảnh báo vẫn nằm trong tập đã có.

## Giới hạn và việc chưa làm

- Sàn nhiễu dựa trên giả định hai nửa hoán đổi được, phương sai bằng nhau và độc lập. Nhiễu tương quan hoặc artefact thư viện
  dùng chung sẽ làm sàn thật **cao hơn** và trần thật **thấp hơn**, tức dư địa thật nhỏ hơn con số công bố. Sàn theo lớp hiệu ứng
  điều kiện hoá trên nhãn có nhiễu nên chệch lên; chiều chệch này củng cố, không làm yếu, kết luận. Hiệu chỉnh Spearman–Brown
  áp lên trung bình macro của tương quan hạng chỉ là xấp xỉ.
- Slope tính gộp mọi ô; không loại trừ nén thang trong từng vùng con.
- Các trang đã xem ở kích thước đọc được: PDF p.137, 138, 176. Trang 136 và các trang còn lại chỉ qua `check_layout.py`.
- **Chưa làm:** đánh giá footprint theo vị trí (P2), hình ma trận quan sát/dự đoán 28×19 (P2), heatmap vị trí × amino acid và
  phân bố Spearman theo peptide (P3). So sánh W với mốc dự đoán 0 đã có khoảng tin cậy trong phân tích (skill LoRA-D
  [0,1444; 0,1855]) nhưng chưa đưa vào bảng của W.
- Build không phải là nghiệm thu nghiên cứu.
