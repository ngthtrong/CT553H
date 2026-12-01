# Kế hoạch cho Sonnet 5.5 — sửa nhóm A và B của bản rà 30/11/2026

Lập ngày **30/11/2026** theo yêu cầu của Trọng. Nguồn: [thesis-review-2026-11-30.md](thesis-review-2026-11-30.md)
(các mục A-1…A-10, B-1…B-11), [tip-report.md](../tip-report.md), [plan-report.md](../plan-report.md) §0.

## Cách dùng

Không chạy toàn bộ việc trong một phiên. Theo tip-report §4.1, ngữ cảnh đầy làm agent quên quy tắc, nên việc được
chia thành **7 phiên** (P1–P4, P5a, P5b, P6). Mỗi phiên là một phiên Sonnet 5.5 mới, làm trong `/home/ngthtrong/CT553H`. Dán **khối chung
(§1)** rồi **đúng một khối phiên (§3)**.

| Phiên | Nội dung | Mục rà | Cần Trọng trước khi chạy | Ước lượng |
| --- | --- | --- | --- | --- |
| P1 | Nền: bảng thuật ngữ, ảnh chụp macro, sửa cơ học | A-1, A-7, A-8, A-10, B-5, B-6, B-8, B-9, B-10 | Không | 0,5–1 ngày |
| P2 | Cấu trúc Ch.4 và ranh giới Ch.3/Ch.4 | B-1, B-2, B-4 | QĐ-1 | 0,5 ngày |
| P3 | Viết lại Discussion và Findings theo brief | A-2, A-3 | QĐ-2 (duyệt brief §2) | 1 ngày |
| P4 | Trích dẫn từ DOI và Related Work | A-4 | QĐ-3 | 0,5–1 ngày |
| P5a | Thu gọn phụ lục A/B, trình bày lại bảng phụ lục B, gọn đặc tả UC-14…19 trong Ch.1 | B-3, chỉ đạo 30/11 (QĐ-7, QĐ-8) | Không (đã chốt) | 1 ngày |
| P5b | Ảnh, kiểm thử, hiệu năng, bố cục | A-5, A-6, A-9, B-7, B-11 | Không (đã chốt QĐ-4…QĐ-6) | 1 ngày |
| P6 | Rà độc lập và biên bản cuối | toàn bộ | Không | 0,5 ngày |

Thứ tự bắt buộc là P1 → P2 → P3. P4 và P5a làm sau P2; P5b làm sau P5a (P5a quyết định ảnh nào còn dùng, P5b mới chụp lại). P6 làm cuối. Lý do: P2 đổi số
mục, nên P3 (viết lại các đoạn trỏ tới mục) phải đi sau. P1 tạo bảng thuật ngữ mà mọi phiên sau đều đọc.

## Quyết định cần Trọng chốt

**30/11/2026: Trọng chốt QĐ-1…QĐ-6 theo phương án đề xuất. 30/11e: QĐ-7 đổi (không chuyển UC sang phụ lục) và thêm QĐ-8 (thu gọn phụ lục).** Sonnet làm theo cột cuối, không hỏi lại.

| # | Câu hỏi | Phương án | Phiên | Trọng chốt |
| --- | --- | --- | --- | --- |
| QĐ-1 | Đổi đánh số Ch.4 Part A? (B-1) | **(a) Mỗi RQ thành một mục: 4.2 Experimental Setup, 4.3 RQ1 … 4.8 RQ6, 4.9 Assessment and Discussion; Part B bắt đầu từ 4.10.** (b) Giữ 4.2, chỉ gộp bớt cấp 4 | P2 || **(a) — 30/11** |
| QĐ-2 | Duyệt brief của Discussion, *Knowledge and Skills*, Abstract/Tóm tắt (§2) | **Duyệt như viết**, hoặc sửa trực tiếp trong §2 | P1, P3 || **Duyệt như viết — 30/11** |
| QĐ-3 | Mở rộng Related Work? (A-4) | **(a) Thêm một tiểu mục khoảng 1 trang ở Mở đầu §2.1 (pLM cho hiệu ứng biến thể, DMS/MAVE) kèm trích dẫn công cụ/dữ liệu.** (b) Chỉ thêm trích dẫn cho công cụ/dữ liệu đã dùng, không viết thêm | P4 || **(a) — 30/11** |
| QĐ-4 | Ảnh model card (A-5) | **(a) Cắt ảnh chỉ còn khối tóm tắt trên cùng, che hash/ngày; chú thích ghi trường seed là giá trị registry.** (b) Thay bằng bảng LaTeX dựng từ registry qua generator | P5 || **(a) — 30/11** |
| QĐ-5 | Chụp lại các ảnh giao diện còn dùng sau P5a trên bản sao CSDL (A-6), theo đúng quy trình 30/11c (pg_dump chỉ đọc → project riêng → chụp → gỡ bản sao, xoá dump) | **Đồng ý**; Trọng xác nhận stack thật có thể đọc lúc chạy | P5 || **Đồng ý — 30/11** |
| QĐ-6 | Hiệu năng (B-7) | (a) Đo lại trên bản đóng băng. **(b) Không đo lại; chuyển câu "not repeated" vào *What the Acceptance Does Not Cover* và ghi rõ số đo thuộc bản đầu** | P5 || **(b) — 30/11** |
| QĐ-7 | Đặc tả UC-14…19 (B-3) | ~~Chuyển sang Phụ lục A §A.5~~ (đã huỷ 30/11e). **Không chuyển sang phụ lục; gộp gọn ngay trong Ch.1** (bước 5a.4) | P5a | **Gộp gọn trong Ch.1 — 30/11e** |
| QĐ-8 | Phụ lục A/B (chỉ đạo của Trọng 30/11e) | **Không dồn nội dung vào phụ lục; chỉ giữ nội dung quan trọng cần thiết; trình bày lại bảng phụ lục B cho gọn để giảm số trang.** Mục tiêu đề xuất: A từ 14 xuống ≤ 8 trang, B từ 16 xuống ≤ 8 trang | P5a | **Đã chốt — 30/11e** |

---

## 1. Khối chung — dán đầu mọi phiên

```text
Bạn là Sonnet 5.5, sửa luận văn LaTeX trong report/ (CT553H, Nguyễn Thanh Trọng, GVHD TS. Hồ Quang Thái).
Hệ thống system/ đã đóng băng: KHÔNG sửa system/, presentation/, reportTemplate/, research/, data/.
KHÔNG commit/push.

Đọc trước, theo thứ tự:
1. CLAUDE.md, mục "Quy tắc bố cục và đánh số của report/".
2. plan-report.md §0 (Q-1…Q-12).
3. report/thesis-review-2026-11-30.md: mục rà của phiên này (đọc nguyên văn bằng chứng).
4. report/prompt-review-fixes-2026-11-30.md: §1, §2 (brief), §4 (kiểm tra), và khối phiên được giao.
5. report/thesis-terms.md (từ P2 trở đi; P1 tạo tệp này).

Quy tắc:
- Q-1: không gõ số tay. Số mới hoặc định dạng số mới chỉ sửa trong generator report/assets/ch4/*.py rồi chạy lại
  generator. Tên macro không chứa chữ số.
- Q-2: không đổi kết quả, không làm mềm hoặc thổi phồng claim. Giữ nguyên: development_not_gate_closure; LoRA-D tệ
  hơn dự đoán 0 ở stratum PSI ổn định nhất (CI hoàn toàn trên 0); T đã từng được khảo sát, không độc lập; Koren không
  qua cổng; tile-label pre-training không giúp; mười giới hạn của Bảng 4.19. Bản công khai: đã thiết kế, cài đặt,
  kiểm thử trên máy local, CHƯA triển khai.
- Không dùng "demonstrates/proves/significant" thay cho "suggests/supports" khi viết lại.
- Q-11: không ghi ngày thực hiện. Q-12: không tên tệp, script, hash, mã nội bộ (R3, M3, D-4, L1…, FR-…), "session"
  theo nghĩa phiên làm việc. Không viết văn phong tiến độ: now, currently, completed, earlier review, moved from,
  historical (trừ khi nói về dữ liệu lịch sử thật), first look, follow-up.
- Q-7: float [htbp], \label ngay sau \caption, dẫn bằng Figure~\ref/Table~\ref/Section~\ref; không [H], không
  \clearpage hay \vspace âm để che lỗi bố cục.
- Trích dẫn: chỉ dùng key đã có trong report/bibliography/*.bib. Phiên P4 là phiên duy nhất được thêm mục .bib, và
  chỉ từ DOI/arXiv ID đã tra được metadata.
- Phụ lục (QĐ-8): KHÔNG chuyển nội dung mới vào Phụ lục A/B ở bất kỳ phiên nào. Nội dung bị đẩy khỏi thân bài
  thì rút gọn tại chỗ hoặc bỏ, không "cất" vào phụ lục. Chỉ P5a được sửa cấu trúc phụ lục.
- Diff nhỏ: sửa đúng câu cần sửa, không viết lại cả tệp khi chỉ đổi vài câu. Mỗi thay đổi ghi lý do.
- Gặp quyết định về cấu trúc chương, phạm vi claim hay nội dung khoa học mà kế hoạch không nói: hỏi Trọng bằng
  AskUserQuestion, không tự chọn.
- Dùng mcp__ccd_turn__update_plan cho danh sách bước của phiên.

Kết thúc phiên: chạy đủ §4 của tệp kế hoạch, ghi biên bản mới report/report-validation-<YYYY-MM-DD><hậu tố>.{md,json}
(không ghi đè biên bản cũ), cập nhật trạng thái các mục đã làm trong report/thesis-review-2026-11-30.md (thêm cột
hoặc dòng "Đã sửa — <biên bản>"), thêm một dòng vào plan-report.md §12.
```

---

## 2. Brief (tip-report N-3)

Brief là hợp đồng cho phần viết lại. Mỗi đoạn mới phải trả lời đúng luận điểm của brief, dùng đúng bằng chứng liệt kê,
không thêm claim ngoài brief. Trọng sửa trực tiếp ở đây nếu muốn đổi (QĐ-2).

### 2.1 Abstract (A-1, A-8, B-10) — tối đa một trang kể cả dòng Keywords

| Đoạn | Luận điểm | Bằng chứng (macro) | Bỏ |
| --- | --- | --- | --- |
| 1 | Bài toán: dự đoán ΔPSI của thay thế một residue trong degron reporter; đánh giá theo nhóm protein, chọn model lồng, CI bootstrap theo nhóm | — | — |
| 2 | Mở rộng dải WT-PSI khi train giảm lỗi của ridge | `\nVthreeNPeptides`, `\nVthreeNCells`, `\nVthreeNGroups`, `\nVthreeRidgeB`, `\nVthreeRidgeD` | Các tên W5, arm |
| 3 | LoRA hơn đối chứng frozen cùng điều kiện ở cả hai dải train | `\nCampaignLoraB`, `\nCampaignLoraD` | — |
| 4 | Replay cùng ngân sách: LoRA-D thu hồi nhiều đột biến dương hơn ridge và random | `\nPriorityLoraPrecision`, `\nPriorityWfivePrecision`, `\nPriorityRandomPrecision`, `\nPriorityDeltaWfive`, `\nPriorityWfiveCI` | Câu "173 more hits" nếu cần chỗ |
| 5 | Refit cuối chấm một lần trên tập cùng phòng thí nghiệm đã từng khảo sát: thắng hai đối chứng định trước, **nhưng thua dự đoán 0 ở stratum ổn định nhất** | `\nTPeptides`, `\nTLoraMae`, `\nTFrozenMae`, `\nTWfiveMae` | — |
| 6 | Ứng dụng: một câu, bản local + cấu hình công khai đã kiểm thử, chưa triển khai | — | Danh sách tính năng |
| 7 | Phạm vi claim: bằng chứng phát triển, không phải kiểm định độc lập, protein nguyên vẹn, lâm sàng hay lợi ích wet lab | — | — |

Quy ước: lần đầu nhắc ridge viết "a ridge regression with a ±5-residue context"; LoRA-D viết "the LoRA-adapted ESM-2
model trained on the full range (LoRA-D)". Không dùng "W5-D" trong Abstract; dùng "the ridge reference".

### 2.2 Tóm tắt (A-1, A-7, B-10)

Cùng 7 đoạn và cùng thứ tự như 2.1, dịch ý chứ không dịch từng chữ. Thuật ngữ Việt hoá theo
`report/thesis-terms.md` (cột tiếng Việt). Số: xem P1 bước 1.5. Tối đa một trang kể cả dòng Từ khóa.

### 2.3 §4.2.13 Discussion → mục *Assessment and Discussion* (A-2)

Khoảng 2–2,5 trang. Bỏ khung "What the initial measurements support / What the follow-up adds / What remains
unsupported". Cấu trúc mới:

| Khối | Luận điểm | Bằng chứng | Giới hạn phải đi kèm |
| --- | --- | --- | --- |
| Mở | Một đoạn: câu trả lời ngắn cho RQ1–RQ6 đã có ở bảng `tab:question-assessment`; mục này bàn ý nghĩa | `Table~\ref{tab:question-assessment}` | — |
| RQ1 | Độ phủ nhãn quan trọng hơn số cụm; mở rộng dải giúp tổng thể nhưng không đều theo stratum | macro RQ1 hiện có | Chưa tách được vùng WT-PSI khỏi protein |
| RQ2–RQ3 | Biểu diễn/head: ridge là baseline mạnh; trộn vị trí trên ESM frozen có ích nhỏ; encoder lớn hơn không đều tốt hơn; pre-training khác endpoint chỉ giúp thiết kế đã thử | macro RQ2/RQ3 | Đa số là so sánh khám phá |
| RQ4 | Thích nghi LoRA có lợi so với frozen cùng điều kiện, với chi phí tính toán đo được | `\nCampaignLoraB/D`, `\nTLatLora`, `\nTLatRidge` | Ba seed chung một phân hoạch ngoài; full fine-tuning chưa đánh giá |
| RQ5 | Refit chấm một lần: lợi thế giữ ở tập T; similarity không giải thích được lợi thế; đảo chiều ở stratum ổn định nhất chưa có cơ chế | macro transfer | T không độc lập; R/A/S, replicate 1 |
| RQ6 | Hiệu chuẩn cải thiện Brier nhưng còn lệch; replay cho thấy lợi ích xếp hạng hồi cứu | macro calibration/priority | Hồi cứu, không phải năng suất wet lab |
| Đối chiếu tài liệu | Kết quả nằm ở đâu so với Zhang 2023, Degformer, MetaDegron (chỉ key đã có; P4 có thể bổ sung) | key hiện có | Không nói "chưa ai làm" |
| Threats to validity | Gom theo ba quần thể (benchmark 91 peptide / full-PSI / T) và theo loại đe doạ (rò rỉ, nhiều lần xem dữ liệu, so sánh đa bội, nguồn duy nhất) | giữ **toàn bộ** ý của danh sách threats hiện tại | Không bỏ ý nào |

Kiểm: so danh sách ý threats cũ và mới (P3 bước 3.4).

### 2.4 Kết luận §1.1 *Knowledge and Skills* và §1.2 (A-3)

Tiêu đề *Knowledge and Skills* là của mẫu Khoa (`reportTemplate/chapters/conclusion.tex`), **giữ tiêu đề**.

- §1.1, khoảng 1–1,3 trang. Đoạn 1: kiến thức thu được, theo RQ1–RQ6, mỗi RQ 2–3 câu, tối đa một số then chốt mỗi
  RQ (số chi tiết để ở Ch.4). Đoạn 2: kỹ năng (dựng nhãn có truy vết, đánh giá theo nhóm và bootstrap, thiết kế đối
  chứng ghép cặp, kỹ nghệ phần mềm có kiểm thử truy cập). Không kể theo thời gian ("initial", "then", "extension").
- §1.2: mở bằng ứng dụng hiện tại (hai cấu hình), không mở bằng "calibrated restricted-domain ridge baseline". Giữ
  các số test qua macro, giữ câu "acceptance of the software is not acceptance of the science".

---

## 3. Khối từng phiên

### P1 — Nền và sửa cơ học

Mục: A-1, A-7, A-8, A-10, B-5, B-6, B-8, B-9, B-10.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 1.1 | Ảnh chụp trước khi sửa | Script chỉ đọc `report/scripts/snapshot_report_state.py` (thư viện chuẩn): ghi ra JSON (a) tập macro `\n…` được dùng trong mỗi tệp `chapters/`, `appendices/`, `frontmatter/`; (b) tập `\label`; (c) tập key `\cite`; (d) số hình/bảng từ `build/content/content.{lof,lot}`. Lưu `report/state-before-review-fixes.json`. Mọi phiên sau so với tệp này | Tệp tồn tại; script có `--compare <json>` in macro/label/cite biến mất hoặc mới |
| 1.2 | Bảng thuật ngữ dùng chung | Tạo `report/thesis-terms.md` (tip-report §4.2): cột *Thuật ngữ chuẩn (EN)*, *Biến thể cấm*, *Tiếng Việt*, *Định nghĩa một câu*, *Có trong glossary PDF?*. Tối thiểu: ESM-2 (cấm "ESM2"; checkpoint viết **ESM-2 35M**, **ESM-2 650M**…; tên model trong registry như `esm2-35m-lora-d-…` chỉ xuất hiện trong ảnh), ridge (chữ thường giữa câu), LoRA-D, frozen-D, W5-D, arm B/D, W/T, tile/window, prioritisation (chính tả Anh), two-tier domain gate (thay "R3 gate"), development set, held-out source, seed, fold, recipe. Thêm bảng claim được phép: 8–10 câu claim chuẩn và câu giới hạn đi kèm, lấy từ Abstract hiện tại và Bảng 4.19 | Tệp có ≥ 20 thuật ngữ, ≥ 8 claim |
| 1.3 | Glossary PDF (A-8) | Thêm W5-D, LoRA-D vào bảng thuật ngữ của luận văn (tìm tệp chứa "Two-tier domain gate" trong `frontmatter/`). Thay "ridge M3" bằng tên mô tả (ví dụ "the restricted-benchmark ridge") ở `rq1-coverage.tex:18`, `rq6-reliability.tex:12`, `rq2-representation.tex:65`, `b-supplementary-materials.tex:30,38,166`. Không đổi `\label` | `grep -n "M3" chapters appendices` không còn trong văn bản in; nhãn giữ nguyên |
| 1.4 | "R3 gate" (B-5) | Văn xuôi và glossary đổi thành "two-tier domain gate". Bảng cổng Koren giữ R1/R2/R3 nếu là tiêu chí trong bảng, hoặc đổi thành C1/C2/C3 nếu Trọng không phản đối (hỏi) | `pdftotext` không còn "R3 gate" |
| 1.5 | Định dạng số (B-6, A-7) | Trong generator: (a) phân cách nghìn **một kiểu: `\,`** cho mọi số nguyên ≥ 1000 (`build_prioritization_assets.py`, `build_transfer_assets.py`, `build_campaign_assets.py`, `build_app_assets.py`; mẫu đã có ở `build_ch4_assets.py:107`); (b) MAE và hiệu MAE thống nhất **4 chữ số thập phân** (`numbers.tex` đang có 0.43358, 0.38435 — sửa nơi sinh, kiểm cả `tab-v3-results.tex`); (c) kỳ vọng hit của random làm tròn 1 chữ số; (d) số âm xuất `$-$`. Không đổi giá trị, chỉ định dạng. Tóm tắt: chọn **giữ dấu chấm thập phân** cho mọi số trong Tóm tắt (vì macro dùng chung) và sửa "97,5\%" thành "97.5\%"; ghi quy ước này một lần trong biên bản. Nếu Trọng muốn dấu phẩy: bật `siunitx` và bọc macro bằng `\num[output-decimal-marker={,}]{…}` chỉ trong `abstract-vi.tex` (hỏi trước) | Chạy lại mọi generator; `--compare` không mất macro; so giá trị số trước/sau chỉ khác định dạng |
| 1.6 | Văn phong tiến độ (A-10) | Sửa các vị trí trong A-10 và mọi chỗ grep được: `grep -rniE "\bnow\b|completed|earlier review|moved from|currently|\bcurrent (full|campaign|evidence|population)" report/chapters report/appendices`. Đổi tiêu đề §4.2.7.1 thành "Matched Frozen–LoRA Evaluation". Tiêu đề B.2 "Controls Moved from the Results Chapter" để P5a bỏ; P1 không đổi cấu trúc phụ lục. "historical": giữ khi chỉ benchmark hạn chế thật sự cũ hơn, nhưng đổi thành "restricted-benchmark" khi được. Thêm các từ khoá trên vào `check_submission_text.py` ở mức **cảnh báo** kèm ngoại lệ hợp lý | RS-1 vẫn 0 chặn; các cụm trong A-10 không còn |
| 1.7 | Câu mơ hồ (B-8) | "national novelty" → "The thesis does not claim to be the first study of this problem"; "by a recorded serving decision" (4 chỗ) → "because the author configured the local installation to serve it"; "inspected software implementation" → "a public software repository, not a peer-reviewed article"; câu "LoRA–Frozen contrast… LoRA–Ridge comparison" viết lại bằng lời | Không còn các cụm này |
| 1.8 | Thuật ngữ (B-9) | Áp `thesis-terms.md` lên toàn văn (kể cả chú thích hình/bảng và generator): ESM2→dạng chuẩn, Ridge→ridge giữa câu, prioritiz→prioritis trong văn bản in | Script grep biến thể cấm trả về 0 trên văn bản PDF |
| 1.9 | Abstract và Tóm tắt (A-1, B-10) | Viết lại theo brief §2.1, §2.2 | Mỗi bản đúng **một trang** (kiểm `pdftotext -f -l` trang sau không có chữ của abstract); hai bản cùng 7 ý |

### P2 — Cấu trúc Ch.4 (cần QĐ-1)

Mục: B-1, B-2, B-4.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 2.1 | Nâng cấp mục | Theo QĐ-1 (a): trong `chapters/04-testing-evaluation.tex` và `chapters/sections/{evaluation-setup,rq1-coverage,…,rq6-reliability}.tex`, `\subsection` của RQ → `\section`, `\subsubsection` → `\subsection`. Gộp *Assessment of the Research Questions*, *What the Results Do Not Cover*, *Discussion* dưới một mục 4.9 (P3 viết lại nội dung). *Reproducibility* thành tiểu mục cuối của 4.9 hoặc của 4.2. Dấu `\part`-like "Part A/Part B" giữ nguyên cách hiện tại | Mục lục không còn cấp 4 trong Ch.4; mọi `\label` giữ nguyên; `check_float_references.py` PASS |
| 2.2 | Tham chiếu cứng | Tìm số mục gõ tay trong văn xuôi ("Section 4.2.", "Sections 4.2.3–4.2.7.1") ở Mở đầu §Contributions, Ch.1, Ch.3, Kết luận; thay bằng `Section~\ref{…}` | `grep -rn "4\.2\.[0-9]" report/chapters` = 0 ngoài comment |
| 2.3 | Nhãn quần thể (B-2) | Đầu mỗi mục RQ thêm một câu cố định: "Population: …" chỉ rõ benchmark 91 peptide / full-PSI development / held-out source cho từng tiểu mục, hoặc thêm cột *Population* vào `tab:question-assessment`. Tiểu mục dùng benchmark hạn chế đặt cùng một khối, đi trước khối full-PSI | Mỗi tiểu mục RQ1/RQ2 ghi rõ quần thể |
| 2.4 | Số kết quả ở Ch.3A (B-4) | `design-rationale.tex:92-94` và mọi số kết quả khác trong Part A Ch.3: chuyển sang tiểu mục RQ tương ứng của Ch.4 (nếu chưa có ở đó) và để Ch.3 chỉ còn lý do + `Section~\ref` | Ch.3 Part A không còn khoảng tin cậy/MAE cụ thể, trừ thông số thiết kế (rank, alpha, seed) |

### P3 — Viết lại Discussion và Findings (cần QĐ-2)

Mục: A-2, A-3.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 3.1 | Liệt kê ý cũ | Trước khi sửa, xuất danh sách đánh số mọi ý của Discussion và threats hiện tại (`chapters/04-testing-evaluation.tex` từ dòng ~150) và của Kết luận §1 vào biên bản | Danh sách có trong biên bản |
| 3.2 | Discussion | Viết theo brief §2.3; chỉ dùng macro, `\ref` và key đã có | Không còn "initial", "follow-up", "M3"; dài 2–2,5 trang |
| 3.3 | Kết luận §1.1, §1.2 | Viết theo brief §2.4 | Giữ tiêu đề mẫu Khoa; §1.1 ≤ 1,3 trang |
| 3.4 | Đối chiếu ý | Ánh xạ từng ý cũ (3.1) sang vị trí mới hoặc ghi lý do bỏ. **Không được bỏ** ý nào thuộc kết quả âm hoặc giới hạn | Bảng ánh xạ trong biên bản; 0 giới hạn bị mất |
| 3.5 | Kiểm claim | Đọc lại từng câu claim mới so với bảng claim trong `thesis-terms.md`; đánh dấu câu vượt bảng | 0 câu vượt |

### P4 — Trích dẫn (cần QĐ-3)

Mục: A-4.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 4.1 | Danh sách cần trích | Ứng viên: ESM-1b (Rives 2021), ESM-1v (Meier 2021), ESM C (EvolutionaryScale; kiểm có bài/preprint, nếu chỉ có blog thì trích `@misc` có URL và ngày truy cập), ProtT5 (Elnaggar 2022), Ankh (Elnaggar 2023), ClinVar (Landrum 2018 hoặc bản mới), UniProt (UniProt Consortium, bản tương ứng release dùng), AlphaFold DB (Varadi 2022/2024), MaveDB (Esposito 2019 hoặc Rubin 2025), DOME (Walsh 2021), ECE (Guo 2017 hoặc Naeini 2015), Brier (1950), PyTorch (Paszke 2019), scikit-learn (Pedregosa 2011). Nếu QĐ-3 (a): ProteinGym (Notin 2023) và vài bài DMS/VEP | Danh sách ghi trong biên bản |
| 4.2 | Lấy metadata | **Chỉ** qua tra cứu xác định theo DOI (`https://api.crossref.org/works/<DOI>` hoặc `https://doi.org/<DOI>` với `Accept: application/x-bibtex`) hoặc arXiv ID. Chỉ gửi DOI/ID, không gửi nội dung luận văn. Không viết mục `.bib` từ trí nhớ. DOI không tra được thì bỏ và ghi lại | Mỗi mục mới có DOI hoặc arXiv ID đã tra, ghi trong biên bản |
| 4.3 | Gắn trích dẫn | Lần nhắc đầu mỗi công cụ/model/nguồn (Ch.2, Ch.3 §Data Sources, `campaign-methods.tex:37`, bảng nguồn dữ liệu) | Mỗi mục `.bib` mới được trích ít nhất một lần |
| 4.4 | Related Work (nếu QĐ-3 a) | Một tiểu mục khoảng 1 trang ở Mở đầu §2.1, chỉ nêu điều bài được trích thực sự nói (đọc abstract của bài qua DOI). Không nói "chưa ai làm" | Mỗi câu về tài liệu có trích dẫn |
| 4.5 | Kiểm | Biber không cảnh báo; danh mục tham khảo dựng đúng kiểu hiện tại | Build PASS |

### P5a — Thu gọn phụ lục và đặc tả UC (QĐ-7, QĐ-8 — đã chốt)

Mục: B-3 và chỉ đạo của Trọng ngày 30/11e: **không dồn nội dung vào phụ lục A và B, chỉ giữ nội dung quan trọng cần
thiết; trình bày lại bảng ở phụ lục B để tránh tốn chỗ và đội số trang.** Hiện trạng: Phụ lục A tr. 146–159
(14 trang, 7 hình mỗi hình hai ảnh), Phụ lục B tr. 160–175 (16 trang, khoảng 20 bảng, bảng 88 cấu hình dài khoảng
5 trang). Mục tiêu: **A ≤ 8 trang, B ≤ 8 trang**; nếu không đạt thì ghi lý do từng phần còn lại.

**Tiêu chí giữ** (một mục phải đạt ít nhất một tiêu chí):

1. Phụ lục A: cần để cài đặt hoặc dùng các tính năng chính.
2. Phụ lục B: là bằng chứng mà một claim hoặc một giới hạn ở thân bài dựa vào, và bằng chứng đó không có ở thân bài.
3. Mẫu Khoa yêu cầu.

Không đạt tiêu chí nào thì bỏ, hoặc thay bằng một câu ở chỗ thân bài đang dẫn tới nó. **Không chuyển nội dung bị bỏ
lên thân bài thành bảng mới.** Bỏ một bảng là bỏ dòng `\input`; **giữ generator và tệp `tab-*.tex`** để truy vết.
Kết quả âm và giới hạn không được biến mất: nếu bảng chứa kết quả âm bị bỏ, câu kết luận của nó phải còn ở Ch.4.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 5a.1 | Kiểm kê giữ / gộp / bỏ | Lập bảng cho mọi mục, hình, bảng của hai phụ lục: số trang chiếm, có được thân bài `\ref` tới không (`grep -rn "ref{<label>}" report/chapters`), tiêu chí giữ, đề xuất. Mặc định đề xuất ở bảng dưới. **Chỉ hỏi Trọng (AskUserQuestion, gom một lần)** với mục chứa kết quả mà thân bài dẫn tới khi đề xuất là bỏ; mục vận hành và mục không được dẫn thì làm theo đề xuất | Bảng kiểm kê trong biên bản |
| 5a.2 | Thu gọn Phụ lục A | A.1: yêu cầu phần cứng/phần mềm gộp thành một bảng nhỏ. A.2: giữ lệnh cài đặt (ngoại lệ D-R3), bỏ giải thích trùng với Ch.3; *Public Configuration* còn một đoạn. A.3 *User Guide*: từ 7 hình × 2 ảnh xuống **tối đa 4 hình, mỗi hình một ảnh**, theo luồng chính (tạo dự án và chọn protein/tile → ma trận và footprint → job cả protein → nhập và so sánh dữ liệu). Không lặp ảnh đã có ở Ch.3 (05, 06, 08, 12); ảnh tài khoản 14–16 bỏ (Ch.3 §Accounts đã có sơ đồ), hoặc giữ một nếu một UC tài khoản không còn hình nào khác. Các bước dùng viết thành danh sách đánh số ngắn. A.4: giữ hai đoạn khái niệm; tiểu mục *Campaign Recovery and Execution Environment* rút còn một đoạn, giữ `\label{sec:campaign-methods}` trên đoạn đó, bỏ hình nếu thân bài không dẫn tới | A ≤ 8 trang; mọi `\ref` tới A vẫn giải được |
| 5a.3 | Thu gọn và trình bày lại Phụ lục B | Theo bảng mặc định dưới và quy tắc trình bày dưới. Sửa trong generator (Q-1), không sửa tay `tab-*.tex` | B ≤ 8 trang; `check_float_references.py` PASS |
| 5a.4 | Đặc tả UC-14…19 gọn trong Ch.1 (QĐ-7) | **Không chuyển sang phụ lục.** Thay 6 bảng `usecasespec` đầy đủ (khoảng 4 trang) bằng **một bảng gộp** *Use cases of the public configuration*: cột UC, actor chính, mục tiêu (một câu), luồng chính (≤ 4 bước), ngoại lệ chính (một dòng), kết quả. Các nhãn `tab:uc-…` của 6 bảng hiện không được `\ref` ở đâu (đã kiểm 30/11), nên gộp an toàn; vẫn grep lại trước khi xoá nhãn. Giữ §*Access Model* và bảng quyền. Không đổi nội dung yêu cầu | 6 UC ≤ 2 trang; nội dung từng UC còn đủ actor, mục tiêu, ngoại lệ |
| 5a.5 | Kiểm | §4 đầy đủ; `--compare`: macro chỉ được mất khi bảng chứa nó bị bỏ theo 5a.1, ghi danh sách | Số trang toàn văn giảm, ghi trước/sau |

**Mặc định đề xuất cho Phụ lục B** (Sonnet kiểm lại số trang và tham chiếu ở 5a.1):

| Mục hiện tại | Bảng | Thân bài dẫn tới? | Đề xuất |
| --- | --- | --- | --- |
| B.1 Source Code and Data Availability | — | — | Giữ, rút còn một đoạn |
| B.2 Controls Moved from the Results Chapter | — | — | Bỏ tiêu đề (chỉ là đoạn dẫn); nội dung con xếp thẳng dưới phụ lục |
| B.3 Clustering Granularity | `tab-recluster` | mục có | Giữ, bảng gọn |
| B.4 Pre-Training on Tile Labels | `tab-p3-verdict`, `tab-p3-auroc` | mục có | **Gộp thành một bảng** (kết quả âm, phải giữ) |
| B.5 Scope Comparison with MetaDegron | `tab-metadegron` | không | Giữ một bảng gọn nếu nó là bằng chứng cho câu "không trùng phạm vi" ở Mở đầu/Related Work; nếu P4 đã viết đủ ý đó ở Related Work thì bỏ bảng, giữ một câu |
| B.6 Additional Tables | `tab-campaign-all` (longtable 88 cấu hình) | có | Giữ (đủ 88 cấu hình OOF là yêu cầu từ 06/11) nhưng nén: bỏ cột suy ra được từ cột khác, mã hoá tên cấu hình bằng chú giải một dòng, gộp cột seed/encoder nếu trùng; mục tiêu ≤ 2,5 trang |
| B.6 | `tab-newgroup` + `tab-partc-robust` | có | Gộp hoặc đặt cạnh nhau |
| B.6 | `tab-progress-effect-errors` + `tab-progress-largest-errors` | có | Gộp hoặc đặt cạnh nhau; xem có nên bỏ bảng ba lỗi lớn nhất (đã ghi "selected after inspection") |
| B.7 Seed Stability and Inner Selection | `tab-campaign-seeds`, `-epochs`, `-nested` | có | Gộp seeds + epochs thành một; nested giữ nếu thân bài dùng số của nó |
| B.8 Prioritisation Sensitivity | `tab-priority-seeds`, `-budgets`, `-recall-budget`, `-strata` | có | 4 bảng → 2 (seeds + strata; budgets + recall) |
| B.9 Execution Cost and Output Inventory | `tab-campaign-timing`, `-inventory` | timing có, inventory không | **Bỏ inventory** (vận hành, không được dẫn). Timing: bỏ nếu Ch.4 §chi phí tính toán đã có số tương ứng, thay `\ref` bằng ref tới Ch.4; nếu không, giữ một bảng gọn. Cả mục B.9 có thể biến mất |

**Quy tắc trình bày bảng phụ lục B** (áp cho mọi bảng còn lại):

- Bảng chỉ có cột số dùng `tabular` (hoặc `tabular*`) **độ rộng tự nhiên**, căn giữa; không kéo `tabularx` ra hết
  `\textwidth` khi không có cột chữ dài. Hiện mọi bảng B đều là `tabularx{\textwidth}`.
- Hai bảng hẹp cùng chủ đề đặt **cạnh nhau** bằng hai `minipage` trong một môi trường `table`, mỗi bảng giữ
  `\caption` và `\label` riêng (đánh số không đổi kiểu).
- Bảng cùng cấu trúc **gộp** thành một, phân nhóm bằng `\cmidrule` hoặc dòng tiêu đề nhóm; chú thích gộp.
- Chú thích đầy đủ tối đa 3 dòng; giải thích dài hơn chuyển thành một câu văn ngay trước bảng. Tên ngắn trong
  `\caption[...]` vẫn khớp đầu chú thích (Q-7).
- Giữ kiểu `booktabs` hiện tại, không đường dọc. Cỡ chữ bảng thống nhất với bảng số liệu dày ở Ch.4 (`\small` đã
  được dùng ở đó); **không nhỏ hơn `\small`**, không giảm cỡ chữ thân bài, không đổi lề.
- Tiêu đề cột ngắn (đơn vị ghi một lần trong tiêu đề hoặc chú thích); số theo quy ước của P1 bước 1.5.
- Để nhiều bảng chung một trang bằng vị trí trong nguồn và kích thước; không `[H]`, không `\clearpage`.
- Mỗi bảng sau khi đổi: xem ảnh render ở cỡ đọc được, cả bản một mặt và hai mặt.


### P5b — Ảnh, kiểm thử, hiệu năng, bố cục (QĐ-4…QĐ-6 đã chốt; làm sau P5a)

Mục: A-5, A-6, A-9, B-7, B-11. **Không sửa `system/`**; chụp ảnh chỉ trên bản sao CSDL theo QĐ-5.

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 5.1 | Chụp lại ảnh (A-6) | Theo quy trình 30/11c ghi ở `report/report-validation-2026-11-30.md` và plan-report §12 dòng 30/11c: pg_dump chỉ đọc → project riêng → `system/app/frontend/e2e/screenshots.spec.ts` → gỡ bản sao, xoá dump. Chụp lại **chỉ những ảnh còn được dùng sau P5a** (Ch.3 và tối đa 4 ảnh Phụ lục A), ở cùng phiên bản UI, cùng ngôn ngữ (EN), cùng theme. Nếu ảnh có cột ngày thực hiện hoặc hash dài, cắt vùng đó hoặc dùng viewport hẹp hơn; không chỉnh sửa nội dung ảnh | Mọi ảnh còn dùng cùng phiên bản; ảnh không còn dùng không chụp lại; không ảnh nào hiện model `m3-ext4.0…` trừ khi chú thích nói rõ; kiểm bằng mắt từng ảnh |
| 5.2 | Model card (A-5) | Theo QĐ-4. (a): ảnh chỉ khối tóm tắt (tên model, what it predicts, domain, evidence); không ngày, không hash; chú thích ghi "the registry lists the training seeds as not recorded; the ensemble uses three seeds (Section~\ref{…})" nếu trường đó còn hiện. (b): generator đọc registry JSON → bảng LaTeX DOME bốn cột | Chữ trong hình đọc được ở cỡ in (≥ ~8 pt khi xem trang ở 100%) |
| 5.3 | Truy vết UC → test (A-9) | Thêm bảng *Traceability from use cases to tests* (UC-01…19 → nhóm ca/bộ test → kết quả), dựng bằng `build_app_assets.py` từ `system/app/acceptance-system-2026-11-30b.json` và `system/test-plan.md` (chỉ đọc). Thêm dòng TC-12 *LoRA-D parity* vào Bảng 4.28 từ macro sẵn có `\nAppLoraParityTests`, `\nAppLoraParityCuda` (nguồn trong `app-numbers.tex`). Viết lại §4.5.1 để S1–S4 nói về ứng dụng, không về "retained CLI verification report". Gộp §4.5–§4.6 nếu chỉ còn một đoạn. Bảng truy vết đặt ở Ch.4 (không đưa vào phụ lục), gọn trong khoảng một trang | Mỗi UC có ít nhất một dòng; không số gõ tay |
| 5.4 | Hiệu năng (B-7) | Theo QĐ-6 (b): chuyển câu "not repeated for the later application" vào §*What the Acceptance Does Not Cover*, ghi rõ số đo thời gian phản hồi/tài nguyên thuộc bản đầu với model ridge. Nếu (a): dừng và hỏi Trọng cách đo (cần chạy stack) | Câu nằm đúng chỗ; không claim hiệu năng cho bản đóng băng |
| 5.5 | Khoảng trống (B-11) | Trang có cảnh báo của `check_layout.py` sau P5a: Ch.3 §3.3.2 (Hình 3.5 bị đẩy), trang ảnh model card, phụ lục. Sửa bằng vị trí float trong nguồn và kích thước, theo CLAUDE.md. Khoảng trống còn lại > 1/3 trang ghi lý do | `check_layout.py` 0 chặn; số cảnh báo giảm hoặc có lý do từng trang |

### P6 — Rà độc lập và biên bản cuối

| Bước | Việc | Chi tiết | Nghiệm thu |
| --- | --- | --- | --- |
| 6.1 | Kiểm xác định | Toàn bộ §4 trên cả hai bản | PASS |
| 6.2 | Rà độc lập theo vai (tip-report N-6, §6) | Trọng yêu cầu dùng agent: mở **bốn agent mới** (Agent tool, không mang ngữ cảnh viết), mỗi agent một vai: *hội đồng* (claim vượt bằng chứng, mâu thuẫn giữa chương), *người ngoài ngành* (Ch.2 có đủ để hiểu Ch.3/4, thuật ngữ chưa định nghĩa), *biên tập* (ngôn ngữ, thuật ngữ so với `thesis-terms.md`, câu lặp, văn phong tiến độ), *Khoa* (mẫu, đánh số, danh mục, trang ký, phụ lục chỉ chứa nội dung cần thiết theo QĐ-8). Dùng prompt mẫu tip-report §6, đầu vào là `report/build/content/content.pdf`. Agent chỉ báo lỗi kèm trang và trích nguyên văn, không sửa | Bốn danh sách phát hiện trong biên bản |
| 6.3 | Xử lý phát hiện | Sửa phát hiện chặn/nên sửa nằm trong phạm vi A/B; phát hiện ngoài phạm vi ghi vào biên bản cho Trọng | Mỗi phát hiện có trạng thái: sửa / bỏ kèm lý do / chờ Trọng |
| 6.4 | Biên bản cuối | `report/report-validation-<ngày>-review.{md,json}`: phạm vi, mục A/B đã đóng, kết quả §4, `--compare` với `state-before-review-fixes.json`, SHA-256 ba PDF, số trang/hình/bảng. Ghi rõ đây là kiểm hình thức, không phải nghiệm thu nghiên cứu | Tệp tồn tại; plan-report §12 có dòng mới |

---

## 4. Kiểm tra cuối mỗi phiên (Q-8, tip-report §5)

```bash
make -C report all
make -C report check
python3 report/scripts/check_float_references.py
python3 report/scripts/check_layout.py
python3 report/scripts/check_submission_text.py --pdf
python3 report/scripts/snapshot_report_state.py --compare report/state-before-review-fixes.json
```

Thêm:

- `chktex` trên các tệp đã sửa: không có cảnh báo **mới** so với trước phiên.
- Mọi macro biến mất trong `--compare` phải có lý do ghi trong biên bản (một macro mất có thể là một kết quả bị xoá).
- Grep các câu giới hạn bắt buộc vẫn có trong PDF: stratum ổn định nhất / zero predictor, "not independent" hoặc tương
  đương cho T, Koren không qua cổng, "not deployed".
- Xem ảnh render (`pdftoppm -r 80`) mọi trang đã đổi và trang liền trước/sau, ở cả bản một mặt và hai mặt.
- Abstract và Tóm tắt mỗi bản đúng một trang.

## 5. Dừng và hỏi Trọng khi

- Generator báo lỗi đọc dữ liệu, hoặc một giá trị số đổi sau khi chạy lại generator.
- Một sửa đổi làm mất macro, label hay giới hạn mà không có chỗ thay thế rõ ràng.
- Cần chạy stack ứng dụng ngoài quy trình QĐ-5, hoặc cần sửa `system/`.
- Một DOI không tra được cho nguồn quan trọng (ClinVar, UniProt, ProtT5, Ankh).
- Bố cục chỉ sửa được bằng `[H]`, `\clearpage` hay giảm cỡ chữ.
