# Biên bản kiểm tra báo cáo — 22/11/2026c (RS-9: đọc toàn văn và rà ngôn ngữ)

Tiếp [report-validation-2026-11-22b.md](report-validation-2026-11-22b.md), không ghi đè. Gộp **RS-9** và **8.1**
của [plan-report.md](../plan-report.md) §7b/§8. Phạm vi: **ngôn ngữ, thuật ngữ và cách trình bày**. Không đổi số
liệu, kết quả âm hay giới hạn bằng chứng nào (Q-2).

## 1. Công cụ xác định chạy trước (N-7)

| Công cụ | Kết quả |
| --- | --- |
| `chktex` (đã cài trên máy) | 416 cảnh báo thô. Phân loại: **Warning 13 (101×) là lỗi thật** — câu kết thúc bằng chữ in hoa (PSI, pLM, CSV, FastAPI…) nên LaTeX dùng khoảng trắng viết tắt thay vì khoảng trắng cuối câu. Các nhóm còn lại là dương tính giả của văn bản này: W12 trong danh sách bước `\ucfull`, W8 với en-dash ghép tên (ubiquitin--proteasome), W9/W17 với khoảng nửa mở $(3,4]$, W24 với `\label` thụt đầu dòng, W44 với `\hline` theo mẫu Khoa |
| Quét trùng câu (1.894 câu ≥ 7 từ) | **0 câu trùng nguyên văn**; 5 cặp gần trùng, đã xem từng cặp: 1 là lặp có chủ đích (ranh giới tập T nhắc lại ở Ch.3 và Ch.4), 4 là chú thích ngắn/dài của cùng một hình hoặc dòng bảng thuật ngữ |
| Quét biến thể thuật ngữ | 13 cặp; 5 cặp thật sự không nhất quán (xem §3) |
| Quét văn phong | ngôi thứ nhất 0, thì tương lai 0, từ sáo AI 0, câu nhật ký 2, "còn phải làm" 1 |

## 2. Lỗi đã sửa

### 2.1 Chính tả kiểu chữ

**39 chỗ thêm `\@`** trước dấu chấm cuối câu, lấy đúng vị trí dòng/cột do `chktex` báo (không sửa tay, không đoán).
Sau đó `chktex` còn 42 cảnh báo W13 nhưng **không chỗ nào rơi vào dấu chấm** — tất cả là dấu `;` hoặc `:`, nơi
LaTeX không chèn khoảng trắng cuối câu, nên là dương tính giả.

### 2.2 Lỗi nội dung

| Chỗ | Lỗi | Sửa |
| --- | --- | --- |
| Bảng thuật ngữ, dòng 22 | **"Tile Tile"** — tên thuật ngữ bị nhân đôi và định nghĩa bị dán hai lần | Một tên, một định nghĩa |
| Ch.3 | **Hai mục cùng tên "Design Rationale"** (Part A nghiên cứu, Part B phần mềm) | Part B đổi thành *Technology Choices and Trade-offs* |
| Ch.1 §Functions of the System | Câu còn sót từ giai đoạn trước: "the added project, job and import flows **still require implementation and verification**" — mâu thuẫn với Ch.3/Ch.4, nơi các luồng này đã nghiệm thu | Viết lại: use case là **đặc tả yêu cầu**, Ch.3 mô tả hiện thực, Ch.4 báo cáo kịch bản nghiệm thu |
| Ch.3B §Local Execution View | Còn một câu kiểu P-4: "no decision record or **supervisor approval** exists for it" | "Selecting the adapted model in a local installation is a deployment choice; it changes neither the result of any stored analysis nor the status of any claim" |

### 2.3 Dẫn hồ sơ và phiên bản nội bộ (Q-12, sót lại sau hai đợt trước)

| Nội dung | Thay bằng |
| --- | --- |
| "the system SRS" (Ch.1, Ch.4) | "verified by an acceptance scenario of Chapter 4" · "map to the requirements of Chapter 1 and to the plan above" |
| "the project's deviation record", "the earlier design note" (Ch.3) | "Both departures are stated here so that the design and the code can be compared" |
| "recorded in the text of the container validation record" (Ch.4B) | "The skip was deliberate and is reported here rather than counted as a failure" |
| "scope v0.2" (Ch.3 ×2, kể cả nhãn nhóm trong bảng chức năng) | "the part added when the scope was widened" / bỏ nhãn |
| "In v3 …" (Ch.2 ×4) | "In the full-PSI campaign …" / bỏ |
| "the runner" / "the research runner" (Ch.1, Ch.3, Ch.4, Phụ lục A, Kết luận) | "the research implementation" / "the pipeline" |
| "closes the earlier gap where the serving identifier list was still empty" | "so the configuration that produced any prediction is fully identified" |

### 2.4 Câu kiểu nhật ký

| Trước | Sau |
| --- | --- |
| "**At this stage** the model cards marked these as cross-validation calibrators and left the final serving-model identifier list empty" | "These calibrators are cross-validated rather than fitted for a served model, so none of the models compared here carries the refit and the recorded lineage that inference integration requires" |
| "Serving cost, however, decides against promotion **for now**." | "Serving cost, however, is what keeps the adapted model from being promoted." |
| "The first release adds **dated** functional, recovery and resource-use reports" | "…adds the functional, recovery and resource-use reports of its acceptance run" |
| "The **old** restricted benchmark keeps its own macro-AUROC rules" (×2) | "The **earlier** restricted benchmark …" |

## 3. Thuật ngữ đã thống nhất

| Cặp | Chọn | Số chỗ đổi |
| --- | --- | --- |
| prototype / application | **application** (phần mềm đã nghiệm thu, không còn gọi là bản mẫu) | 7 trong Ch.4 + 6 dòng bảng sinh từ generator |
| research runner / research implementation | **research implementation**, **pipeline** | 6 |
| pretraining / pre-training | **pre-training** | 7 |
| pretrained / pre-trained | **pre-trained** | 10 |
| data set / dataset | **dataset** | 3 |
| pre-registered / fixed in advance | **fixed in advance** (tránh hàm ý có đăng ký trước công khai, vì luận văn nói rõ bộ câu hỏi không phải preregistration) | 12, gồm 2 nhãn cột trong generator |

**Giữ nguyên có chủ đích:** "wild type" (danh từ) cạnh "wild-type" (tính từ); "out of fold" (trạng ngữ) cạnh
"out-of-fold" (tính từ); "full range" cạnh "full-range"; "tile" cho đơn vị 28 residue và "window" khi cắt cả
protein — đúng định nghĩa ở Bảng thuật ngữ; "old-region clusters" là cặp đối lập được định nghĩa trong chính
thí nghiệm đó.

## 4. Kết quả kiểm cuối

| Kiểm | Kết quả |
| --- | --- |
| `make -C report all` | exit 0 |
| `make -C report check` | PASS — **171 trang** cả hai bản, A4, phông nhúng, smoke 9 trang |
| `scripts/check_float_references.py` | PASS — 41 hình, 64 bảng, khớp cả hai bản |
| `scripts/check_layout.py` | **0 chặn**; 24 cảnh báo khoảng trống = 12 trang × 2 bản, đều là trang cuối trước ranh giới chương/phần/danh mục cộng hai biểu mẫu một trang |
| `scripts/check_submission_text.py` | **4 chặn** (đúng 4 placeholder hành chính của D-2), 16 cảnh báo, 47 ngoại lệ đã duyệt — cảnh báo giảm từ 24 xuống 16 nhờ đợt này |
| `chktex` W13 trên dấu chấm | **0** |
| Macro số liệu | **308/308 giữ nguyên** so với HEAD; không mất, không thêm |

## 5. Còn lại trước khi nộp

| # | Việc | Chờ ai |
| --- | --- | --- |
| P-1 / 7.5 | Ngày bảo vệ và ba thành viên hội đồng (4 placeholder) | Trọng (D-2) |
| D-R2 | Có nhắc quyết định đóng mục tiêu development hay không | Trọng |
| P-6 | Đối chiếu `guideline-thesis/` về biểu mẫu phải ký trước khi nộp | Trọng |
| 8.2 / 8.3 | Rà bố cục lần cuối và biên bản cuối kèm hash, sau khi có D-2 | — |
| §6.1–6.7, P-8 | Phần hệ thống tổng thể | Chờ hoàn thành hệ thống |
| — | Sai lệch hash có sẵn trong hồ sơ nghiên cứu (xem biên bản 22/11b §7) | Trọng |

## 6. Hash bản dựng

```text
SHA-256 build/content/content.pdf
  95ce5ad6fdc8bd232c53ac9595e8aaf3bfb2002f9e215534e9fdb630e7a34c2b
SHA-256 build/content-twoside/content.pdf
  c7e3dd9599b15d85934478fd8b4e00afe0871c66fc99348be960cea8a436eb44

171 trang mỗi bản (đợt 2: 172). Giảm một trang do các câu rút gọn trong đợt này.
41 hình, 64 bảng — không đổi.
```

Đây là bản kiểm hình thức của RS-9; **không** phải bản nộp và **không** phải nghiệm thu nghiên cứu.
