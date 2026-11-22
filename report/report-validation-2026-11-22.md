# Biên bản kiểm tra báo cáo — 22/11/2026 (đợt rà soát bản nộp 1)

Phạm vi: **kiểm hình thức và văn phong**, không phải nghiệm thu nghiên cứu. Không có số liệu, kết quả âm hay giới
hạn bằng chứng nào bị đổi trong đợt này (Q-2). Theo [plan-report.md](../plan-report.md) §7b, đợt 1 gồm RS-1, RS-2,
RS-3, RS-6 (phần không chờ hệ thống), RS-7, RS-8 và P-2…P-5. Không ghi đè các biên bản trước.

## 1. Quyết định được áp dụng trong đợt này

| Mã | Quyết định của Trọng (22/11) | Áp dụng |
| --- | --- | --- |
| D-R3 | Giữ ngoại lệ Q-12 (lệnh cài đặt ở Phụ lục A, tên endpoint/bảng trong bảng thiết kế); §*Offline Research Campaign Workflow* **rút gọn** | §Phụ lục A đổi thành *Reproducing the Research Results*, hai đoạn ở mức khái niệm |
| D-R4 | **Có** xếp Ch.4A theo câu hỏi nghiên cứu, nhưng **rà luồng logic bộ câu hỏi trước** | Chẩn đoán + ba phương án ở [rq-structure-decision-2026-11-22.md](rq-structure-decision-2026-11-22.md); RS-4/RS-5 chờ chọn |
| P-4 | Bỏ câu về người quyết định đóng mục tiêu development **ngay**; D-R2 quyết định sau | Đã bỏ ở Abstract, Tóm tắt, Introduction, Conclusion, Ch.4 |
| P-7 | **Đợi hoàn thành hệ thống**, không chốt phiên bản trung gian | §6 (6.1–6.7), P-8 và phần hệ thống của RS-6 nằm lại |
| D-2 (một phần) | `\ThesisDate` = **12/2026**, chưa xác định ngày | `config/metadata.tex`; ngày bảo vệ và ba thành viên hội đồng vẫn là placeholder |

## 2. Công cụ mới (chỉ đọc)

| Script | Việc | Kết quả lần đầu |
| --- | --- | --- |
| `scripts/check_submission_text.py` (RS-1) | Quét nguồn `.tex` (bỏ comment, bỏ verbatim) và văn bản PDF theo 4 nhóm: ngày thực hiện (Q-11), văn phong tiến độ, mã nguồn/phiên/mã hồ sơ (Q-12), placeholder. Hai mức: chặn / cảnh báo. Ngoại lệ khai báo trong `scripts/submission-text-allowlist.json` theo tệp + mẫu + ngữ cảnh | **230 chặn** trước đợt này |
| `scripts/check_layout.py` (V-5, V-6, 8.2) | Lề: chữ ra ngoài vùng văn bản (trái 3,5 cm / phải 2 cm / trên–dưới 3 cm). Float cắt ngang đoạn văn: khoảng trống ≥ 36 pt mà dòng trên không kết câu và dòng dưới không thụt đầu dòng. Khoảng trống: đo trên **ảnh render** nên hình và bảng được tính là nội dung | 1 chỗ tràn lề, 0 float cắt đoạn |

Hai script thay cho các lệnh rời dùng ở đợt 18/11 (V-5/V-6), để lần kiểm cuối (RS-9, 8.2) chạy lại được.

## 3. Thay đổi nội dung

### 3.1 Phần đầu (RS-2, P-2, P-9)

- Bỏ `frontmatter/research-status.tex` khỏi `main.tex`. Tệp giữ lại kèm ghi chú RETIRED. Ba ý phải giữ đã được
  kiểm là còn: ba tập dữ liệu trả lời ba câu hỏi khác nhau (Conclusion §Limitations, viết thêm cho đủ cả ba),
  ba seed dùng chung một outer partition nên là lượt fit lặp lại chứ không phải ba tập test (cùng mục), và T đã
  được khảo sát trước nên không phải kiểm định độc lập (Ch.3 §Refit, Ch.4 §Transfer, Conclusion).
- Abstract và Tóm tắt: bỏ mốc bằng chứng, bỏ "This report", bỏ câu về người quyết định. **Mỗi bản đúng một trang** —
  lần dựng đầu dòng *Keywords* tràn sang trang sau, đã rút gọn hai đoạn và kiểm lại.

### 3.2 Introduction (RS-3, 7.3)

| Tiêu đề cũ | Tiêu đề mới |
| --- | --- |
| *Research Questions Organising This Progress Report* | *Research Questions* |
| *Contributions Achieved and Still Expected* | *Contributions* |
| *Structure and Status of This Report* | *Thesis Organisation* |

§Contributions viết lại thành bảy đóng góp, **mỗi đóng góp trỏ tới mục chứng minh** (`sec:method-design`,
`sec:experiments`, `sec:res-fullpsi`–`sec:lora-results`, `sec:transfer-refit`, `sec:res-prioritization`, Ch.4 Part B),
kèm một đoạn nêu bốn điều **không** được claim. Bỏ mã đề tài CT553H khỏi văn xuôi, bỏ ngày nghiệm thu khỏi phạm vi.
Nội dung danh sách RQ **chưa đổi** (chờ phương án).

### 3.3 Ch.4 và Conclusion (P-3, P-5, RS-7)

- Ch.4 §*Remaining Evaluation* (danh sách việc còn nợ) → §*What the Results Do Not Cover*: bốn ranh giới của
  bằng chứng, viết như giới hạn thiết kế, trỏ sang Future Work.
- Conclusion: *Provisional Findings at the Progress Cutoff* → *Findings*; *Priorities for the Next Research Phase*
  → *Future Work*, bốn đoạn, hấp thu đủ sáu mục của danh sách Ch.4 cũ (nguồn ngoài chưa audit, học lại learning
  curve, lỗi ở miền PSI cao và trôi xác suất, artefact phục vụ, nghiên cứu tiến cứu về ưu tiên hoá, tách miền
  PSI khỏi protein, kiểm thử với người dùng và bàn phím/trình đọc màn hình) cộng nhóm ngoài phạm vi.
- §Limitations: thêm câu ba tập dữ liệu khác nhau; "remain pending" của nguồn ngoài/cấu trúc viết lại thành
  giới hạn phạm vi (P-3).

### 3.4 Q-11 — bỏ ngày thực hiện

Cách gọi thay thế: "the agreed scope of the first release", "the acceptance run of the first release",
"the equal-budget replay", "the completed campaign", "an earlier diagram". Sửa ở Ch.1, Ch.3, Ch.4,
`current-evidence`, `prioritization-methods`, `prioritization-results`, `campaign-results`, `campaign-methods`,
Abstract, Tóm tắt, Introduction. Generator `build_app_assets.py` **bỏ hẳn cột *Date*** của bảng test đã chạy và
macro `\nAppPgDate`. Thư mục hình `assets/diagrams/campaign-2026-11-06` → `assets/diagrams/campaign`.

### 3.5 Q-12 — bỏ dẫn mã nguồn, phiên làm việc, mã hồ sơ

| Nội dung | Thay bằng |
| --- | --- |
| `(L1)`…`(L10)` trong văn xuôi (8 chỗ) | Bỏ hẳn ở chỗ câu văn đã nói rõ giới hạn; còn lại trỏ "the first entry of Table~…". Bảng giới hạn đổi cột `ID` L1–L10 → số **1–10**, caption *Recorded limitations that qualify the transfer claim* |
| `cnn2w1` | "its two-layer single-window variant" |
| Kaggle (16 chỗ), Windows, "Windows Subsystem for Linux" | "hosted GPU" / "hosted-GPU campaign", "local GPU" / "local-GPU campaign", "the development host"; cột *Origin* của bảng 88 recipe in **Hosted GPU / Local GPU** (khoá trong tệp kết quả không đổi) |
| `run-local.cmd`, `pause-local.cmd`, `status-local.cmd`, `analyze-local-output.py`, `audit.py`, "session", "PowerShell", mốc 633 job | §Phụ lục A viết lại ở mức khái niệm (D-R3) |
| `pytest tests/test_lora.py` trong bảng test | "parity suite" |
| "no serving decision record or supervisor approval exists" | "selecting the adapted model in a local installation is a configuration choice" |

### 3.6 Bố cục

- `fig-transfer-contrasts.pdf` dùng `width=0.98\textwidth`: nhãn "LoRA-D minus frozen-D" từng vượt lề phải 4,8 pt.
- Bảng 3.1 (longtable của §Research Progress) lệch lề trái **1,5 pt** — để lại cho RS-4 vì mục này sẽ viết lại.

## 4. Kết quả kiểm

| Kiểm | Kết quả |
| --- | --- |
| `make -C report all` | exit 0 |
| `make -C report check` | PASS — **169 trang** cả hai bản, A4, phông nhúng, smoke 9 trang |
| `scripts/check_float_references.py` | PASS — 41 hình, 64 bảng, khớp cả hai bản |
| `scripts/check_layout.py` | **0 chặn**; 2 cảnh báo lề (Bảng 3.1, 1,5 pt, cả hai bản) và 26 cảnh báo khoảng trống |
| `scripts/check_submission_text.py` | **230 → 61 chỗ chặn** trên nguồn; 46 ngoại lệ đã duyệt |
| Số liệu | Mọi macro sinh lại cho kết quả **y nguyên**; chỉ nhãn và cột thay đổi (xem §5) |

### 4.1 Khoảng trống > 1/3 vùng chữ — đã phân loại

26 cảnh báo (13 trang × 2 bản), tất cả **có chủ đích**: trang Acknowledgements và Commitment (biểu mẫu một trang),
trang cuối mục lục / danh mục hình / danh mục bảng / bảng thuật ngữ, trang cuối Part 1, Ch.2, Ch.3, Ch.4, Part 3 và
danh mục tài liệu (mỗi chương sau đó bắt đầu bằng `\clearpage` theo mẫu Khoa), và trang Hình A.6 ở Phụ lục A.
Hai trang 98% trắng của lần dựng trước (dòng *Keywords* tràn) đã hết.

## 5. Tính toàn vẹn số liệu

- `campaign-numbers.tex` và 12 bảng campaign: **giá trị không đổi**; chỉ dòng hash nguồn đổi. Nguyên nhân: tệp
  `research/output-review-2026-11-06/results.json` đã được commit lại (`1dd827a`) sau lần sinh asset trước, nên
  hash ghi trong asset cũ (`ad5ba4a4…`) đã lạc hậu. Hash mới `ed3e928c…` khớp đúng tệp đang có trong repo. Đợt này
  **sửa được một sai lệch truy vết**, không đổi con số nào.
- `fig-transfer-contrasts.pdf`, `fig-transfer-strata.pdf`: lần sinh lại đầu tiên dùng phông thay thế vì
  matplotlib trên WSL không thấy Times New Roman → đã **phục hồi hai tệp từ git** và cài phông vào
  `~/.local/share/fonts` (không cần quyền root) để lần sinh sau giữ đúng phông (Q-4).
- `app-numbers.tex`: bỏ `\nAppPgDate` (không dùng trong thân bài). Các macro còn lại không đổi.

## 6. Còn lại (không làm trong đợt này)

| # | Việc | Vì sao |
| --- | --- | --- |
| RS-4, RS-5 | Xếp Ch.4A theo câu hỏi; rút §*Research Progress and Data Evolution* thành *Design Rationale*; bỏ mã G2/P0/P1/P3/R0/R6 (37 chỗ) và 9 mốc ngày trong Bảng 3.1 | Chờ Trọng chọn phương án câu hỏi nghiên cứu |
| Hình A.6 | `campaign-lineage.pdf` còn in "Kaggle" và "Still required" bên trong ảnh | Là hình drawio cuối cùng còn sót; cần vẽ lại bằng TikZ (`drawio` chưa cài) |
| Bảng 3.1 | Lệch lề trái 1,5 pt | Mục này sẽ viết lại ở RS-4 |
| P-1 | 4 placeholder: ngày bảo vệ + ba thành viên hội đồng | Chờ D-2 |
| P-6 | Đối chiếu `guideline-thesis/` về biểu mẫu cần ký trước khi nộp | Chờ Trọng |
| P-8, §6.1–6.7 | Use case/actor, kiến trúc, CDM/LDM/PDM, số test hệ thống, ảnh mới | Chờ hoàn thành hệ thống (P-7) |
| RS-9, 8.2, 8.3 | Đọc toàn văn, rà bố cục cuối, biên bản cuối + hash | Sau RS-4/RS-5 |

## 7. Hash bản dựng

```text
SHA-256 build/content/content.pdf
  2ad9f464f2f933edcebcc520ce3a87198fbd7f51d239f7f94d6fa0d67be496b2
SHA-256 build/content-twoside/content.pdf
  5e883aaa20f334ae108697b4641ac38d7f366f1d4d0e4e57157eb5cf151a4abf

169 trang mỗi bản (trước đợt này 168 trang; bỏ 1 trang progress status, phần
Contributions và Future Work dài hơn, Abstract/Tóm tắt gọn lại còn một trang mỗi bản).
41 hình, 64 bảng. 308 macro số liệu dùng trong thân bài trước và sau đợt này: giống nhau
hoàn toàn (không macro nào mất, không macro nào thêm) — đối chiếu với HEAD bằng git.
```

Bản dựng này là bản kiểm hình thức của đợt rà soát 1; **không** phải bản nộp và **không** phải nghiệm thu nghiên cứu.
