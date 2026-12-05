# Biên bản bổ sung mốc dự đoán 0 cho quần thể phát triển — 02/12/2026

Lượt sửa **P0** theo yêu cầu của Trọng ngày 02/12: cân bằng chuẩn trình bày giữa quần thể phát triển W và tập chuyển
giao T. Trước lượt này, chỉ các bảng của T có mốc *dự đoán 0*; các bảng của W không có, nên người đọc không thấy được
rằng ở tầng WT PSI > 5 của W không recipe nào thắng mốc đó.

Đây là **kiểm hình thức và trình bày**, không phải nghiệm thu nghiên cứu. Không train lại, không thêm nguồn nhãn,
không đổi model phục vụ. `scientific_status` giữ nguyên `development_not_gate_closure`; quyết định D-4 ngày 17/11 và
các giới hạn L1–L10 không bị lượt này thay đổi. Không sửa `system/`, `research/`, `data/`, `presentation/`,
`reportTemplate/`. Không commit, không push. Dữ liệu máy đọc được:
[report-validation-2026-12-02-zero-baseline.json](report-validation-2026-12-02-zero-baseline.json).

## Nguồn số liệu

Không có phân tích mới. Mọi con số thêm vào đều đọc từ hai tệp kết quả đã ghim:

| Tệp | SHA-256 | Dùng cho |
| --- | --- | --- |
| `research/output-review-2026-11-06/results.json` | `ed3e928c…3552` | MAE/AUROC/AP theo recipe và theo tầng (như trước) |
| `research/progress-review-2026-11-06/local-audit.json` | `2ea1d423…95f5` | `zero_mae` theo tầng và `mean_signed_error_cell_micro` theo fold |

`local-audit.py` tính `mae` và `zero_mae` bằng cùng một phép gộp peptide-macro
(`groupby('peptide_id').error.mean().mean()`), nên hai cột đặt cạnh nhau được. Generator
`build_campaign_assets.py` nay đọc cả hai tệp và in hash của cả hai vào đầu mỗi bảng sinh ra.

### Bốn khẳng định được kiểm trong generator

Generator dừng build nếu một trong bốn điều sau sai, nên không thể lặng lẽ in ra số lệch nguồn:

1. MAE theo tầng của `results.json` trùng khớp tuyệt đối với `local-audit.json` cho cả 4 recipe × 4 tầng (sai khác 0).
2. `zero_mae` giống hệt nhau giữa 4 recipe trong cùng một tầng — đúng như kỳ vọng, vì mốc này chỉ phụ thuộc nhãn.
3. Bốn tầng WT PSI phân hoạch đúng 235 peptide (91 + 85 + 36 + 23).
4. Trung bình có trọng số theo số peptide của MAE từng tầng tái lập đúng MAE tổng của từng recipe (sai khác ≤ 5,6 × 10⁻¹⁷).

Khẳng định 3 và 4 là cơ sở để **suy ra** mốc dự đoán 0 tổng thể `0.4369` từ bốn giá trị theo tầng, thay vì tính lại
từ dữ liệu gốc.

## Thay đổi

| Mục | Nội dung |
| --- | --- |
| Bảng 4.11 (`tab-campaign-core`) | Thêm cột **Skill** (`1 − MAE/MAE₀`) và **Bias** (cell-micro signed error), thêm hàng **Zero predictor** (MAE `0.4369`, các cột xếp hạng để `–` vì mốc này không xếp hạng) |
| Bảng 4.12 (`tab-campaign-strata`) | Thêm cột **Zero** và hai cột frozen (`Fr.-B`, `Fr.-D`); đổi tên bảng thành *Peptide-macro MAE by WT-PSI stratum against the zero predictor* |
| Chú thích hai bảng | Định nghĩa Skill, nêu rõ Bias dùng phép gộp khác với các cột peptide-macro bên cạnh, nêu rõ ở tầng > 5 cột Zero thấp hơn cả bốn recipe và cột cuối không cho thấy điều đó |
| §4.6.1 (RQ4) văn bản | Thêm mốc tuyệt đối và skill của bốn recipe; nêu Bias đổi dấu giữa các recipe; nêu rõ cải thiện ở tầng > 5 là so với nhánh B chứ không so với nhãn, kèm con số và nhãn *mô tả, không phải contrast đã kiểm định* |
| Bảng 4.25 (RQ1, RQ4) | RQ1: thêm mệnh đề hạn định cho câu "gains concentrate at high WT PSI". RQ4: thêm so sánh với mốc dự đoán 0 |
| Kết luận §1.1 | Một câu: biên độ so với mốc dự đoán 0 là `0.1646` trên W và `0.1378` trên T, và bằng 0 ở tầng ổn định nhất của **cả hai** quần thể |
| Macro mới | `\nCampaignZero`, `\nCampaignSkill{FrozenB,FrozenD,LoraB,LoraD}`, `\nCampaignBias{FrozenB,LoraD}`, `\nCampaignGtFive{N,Zero,LoraB,LoraD,FrozenB,DeltaLoraB,DeltaLoraD}`, `\nTSkillLora` |

### Số liệu được công bố thêm

Quần thể phát triển W, peptide-macro MAE, mốc dự đoán 0 = `0.4369`:

| Recipe | MAE | Skill | Bias (cell-micro) |
| --- | --- | --- | --- |
| Frozen-B | 0.4034 | 0.0767 | +0.0537 |
| Frozen-D | 0.3904 | 0.1065 | −0.0197 |
| LoRA-B | 0.3637 | 0.1676 | −0.0370 |
| LoRA-D | 0.3650 | 0.1646 | −0.0788 |

Theo tầng WT PSI:

| WT PSI | n | Zero | Fr.-B | Fr.-D | LoRA-B | LoRA-D |
| --- | --- | --- | --- | --- | --- | --- |
| ≤ 3 | 91 | 0.4668 | 0.4123 | 0.4155 | 0.3884 | 0.4002 |
| (3, 4] | 85 | 0.4737 | 0.4117 | 0.4039 | 0.3812 | 0.3815 |
| (4, 5] | 36 | 0.3897 | 0.3636 | 0.3350 | 0.3092 | 0.3033 |
| **> 5** | **23** | **0.2567** | 0.3996 | 0.3277 | 0.2863 | 0.2613 |

Ở tầng > 5, cả bốn recipe đều **tệ hơn** mốc dự đoán 0. Khoảng cách thu hẹp khi thêm adaptation
(LoRA-B +0.0296 → LoRA-D +0.0046) nhưng không đổi dấu. Kết quả âm này cùng hướng với nghịch đảo mà
tập chuyển giao T đã công bố ở tầng ổn định nhất (ΔMAE +0.0152, khoảng điều chỉnh [0.0051, 0.0260]),
nhưng trên W **không có khoảng tin cậy** và tầng chỉ có 23 peptide, nên báo cáo ghi nó là quan sát mô tả.

## Kiểm tra

Bản nền để so sánh được dựng trong scratchpad bằng cách đảo ngược đúng các sửa đổi của lượt này trên một bản sao của
`report/`, rồi build lại — nên các cột dưới đây tách được ảnh hưởng của lượt này khỏi các thay đổi chưa commit có
sẵn trên đĩa.

| Kiểm tra | Bản nền (đảo ngược lượt P0) | Sau lượt P0 |
| --- | --- | --- |
| `make -C report all` | exit 0, 0 overfull | exit 0, 0 overfull |
| Số trang (một mặt / hai mặt) | 197 / 197 | **198 / 198** |
| SHA-256 một mặt | `bac2a597…4e51` | `1ac20a7f…8238` |
| SHA-256 hai mặt | `3d7dd366…60b9` | `fef1d259…9bb8` |
| `make -C report check` | — | PASS |
| `check_float_references.py` | — | PASS: 47 hình, 71 bảng |
| `check_layout.py` | 0 chặn, **16** cảnh báo | 0 chặn, **16** cảnh báo |
| `check_submission_text.py --pdf` | — | 0 chặn, 57 cảnh báo, 97 ngoại lệ |

Tập trang bị cảnh báo khoảng trắng **không đổi** so với bản nền: `p.6, 14, 16, 32, 56, 95, 171, 198`
(bản nền `…, 170, 197`; hai trang cuối chỉ dịch chỉ số do tài liệu dài thêm một trang). Không phát sinh
trang trắng mới.

### Hai vấn đề bố cục đã phát sinh và đã xử lý

Bản nháp đầu của lượt này dài 200 trang với 20 cảnh báo, tức **4 cảnh báo mới**. Cả hai nguyên nhân đều do phần văn
bản thêm vào, và đã được sửa bằng cách rút gọn chính phần đó, không dùng `\newpage`, `\clearpage`, khoảng cách âm hay
đổi cỡ chữ:

1. **PDF p.152 (43% trắng).** Ô RQ1 của Bảng 4.25 cao thêm 3 dòng khiến `longtable` không còn bắt đầu được ở trang
   trước. Rút mệnh đề hạn định RQ1 từ 3 dòng xuống 2 dòng thì bảng trở lại trang cũ.
2. **PDF p.177/178 (95% trắng).** Hai câu thêm vào phần Kết luận đẩy 2 dòng cuối chương sang một trang gần như trắng.
   Gộp hai câu thành một mệnh đề duy nhất trong đoạn về adaptation (giữ đủ ba thông tin: mốc dự đoán 0, skill trên cả
   hai quần thể, và việc tầng ổn định nhất không có cải thiện) thì chương kết thúc lại trong trang cũ.

Ngoài ra, bảng 4.12 ở dạng 8 cột lần đầu bị overfull 23,8 pt; sửa bằng cách bỏ cột `X` co giãn (dùng `lrrrrrrl`
như `tab-transfer-strata` vốn đã có cùng hình dạng) và viết tắt đầu cột thành `Fr.-B`/`Fr.-D` (đã có tiền lệ ở
`tab-progress-effect-errors`), với chú thích giải nghĩa.

Một lỗi chặn của `check_submission_text.py` cũng đã phát sinh và được sửa: cụm "is not yet" trong ô RQ1 bị bắt theo
luật văn phong báo cáo tiến độ; viết lại không dùng cụm đó.

## Giới hạn của lượt này

- Lượt này **chỉ công bố** mốc dự đoán 0 vốn đã tính sẵn trong hồ sơ audit; nó không tạo ra bằng chứng mới và không
  tính thêm khoảng tin cậy nào. So sánh với mốc dự đoán 0 trên W vẫn chưa có bootstrap, khác với trên T.
- Chưa bổ sung RMSE, Spearman, R², trần nhiễu hồi quy, biểu đồ ŷ–y hay đánh giá footprint mức vị trí; đó là các mục
  P1–P2 chưa thực hiện.
- Các trang đã xem ở kích thước đọc được: PDF p.133, 134 (hai bảng), p.152, 153 (Bảng 4.25), p.172, 173, 174,
  p.177, 178 (Kết luận). Các trang còn lại chỉ kiểm qua `check_layout.py` và `check_float_references.py`.
- Build không phải là nghiệm thu nghiên cứu. Các phát biểu khoa học, phạm vi claim và giới hạn giữ nguyên như trước
  lượt này, trừ phần được ghi trong bảng *Thay đổi* ở trên.
