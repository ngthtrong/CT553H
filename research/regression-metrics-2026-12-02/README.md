# Chẩn đoán hồi quy trên OOF full-PSI — 02/12/2026

Phân tích **post-hoc, mô tả**, đọc lại các dự đoán OOF đã lưu của bốn recipe lõi
(`esm2_35m-{frozen,lora}-{B,D}`) trên quần thể phát triển W. Không train, không thêm nguồn nhãn,
không nạp model, không đổi protocol. Trạng thái giữ nguyên `development_not_gate_closure`; lượt này
**không** đóng G2/G3 và **không** đổi model phục vụ.

Chạy: `.venv/bin/python -I research/regression-metrics-2026-12-02/analyze.py`
Kết quả: [results.json](results.json) (có hash SHA-256 của mọi tệp đầu vào).

## Vì sao làm

Báo cáo đang đo chất lượng hồi quy bằng MAE và một bảng residual có dấu theo lớp hiệu ứng. Hai câu
hỏi mà bộ độ đo đó không trả lời được:

1. Thang dự đoán có bị co lại không? Mục [Residual Diagnostics] của báo cáo viết rằng hướng của
   residual "consistent with underestimating effect magnitude" nhưng tự ghi là không phân biệt được
   co rút mô hình với nhiễu đo.
2. Sai số còn lại là do mô hình hay do chính nhãn? Trần nhiễu duy nhất đang có là AUROC (0,9519 cho
   benchmark 91 peptide); chưa có trần nào cho hồi quy, và chưa có trần nào cho quần thể 235 peptide.

## Cách làm

- **Dự đoán.** Ensemble ba seed = trung bình dự đoán theo ô, đọc từ
  `output/local/ef138c84579c842e/jobs/collect-core/<recipe>-oof.parquet`.
- **Kiểm chéo bắt buộc.** Script assert MAE, RMSE và Spearman tính lại khớp với
  `research/output-review-2026-11-06/results.json` trong sai số 1e-10 (Spearman 1e-9). Nếu lệch,
  script dừng, nên các chỉ số mới không thể đứng trên đầu vào khác với bản đã công bố.
- **Hiệu chuẩn hồi quy.** Hồi quy OLS mức ô của **giá trị đo theo giá trị dự đoán**
  (`measured = intercept + slope · predicted`). Slope < 1 nghĩa là dự đoán bị nén về 0.
  Khoảng tin cậy: bootstrap 5 000 lần theo **nhóm protein** (seed 17), dùng thống kê đủ theo peptide
  nên mỗi lần lấy mẫu là khớp lại chính xác chứ không xấp xỉ.
- **Trần đo lường.** Nhãn là trung bình hai nửa thí nghiệm (`dpsi_mean = (dpsi_a + dpsi_b)/2`,
  script có assert). Độ lệch giữa hai nửa đo nhiễu của **một** nửa; đại lượng mô hình dự đoán là
  trung bình hai nửa. Với giả định hai nửa hoán đổi được, phương sai bằng nhau và độc lập, sai số
  của trung bình có độ lớn tuyệt đối trung bình bằng **một nửa** độ lệch giữa hai nửa, nên
  `MAE(a,b)/2` là sai số kỳ vọng của một bộ dự đoán hoàn hảo. Với tương quan, hiệu chỉnh
  Spearman–Brown `2ρ/(1+ρ)` cho **độ tin cậy** của nhãn trung bình, tức bình phương tương quan giữa
  nhãn trung bình và giá trị thật; trần tương quan mà một bộ dự đoán của giá trị thật có thể đạt với
  nhãn trung bình là **căn bậc hai** của độ tin cậy đó. Áp dụng hiệu chỉnh lên trung bình macro của
  các tương quan hạng là một phép xấp xỉ.

## Kết quả `[ĐO]`

Quần thể: 235 peptide, 221 nhóm protein, 122 412 ô. Mốc dự đoán 0 (peptide-macro MAE) = **0,4369**.

| Recipe | MAE | Skill | Spearman | Slope (CI 95%) | SD dự đoán | Peptide thua mốc 0 |
| --- | --- | --- | --- | --- | --- | --- |
| Frozen-B | 0,4034 | 0,0767 | 0,4835 | 0,920 [0,862; 0,981] | 0,327 | 65 |
| Frozen-D | 0,3904 | 0,1065 | 0,4897 | 0,952 [0,896; 1,012] | 0,317 | 46 |
| LoRA-B | 0,3637 | 0,1676 | 0,5241 | 0,963 [0,911; 1,018] | 0,363 | 31 |
| LoRA-D | 0,3650 | 0,1646 | 0,5283 | 0,956 [0,905; 1,006] | 0,358 | 33 |

SD của giá trị đo là 0,620 cho cả bốn. Skill của LoRA-D có CI [0,1444; 0,1855].

**Trần đo lường:** MAE giữa hai nửa (peptide-macro) = **0,2769**; suy ra sàn MAE cho nhãn trung bình
= **0,1384** [0,1330; 0,1436]. Spearman giữa hai nửa = **0,7024**; độ tin cậy Spearman–Brown của
nhãn trung bình = **0,8252**, tương ứng trần tương quan **0,9084**.

Sàn theo từng lớp hiệu ứng đo, đặt cạnh MAE của LoRA-D trên cùng tập ô:

| Lớp | Ô | Peptide | Hai nửa | Sàn | LoRA-D | Tỷ lệ so với sàn |
| --- | --- | --- | --- | --- | --- | --- |
| \|Δ\| < 1 | 108 782 | 235 | 0,2809 | 0,1404 | 0,2843 | 2,0 |
| Δ ≥ 1 | 12 053 | 198 | 0,2430 | 0,1215 | 0,8479 | **7,0** |
| Δ ≤ −1 | 1 577 | 151 | 0,3335 | 0,1668 | 0,9510 | **5,7** |

### Ba điều rút ra

**1. Chẩn đoán đúng là *thiếu phân tán*, không phải *sai thang* `[DIỄN GIẢI]`.** Hai quan sát phải
đọc cùng nhau:

- Hồi quy giá trị đo theo giá trị dự đoán cho slope 0,92–0,96, CI của ba trên bốn recipe chứa 1,0.
  Nghĩa là **khi mô hình dự đoán một hiệu ứng lớn thì giá trị đo trung bình đúng xấp xỉ bằng chừng
  ấy**. Dự đoán không bị lệch thang.
- Nhưng SD dự đoán chỉ 0,358 so với SD đo 0,620, và ở lớp \|Δ\| ≥ 1 sai số gấp 5,7–7,0 lần sàn
  nhiễu. Nghĩa là **mô hình hiếm khi đưa ra dự đoán lớn, nên bỏ sót phần lớn hiệu ứng lớn thực sự**.

Hai điều đó không mâu thuẫn: dự đoán lớn thì đáng tin, nhưng mô hình ít khi dám đưa ra. Vì vậy câu
hiện có trong báo cáo ("consistent with underestimating effect magnitude") đúng về hệ quả nhưng
chưa đúng về cơ chế, và cần viết lại cho chính xác.

**2. Sai số ở hiệu ứng lớn không giải thích được bằng nhiễu đo `[ĐO]`.** Đây là điều mục chẩn đoán
của báo cáo tự ghi là chưa phân biệt được. Hai nửa thí nghiệm **đồng thuận hơn** ở các ô hiệu ứng
dương lớn (0,2430) so với ô trung tính (0,2809), trong khi sai số của mô hình ở đó lại gấp ba lần.
Nhiễu nhãn vì vậy bị loại trừ như lời giải thích: phần sai số lớn đó là sai số mô hình.

Lưu ý chọn mẫu: lớp hiệu ứng được định nghĩa bằng chính nhãn có nhiễu, nên sàn theo lớp là ước
lượng **chệch lên** của nhiễu một ô chưa chọn lọc. Chệch lên càng củng cố kết luận, vì tỷ lệ thật
còn lớn hơn.

**3. Giới hạn hiện nay nằm ở mô hình, không ở nhãn `[DIỄN GIẢI]`.** LoRA-D ở 0,3650 còn cách sàn
0,1384 khoảng 2,6 lần; Spearman 0,5283 so với trần 0,9084. Nhãn đủ tốt để còn nhiều dư địa. Điều này
trả lời trực tiếp câu hỏi mà mục chẩn đoán của báo cáo đang để ngỏ.

**4. Lệch theo tầng WT PSI cùng hướng với tập chuyển giao `[ĐO]`.** Ở tầng PSI > 5 của W, giá trị đo
trung bình là **−0,118** trong khi LoRA-D dự đoán **+0,044** (frozen-B: **+0,253**). Đây đúng hướng
với điều tập T đã ghi nhận cho ridge khoá (đo −0,176, dự đoán +0,181). Nghĩa là mô hình tiếp tục dự
đoán ổn định hoá ở vùng mà phép đo cho thấy mất ổn định — trên **cả hai** quần thể.

## Giới hạn

- Mô tả, không nhân quả. Không có giả thuyết nào được đăng ký trước cho lượt này.
- Sàn MAE dựa trên một giả định về hai nửa (hoán đổi được, phương sai bằng nhau, độc lập). Nếu hai
  nửa có nhiễu tương quan hoặc artefact thư viện dùng chung, sàn thật sẽ **cao hơn**, tức dư địa thật
  **nhỏ hơn** con số ở trên. Đây là mốc thực nghiệm dưới một giả định, không phải chặn đã chứng minh.
- Sàn nói về nhãn, không nói về sinh học. Mô hình chạm sàn chỉ có nghĩa là khớp được độ lặp lại của
  phép đo này.
- Slope tính trên toàn bộ ô, gộp cell-micro; nó không loại trừ việc có nén thang trong từng vùng con.
- Không dùng kết quả nào ở đây để xếp hạng model phục vụ hay để đổi quyết định D-4.

## Dùng ở đâu trong luận văn

`report/assets/ch4/build_regression_assets.py` đọc `results.json` và sinh bảng, hình cùng các macro
số cho mục chẩn đoán của Chương 4. Hồ sơ kiểm PDF:
[report-validation-2026-12-02-regression.md](../../report/report-validation-2026-12-02-regression.md).
