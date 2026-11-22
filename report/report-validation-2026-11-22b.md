# Biên bản kiểm tra báo cáo — 22/11/2026b (đợt rà soát bản nộp 2: RS-4, RS-5)

Tiếp [report-validation-2026-11-22.md](report-validation-2026-11-22.md), không ghi đè nó. Phạm vi:
**sắp xếp lại và cách trình bày**, không đổi số liệu, kết quả âm hay giới hạn bằng chứng (Q-2).
Quyết định nền: Trọng chọn **phương án A** cho bộ câu hỏi nghiên cứu
([rq-structure-decision-2026-11-22.md](rq-structure-decision-2026-11-22.md), 22/11).

## 1. Bộ câu hỏi nghiên cứu (phương án A)

| | Trước | Sau |
| --- | --- | --- |
| RQ1 | Training-label coverage | *(giữ nguyên)* |
| RQ2 | Representation and head | *(giữ nguyên)* |
| RQ3 | **Transfer learning** | **Cross-endpoint pre-training** — hết va chạm nghĩa với "transfer" sang tập held-source |
| RQ4 | Adaptation | **Adaptation and its cost** — nêu rõ cả chi phí huấn luyện và chi phí phục vụ |
| RQ5 | Generalisation **and reliability** *(gộp 4 thứ)* | **Generalisation across protein groups and to a held-out source** |
| RQ6 | — | **Calibration and decision utility** *(tách ra từ RQ5 cũ, gồm replay ngân sách cố định)* |

Mở đầu thêm hai câu theo đề xuất đã trình: RQ1–RQ4 là **thang can thiệp tăng dần** (thêm nhãn cùng endpoint →
nhãn endpoint khác → biểu diễn/head → encoder học được), RQ5–RQ6 hỏi giá trị của model ngoài dữ liệu đã chọn nó;
và **ứng dụng là Specific Objective 5, không phải một câu hỏi nghiên cứu**, nghiệm thu riêng ở Ch.4 Part B.

## 2. RS-5 — Chương 4 Part A xếp lại theo câu hỏi

Bảy tệp mục mới trong `chapters/sections/`; `current-evidence.tex` và `campaign-results.tex` trở thành tệp trỏ
(nội dung đã phân phối hết, giữ lại làm dấu vết).

| Tệp mới | Nội dung chuyển vào |
| --- | --- |
| `evaluation-setup.tex` | ba tập đánh giá; tập phát triển toàn dải PSI (dân số + giao thức + model/chỉ số); phạm vi và toàn vẹn campaign |
| `rq1-coverage.tex` | learning curve, số cụm, độ nhạy ngưỡng, coverage trên tập toàn dải, controls A/B/C/D và phân số dữ liệu |
| `rq2-representation.tex` | ridge/ΔPAP/gated, Degformer, interaction designs, W5 và ESM trên benchmark, head trên tập toàn dải, chín họ pLM, controls ngữ cảnh |
| `rq3-pretraining.tex` | scanning pre-training trên hai tập, phân tích theo loại cặp thay thế, trỏ phụ lục tile-label |
| `rq4-adaptation.tex` | frozen–LoRA ghép cặp, seed, epoch, arm B/D, strata, so chéo runtime, chi phí tính toán |
| `rq5-generalisation.tex` | residual diagnostics, locked transfer của ridge, refit và chấm T, Koren, cổng miền và dịch vụ |
| `rq6-reliability.tex` | hiệu chuẩn trên benchmark, hiệu chuẩn ba lớp của campaign, replay ngân sách cố định |

**Mỗi mục RQ mở bằng một câu trả lời ngắn in đậm**, rồi bằng chứng theo thứ tự "benchmark giới hạn → tập toàn dải",
rồi giới hạn. Đoạn "reading guide" cũ (liệt kê RQ ở đầu phần kết quả) bị bỏ vì các câu trả lời đã thay nó.

**Kiểm mất nội dung:** so từng dòng nội dung (bỏ comment) của ba tệp nguồn trước và sau khi chuyển —
**913 dòng, 0 dòng bị mất**. 30 dòng không còn đều là tiêu đề cũ, hai `\input` đã nghỉ, và đoạn reading guide
được thay bằng các câu trả lời. Hai tiêu đề trùng lặp sinh ra trong lần chuyển đầu đã được gỡ.

Bảng `tab:question-assessment` viết lại thành **sáu dòng**; bỏ đoạn *Next experiments and decision criteria*
(đã nằm ở Conclusion §Future Work, P-5). Hình 3.2 (`experiment-design`) thêm **dòng RQ6** và trỏ sang các nhãn
`sec:rq1`…`sec:rq6`.

## 3. RS-4 — Chương 3A

`chapters/sections/research-progress.tex` → **`design-rationale.tex`**, mục đổi tên thành **Design Rationale**:

- Bảng 3.1 đổi cột *Stage* → *Design step*: **bỏ cả 9 mốc ngày** ("12–15 Oct.", "31 Oct.–6 Nov."…) và mọi mã nội bộ;
  thêm một dòng cho đợt refit khoá. Nhãn bảng `tab:research-progress-history` → `tab:design-decisions`.
- Thêm tiểu mục **What Was Fixed in Advance and What Was Exploratory** — chỗ mà Mở đầu và Ch.4 cùng trỏ tới để
  phân biệt phần định trước với phần khám phá (bốn phân tích có tiêu chí ghi trước; phần còn lại là exploratory).
- Các tiểu mục còn lại giữ nguyên lập luận, bỏ mã và dùng macro cho số đếm tập dữ liệu.

## 4. Q-12 — mã thí nghiệm nội bộ

Bảng đổi tên đã áp dụng cho **37 chỗ** trong thân bài và trong generator:

| Mã | Thay bằng |
| --- | --- |
| G2 | the initial saturation benchmark / the first benchmark |
| E2 | the interaction-design comparison |
| P0 | the coverage question / the coverage extension |
| P1 | the learning-curve question |
| P3 | the cross-endpoint pre-training test |
| R0–R3 | the reproduction and parity checks |
| R6 | the representation and head comparison |
| v3 | the full-PSI campaign |

Generator: `build_ch4_assets.py` (hai dòng verdict của bảng learning curve, nhãn hàng của bảng interaction),
`build_transfer_assets.py` (bỏ macro `\nTCampaign` chứa hash campaign, không dùng trong thân bài).

## 5. Hình A.6 vẽ lại

`assets/diagrams/campaign/campaign-lineage.pdf` (hình drawio cuối cùng còn sót, in chữ "Kaggle" và "Still
required" bên trong ảnh) → **`assets/figures/campaign-lineage.tex`**, TikZ theo style chung: sáu khối đánh số,
nhãn "Hosted-GPU reference campaign" / "Local-GPU successor", khối cuối đổi từ "Still required" thành
"Outside the evaluated scope". Số 633 lấy từ macro `\nCampaignComplete` (Q-1).

## 6. Kết quả kiểm

| Kiểm | Kết quả |
| --- | --- |
| `make -C report all` | exit 0 |
| `make -C report check` | PASS — **172 trang** cả hai bản, A4, phông nhúng, smoke 9 trang |
| `scripts/check_float_references.py` | PASS — 41 hình, 64 bảng, khớp cả hai bản |
| `scripts/check_layout.py` | **0 chặn** (lề và float cắt đoạn đều sạch; lệch 1,5 pt của Bảng 3.1 đã hết sau khi đổi độ rộng cột); 26 cảnh báo khoảng trống = 13 trang × 2 bản, **tất cả** là trang cuối trước ranh giới chương/phần/danh mục cộng hai biểu mẫu một trang |
| `scripts/check_submission_text.py` | **còn 4 chỗ chặn**, đều là placeholder hành chính chờ D-2 (ngày bảo vệ + ba thành viên hội đồng); 47 ngoại lệ đã duyệt |
| Macro số liệu | **308/308 macro giữ nguyên** so với HEAD (không mất, không thêm); mọi macro dùng đều có định nghĩa |

RS-1 từ đầu giai đoạn: **230 → 67 → 4**. Bốn chỗ còn lại chính là cổng chặn nộp nhầm của P-1.

## 7. Còn lại

| # | Việc | Vì sao |
| --- | --- | --- |
| P-1 / 7.5 | 4 placeholder: ngày bảo vệ, ba thành viên hội đồng | Chờ D-2 |
| D-R2 | Có nhắc quyết định đóng mục tiêu development hay không | Trọng quyết sau; câu hiện tại đã bỏ |
| P-6 | Đối chiếu `guideline-thesis/` về biểu mẫu cần ký | Chờ Trọng |
| RS-9 | Đọc toàn văn một lượt (câu lặp, thuật ngữ, câu kiểu nhật ký) | Sau đợt này |
| 8.1 | Rà ngôn ngữ toàn văn | Gộp với RS-9 |
| 8.2 / 8.3 | Rà bố cục cuối và biên bản cuối có hash | Sau RS-9 |
| P-7, P-8, §6.1–6.7 | Use case/actor, kiến trúc, CDM/LDM/PDM, số test hệ thống, ảnh mới | Chờ hoàn thành hệ thống |

**Phát hiện ngoài phạm vi báo cáo (cần Trọng quyết định):** `scripts/validate_campaign_report.py` **FAIL** ở
khẳng định `sha(research/output-review-2026-11-06/integrity-recheck.json) == results.json
['fresh_integrity_recheck']['record_sha256']` (`05fbaf07…` so với `3012c9f2…` được ghi). Cây làm việc sạch;
cả hai tệp lần cuối do commit `1dd827a` ("update structure src") chạm vào, nên đây là **sai lệch có sẵn**, không
do đợt này. Cùng gốc với hash nguồn lạc hậu đã sửa ở đợt 1. **Số liệu trong luận văn không bị ảnh hưởng** —
sinh lại toàn bộ asset ở đợt 1 cho giá trị y hệt — nhưng bản tự kiểm của hồ sơ nghiên cứu không còn khớp, nên
truy vết Q-1 bị hở một mắt xích. Không tự sửa hồ sơ nghiên cứu.

## 8. Hash bản dựng

```text
SHA-256 build/content/content.pdf
  f578a115c51b9e2600ec97ad92a252e405a4cc582f29231353e2d73b489c6ff7
SHA-256 build/content-twoside/content.pdf
  5328ab443f55fc67b760488afc969c8157df15cadf9cc4b3f7e59f4034c22952

172 trang mỗi bản (đợt 1: 169). Tăng 3 trang do sáu tiêu đề mục RQ kèm câu trả lời ngắn,
tiểu mục mới ở §Design Rationale và hình lineage vẽ lại. 41 hình, 64 bảng — không đổi.
```

Đây là bản kiểm hình thức của đợt rà soát 2; **không** phải bản nộp và **không** phải nghiệm thu nghiên cứu.
