# Rà soát bản dựng 30/11/2026 — danh sách điểm cần chỉnh sửa

Lập ngày **30/11/2026** theo yêu cầu của Trọng, dựa trên [tip-report.md](../tip-report.md),
[plan-report.md](../plan-report.md) và `report/build/content/content.pdf` (200 trang, 47 hình, 73 bảng, dựng
30/11 12:09). Chỉ đọc và kiểm tra, **không sửa nguồn LaTeX**.

**Cách làm (theo tip-report §1 N-7 và §4):** chạy công cụ xác định trước, rồi đọc PDF theo vai.

| Bước | Công cụ | Kết quả |
| --- | --- | --- |
| Tham chiếu hình/bảng | `scripts/check_float_references.py` | PASS cả hai bản |
| Văn bản nộp (Q-11/Q-12) | `scripts/check_submission_text.py --pdf` | 0 chặn, 48 cảnh báo, 90 ngoại lệ |
| Bố cục | `scripts/check_layout.py` | 0 chặn, 36 cảnh báo khoảng trống |
| Kiểu LaTeX | `chktex` trên chương, phụ lục, abstract | W12 ×147, W44 ×61, W13 ×45, W9 ×29, W17 ×18 |
| Trích dẫn | đối chiếu `\cite` với `references.bib` | 23 mục, 23 được trích, không thiếu key |
| Văn phong | grep nguồn: từ tiến độ, tên nội bộ, chính tả Anh/Mỹ | xem bên dưới |
| Đọc theo vai | Abstract, Tóm tắt, Mở đầu, Ch.1 (đầu), Ch.4 §Discussion, Part B, Kết luận; ảnh render trang có cảnh báo | xem bên dưới |

Chưa làm: TeXtidote/LTeX (chưa cài), kiểm DOI tự động, đọc chi tiết từng trang Ch.2, Ch.3, Ch.4 RQ1–RQ6.
Các công cụ tự động chỉ kiểm hình thức; chúng không bắt được các lỗi ở mục A dưới đây.

Mức độ: **A = nên sửa trước khi nộp**, **B = nên sửa**, **C = nhỏ**. Vai rà ghi trong ngoặc
(hội đồng / người ngoài ngành / biên tập / Khoa), theo tip-report §4.6. Trang ghi theo số in trên trang
(trang PDF = số in + 25 ở thân bài).

---

## A. Nên sửa trước khi nộp

| # | Vấn đề | Bằng chứng | Đề xuất |
| --- | --- | --- | --- |
| A-1 | **Abstract và Tóm tắt đều tràn sang trang thứ hai**, mỗi bản tràn một dòng từ khoá (Khoa) | Trang vi chỉ có "proteasome system, machine learning."; trang viii chỉ có "proteasome, học máy." Plan 7.6/RS-2 ghi mỗi bản một trang, nhưng sau đợt 30/11b thì không còn đúng | Rút 1–2 câu mỗi bản. Ứng viên: bỏ câu liệt kê tính năng ứng dụng, hoặc gộp hai câu giới hạn cuối. Không dùng `\vspace` âm |
| A-2 | **Mục Discussion (§4.2.13) còn viết theo giai đoạn cũ**, không bàn kết quả chính (hội đồng) | `chapters/04-testing-evaluation.tex:158`: "What the initial measurements support… ridge M3… the gated network is still rising", "What the follow-up adds". Phần *Threats to validity* chủ yếu nói về benchmark 91 peptide. Không có đoạn bàn LoRA-D, refit/transfer, replay ưu tiên hoá hay vì sao gt5 đảo chiều | Viết lại theo RQ1–RQ6: mỗi câu hỏi có ý nghĩa, so với tài liệu, giới hạn. Bỏ khung "initial / follow-up". Gom threats theo ba quần thể (91 peptide / full-PSI / T) |
| A-3 | **Kết luận §1.1 *Knowledge and Skills* là bản liệt kê số theo thời gian** (hội đồng, Khoa) | `conclusion.tex:6`: "The initial restricted-PSI studies… The full-PSI extension… A final refit then…"; chép lại gần hết số của Abstract (0.43358, 0.38435, 0.4034…). Tiêu đề nói kỹ năng nhưng nội dung là kết quả. §1.2 mở bằng "The calibrated restricted-domain ridge baseline…" (`conclusion.tex:56`), là trạng thái của bản đầu | Viết lại theo RQ, mỗi RQ 2–3 câu trả lời kèm giới hạn; số chi tiết để ở Ch.4. Nếu mẫu Khoa bắt buộc *Knowledge and Skills* thì thêm nội dung kỹ năng thật. §1.2 mở bằng ứng dụng hiện tại |
| A-4 | **Danh mục tham khảo chỉ có 23 mục** cho luận văn 200 trang; nhiều công cụ, model và nguồn dữ liệu được dùng nhưng không trích (hội đồng) | `bibliography/*.bib` có 23 mục. Không trích: ProtT5, Ankh, ESM-1b, ESM-1v, ESM-C (`campaign-methods.tex:37`), ClinVar (24 lần nhắc), UniProt, AlphaFold DB, MaveDB, DOME, ECE, Brier, Bonferroni, PyTorch/scikit-learn/FastAPI/React/PostgreSQL. Phần Related Work chỉ khoảng một trang (Mở đầu §2.1) | Thêm trích dẫn **từ DOI/arXiv ID đã tra** (tip-report N-8), không để agent tự gõ. Cân nhắc mở rộng Related Work: dự đoán hiệu ứng biến thể bằng pLM (ESM-1v, ProteinGym), DMS/MAVE |
| A-5 | **Ảnh model card (Hình 3.18, tr. 81) chứa ngày, hash và tên thư mục campaign nội bộ**, chữ quá nhỏ để đọc khi in. RS-1 không quét được chữ trong ảnh (Khoa, Q-11/Q-12) | Trong ảnh: "frozen 2026-11-16T20:59:00Z", SHA-256 đầy đủ, "lora-refit-transfer-2026-11-16", "refit campaign aa4fc2b7…". Cột *Data* của DOME bị bóp còn khoảng 5 pt. Ảnh còn ghi **"Training seeds: not recorded"**, trong khi luận văn mô tả ensemble 3 seed | Chụp lại vùng tóm tắt (cắt bỏ khối DOME), hoặc thay bằng bảng LaTeX lấy từ registry. Sửa trường *Training seeds* trong app hoặc giải thích trong chú thích |
| A-6 | **Ảnh giao diện trộn hai phiên bản ứng dụng** (Khoa, biên tập) | `assets/screenshots/02-project-history.png` (bản 17/11): ngày "2026-11-17 15:58:08 UTC" ở mọi dòng, model "m3-ext4.0-platt-v1", sidebar cũ, không có chọn ngôn ngữ. Các ảnh 05/05b/05c/06/06b/12/14–16 là giao diện mới. Plan 6.7 ghi "còn ảnh quản trị" nhưng thực tế còn 01–04, 07–11, 13 là ảnh bản đầu | Chụp lại toàn bộ trên cùng bản sao CSDL và cùng phiên bản UI. Cân nhắc ẩn cột ngày hoặc dùng dữ liệu không có ngày thực hiện |
| A-7 | **Tóm tắt tiếng Việt dùng hai dấu thập phân và trộn tiếng Anh** (biên tập, Khoa) | "0.43358", "MAE 0.3470" (dấu chấm) nhưng "97,5%" (dấu phẩy). "2,350 lựa chọn" và "1,410 peptide" dễ đọc thành 2,35 và 1,41 theo quy ước Việt. Từ chưa Việt hoá: train, fit, frozen, mutation, hit, refit, job bền, random kỳ vọng | Chọn một quy ước (khuyến nghị: thập phân phẩy, nghìn dấu cách hẹp như "122 412"). Việt hoá thuật ngữ hoặc giữ tiếng Anh in nghiêng có giải thích |
| A-8 | **Abstract/Tóm tắt dùng nhãn nội bộ chưa định nghĩa** (người ngoài ngành) | "W5-D", "LoRA-D", "arm D" xuất hiện trong Abstract. Bảng thuật ngữ có "W/T" và "Arm B/D" nhưng không có **W5-D** hay **LoRA-D**. Nhãn "ridge M3" (`rq1-coverage.tex:18`, `rq6-reliability.tex:12`, phụ lục B) và "m3-ext4.0" không được định nghĩa ở đâu | Trong Abstract viết bằng lời ("ridge regression with ±5 context trained on the full range"). Thêm W5-D, LoRA-D, M3 vào bảng thuật ngữ hoặc bỏ M3 |
| A-9 | **Kiểm thử phần mềm không truy vết use case sang test case** (Khoa) | §4.5 *Test Scenarios*: S1–S4 dựa trên "the retained CLI verification report". §4.5.3 chỉ có 11 ca back-to-back so với **ridge** (Bảng 4.28), không có ca nào cho LoRA-D, model đang phục vụ bản local. UC-11…19 chỉ được trỏ tới bộ test. Ba tiểu mục §4.5 và §4.6 cùng nằm trên tr. 130 | Thêm bảng truy vết UC → test (ID, bước, đầu vào, kết quả mong đợi, kết quả), như T3 trong plan-report §1.1. Thêm ca parity cho LoRA-D (đã có số "exact parity" ở Kết luận). Bỏ khung "CLI" cũ |
| A-10 | **Văn phong tiến độ / nhật ký còn sót**: RS-1 không bắt vì từ khoá không nằm trong danh sách (biên tập, Q-11 tinh thần) | `evaluation-setup.tex:54` "transfer and reporting have completed. ProtT5 and Ankh **now** have results"; `rq4-adaptation.tex:11` "**now** permit"; `rq2-representation.tex:81` "has **now** been performed"; `transfer-refit.tex:166` "**now** delivers what the **earlier review** found missing"; `conclusion.tex:95` "**now** recorded"; `introduction.tex:142` "The **current** full-PSI…"; `introduction.tex:102` RQ4 "Full fine-tuning requires its own **completed** evidence"; tiêu đề §4.2.7.1 "**Completed** Matched Frozen–LoRA Evaluation"; phụ lục **B.2 "Controls Moved from the Results Chapter"**; "historical" 18 lần | Viết lại ở thì hiện tại, không kể quá trình. Thêm `now`, `completed`, `earlier review`, `moved from`, `historical` vào `check_submission_text.py` ở mức cảnh báo |

---

## B. Nên sửa

| # | Vấn đề | Bằng chứng | Đề xuất |
| --- | --- | --- | --- |
| B-1 | Part A của Ch.4 nằm gọn trong **một mục 4.2 dài 44 trang**, nên đánh số sâu tới 4 cấp (4.2.8.3) (biên tập, Khoa) | Mục lục: 4.2.1…4.2.14; Mở đầu trỏ "Sections 4.2.3–4.2.7.1", "4.2.9.3" | Nâng mỗi RQ thành một mục (4.2 Setup, 4.3 RQ1 … 4.8 RQ6, 4.9 Discussion); Part B dời số. Nhãn giữ nguyên nên tham chiếu tự cập nhật |
| B-2 | RQ1/RQ2 xen kẽ benchmark hạn chế (91 peptide) và quần thể full-PSI trong cùng chuỗi tiểu mục; người đọc khó biết bảng nào thuộc quần thể nào (hội đồng) | §4.2.4.1–4.2.4.5, §4.2.5.1–4.2.5.7 | Mỗi RQ mở bằng một dòng "population: …" hoặc tách *Restricted benchmark* / *Full-PSI* thành hai khối cố định |
| B-3 | Cân đối chương lệch về phần mềm: Ch.3 Part B 30 trang so với Part A 13 trang; Ch.1 có 13 trang bảng use case (19 UC) | Mục lục | ~~Chuyển sang phụ lục~~ — **30/11e, Trọng: không dồn vào phụ lục.** Gộp 6 đặc tả UC-14…19 thành một bảng gọn trong Ch.1; giữ sơ đồ và bảng quyền. Đồng thời thu gọn Phụ lục A/B (xem kế hoạch P5a) |
| B-4 | Ch.3A (thiết kế) chứa kết quả số | `design-rationale.tex:92-94`: "+0.0097, with a 95% interval…" | Chuyển số sang Ch.4, Ch.3 chỉ nêu lý do thiết kế |
| B-5 | Trùng tên "R3": "R3 gate" (cổng miền, bảng thuật ngữ) và "R3: direction of ΔPSI" (bảng cổng nhận nhãn Koren, Bảng 4.20). "R3" cũng là mã nội bộ (Q-12) | PDF tr. ~114; bảng thuật ngữ mục 29 | Đổi "R3 gate" thành "two-tier domain gate" trong văn xuôi (đã có tên này ở §3.6.4) |
| B-6 | Số lẻ không nhất quán cho cùng một đại lượng | MAE: 0.43358 / 0.40780 (5 chữ số), 0.38435 (5), 0.3637 / 0.3470 (4). "random expectation 229.86" hit. Phân cách nghìn: "122 412", "92 337" (cách) và "2,350", "1,410" (phẩy) ngay trong Abstract | Sửa trong generator (Q-1): MAE 4 chữ số, nghìn một kiểu, kỳ vọng hit làm tròn 1 chữ số |
| B-7 | Hiệu năng phần mềm báo cáo theo **bản phát hành đầu**, không đo lại cho hệ thống đóng băng (đổi model phục vụ, thêm worker, cache) | §4.7: "they were not repeated for the later application and are reported as measurements of the first release" | Chạy lại đo thời gian phản hồi/tài nguyên trên bản đóng băng, hoặc chuyển câu này vào *What the Acceptance Does Not Cover* |
| B-8 | Một số câu mơ hồ hoặc kỳ cục khi hội đồng đọc | "The thesis makes no claim of **national novelty**" (`introduction.tex:110`); "serves … **by a recorded serving decision**" (4 lần: Mở đầu, Ch.3, Ch.4, Kết luận); "Degformer is an **inspected software implementation**"; "a matched local LoRA–Frozen contrast and a cross-runtime LoRA–Ridge comparison also answer different questions" | Viết lại bằng lời thường. Ví dụ "The author configured the local installation to serve LoRA-D; the public configuration serves the ridge model because…" |
| B-9 | Thuật ngữ không nhất quán | "ESM2" (văn xuôi) và "ESM-2" (bảng thuật ngữ, Ch.2); "Ridge" và "ridge"; "prioritis-" (10) và "prioritiz-" (13, chủ yếu tên tệp, cần kiểm phần in ra); "LoRA–Frozen" viết hoa | Thống nhất theo bảng thuật ngữ; viết bảng "nguồn sự thật" như tip-report §4.2 |
| B-10 | Abstract tiếng Anh và Tóm tắt không cùng nội dung | Tóm tắt có câu về pre-training scanning, quality weighting và calibration; Abstract không có | Hai bản nên nói cùng ý. Khi rút gọn cho A-1, rút cả hai theo cùng một danh sách |
| B-11 | Khoảng trống lớn giữa chương | Tr. 55: 34% trống sau §3.3.2, vì Hình 3.5 bị đẩy sang trang sau; tr. 81: 38% (ảnh model card). Phụ lục A tr. 149–159: 4 trang trống 34–60% | Tr. 55: đặt Hình 3.5 trước đoạn thứ hai hoặc thu nhỏ. Phụ lục A: gộp hai ảnh một hình ở cỡ 0.74 thành ảnh cắt gọn |

---

## C. Nhỏ (typography, LaTeX)

| # | Vấn đề | Đề xuất |
| --- | --- | --- |
| C-1 | chktex W12 ×147: khoảng trắng sau "et al.", "e.g.", "i.e.", "vs." bị tính là cuối câu | `et al.\ `, `e.g.\ ` hoặc `~` |
| C-2 | chktex W44 ×61: bảng dùng `\hline` và đường dọc | Chuyển dần sang `booktabs` (`\toprule/\midrule/\bottomrule`). Đổi bố cục bảng nên phải rà lại layout |
| C-3 | Dấu trừ in ra dạng gạch nối ASCII trong khoảng tin cậy ("-0.0405", "[-0.0455, -0.0356]") ở Kết luận | Generator xuất `$-$` hoặc `\textminus` |
| C-4 | chktex W9/W17 ×47: ngoặc không khớp, phần lớn do khoảng nửa mở `[a, b)` | Kiểm từng chỗ, tắt cảnh báo bằng `% chktex 9` nếu là ký hiệu đúng |
| C-5 | 24 Underfull box trong log | Không chặn build; xem các chỗ trong bảng hẹp |
| C-6 | Ngày truy cập trong danh mục tham khảo và URL NeurIPS chứa hash: đã là ngoại lệ RS-1, giữ | — |

---

## D. Mức áp dụng các mẹo trong tip-report

| Mẹo | Trạng thái | Việc còn thiếu |
| --- | --- | --- |
| N-2 số từ JSON qua macro | Có | B-6 (định dạng số) sửa trong generator |
| N-3 brief từng mục | **Chưa có** | Viết brief cho các mục sẽ viết lại: §4.2.13 Discussion, Kết luận §1, Abstract/Tóm tắt |
| Bảng thuật ngữ/claim dùng chung (§4.2) | **Chưa có** | A-8, B-5, B-9 sẽ không lặp lại nếu có bảng này |
| N-6 agent rà độc lập | **Chưa có** | Sau khi sửa A-2/A-3, chạy một agent rà mới với vai *hội đồng* theo prompt §6 |
| N-7 công cụ xác định | Có build/float/layout/RS-1/chktex | Cài TeXtidote hoặc LTeX (offline) cho ngữ pháp; RS-1 thêm từ khoá ở A-10; kiểm chữ trong ảnh (A-5) chỉ làm được bằng mắt |
| N-8 trích dẫn từ DOI | **Chưa có** quy trình | A-4: thêm mục từ DOI đã tra |
| §4.7 xem PDF bằng mắt | Một phần | Xem lại toàn bộ ảnh giao diện (A-5, A-6) |

---

## Thứ tự đề xuất

1. **Không cần quyết định:** A-1, A-7, A-8, A-10, B-5, B-6, B-9, C-1, C-3 (sửa cục bộ, ít rủi ro).
2. **Cần Trọng duyệt hướng:** A-2 và A-3 (viết lại Discussion và Findings theo RQ), B-1 (đổi đánh số Ch.4),
   B-3 (chuyển UC tài khoản sang phụ lục).
3. **Cần chạy hệ thống:** A-5, A-6 (chụp lại ảnh trên bản sao CSDL), A-9 (ca parity LoRA-D), B-7 (đo hiệu năng
   lại).
4. **Cần tra nguồn:** A-4 (trích dẫn từ DOI).
5. Sau mỗi lượt: `make -C report all`, `make -C report check`, float, layout, RS-1, xem ảnh render, biên bản
   validation mới (Q-8).
