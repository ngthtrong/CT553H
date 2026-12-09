# Biên bản sửa theo bản đánh giá — 08/12/2026

Sửa theo [thesis-evaluation-2026-12-08.md](thesis-evaluation-2026-12-08.md) và ghi chú của Trọng cùng ngày.
Không thay đổi số liệu nào; mọi con số vẫn lấy từ macro sinh từ JSON. Chưa commit.

## Quyết định của Trọng

| Mục đánh giá | Quyết định |
| --- | --- |
| Trang Thesis Revision Confirmation | Không phải lỗi, giữ nguyên (`\PostDefencetrue` không đổi) |
| Bảng use case bị chia vụn | Ưu tiên xử lý |
| Table 4.29 | Chỉnh lại, được dùng chữ nhỏ hơn |
| Năm hình xoay ngang | Xoay lại (dựng đứng) |
| Hình 3.1 chữ nhỏ; Phụ lục B.8 | Không sao, giữ nguyên |

Người rà rút lại mục "thập phân trong Tóm tắt". Dấu chấm thập phân ở cả Abstract lẫn Tóm tắt là quy ước đã ghi ở
`thesis-terms.md`, vì hai phần dùng chung macro.

## Thay đổi

### Bố cục
| Thay đổi | Tệp |
| --- | --- |
| Mỗi bảng use case thành một khối không ngắt trang (tabular trong minipage, caption bảng thường qua `\@captype`), thay cho longtable. Chữ `\footnotesize`, giãn dòng 1.0, khoảng trước/sau `\medskipamount`, 2bp dưới chú thích. Không còn bảng 1.1–1.19 nào bị "(continued)" | `template/commands.tex` |
| `\FloatBarrier` sau Hình 1.4: hình bị hoãn lên đầu trang sau khiến bảng UC-14 (giờ không ngắt được) tràn trang | `chapters/01-problem-description.tex` |
| Table 4.29 dùng hết bề rộng khối chữ (.07/.42/.42), `\small`, giãn dòng 1.15: từ 3 trang còn 2 | `chapters/sections/question-assessment.tex` |
| Hình 3.1, 3.2, 3.5, 3.7, 3.12 dựng đứng, rộng bằng khối chữ, `[htbp]` (bỏ `\rotatebox{90}`) | `chapters/03-solution-design.tex`, `chapters/sections/campaign-methods.tex` |
| Table 3.4 và 3.5 đặt ngay sau đoạn dẫn đầu tiên (trước đây ở cuối mục). Hình 3.13 đổi `[p]` → `[htbp]`, cao tối đa 0,6 `\textheight`, để không còn trang trống 74% trước §3.6 | `chapters/03-solution-design.tex` |
| Dấu trừ thật trong bốn bảng transfer (Table 4.18–4.20, bảng Koren), theo quy ước `thesis-terms.md`. Sửa ở generator, chạy lại generator; hai PDF hình sinh lại được khôi phục vì nội dung không đổi | `assets/ch4/build_transfer_assets.py`, `assets/ch4/tab-transfer-*.tex` |
| Phương trình ở Mở đầu không đánh số; trước đây in "(0.1)". Nhãn `eq:intro-task` không được dẫn ở đâu | `chapters/introduction.tex` |

### Câu chữ và nội dung
| Thay đổi | Tệp |
| --- | --- |
| "(RQ5, usefulness)" → "(RQ6, decision utility)" | `chapters/sections/prioritization-methods.tex` |
| "the served model is unchanged" → "the built-in default and the public configuration still serve the calibrated ridge" (hết mâu thuẫn với §3.2.7, §4.14.5, Kết luận) | `chapters/sections/transfer-refit.tex` |
| §4.1 câu cụt viết lại thành hai câu mục tiêu | `chapters/04-testing-evaluation.tex` |
| "still awaits the author's review" → "has not had a separate language review" | `chapters/04-testing-evaluation.tex` |
| "A further 1 defect" → "One further defect" (có chú thích nguồn `\nAppSecFixedEtoE` = 1) | `chapters/04-testing-evaluation.tex` |
| Bỏ chữ "inspected" kiểu nhật ký: Mở đầu (preprint 2025), Ch.2 (ba chỗ: mã xử lý của nghiên cứu nguồn, các regressor được so sánh) | `chapters/introduction.tex`, `chapters/02-theoretical-background.tex` |
| Viết lại hai câu khó hiểu: "Two wild-type PSI values…" (tách thành hai câu, mỗi câu một đại lượng) và câu đảo ngữ "Nor is the approximately 0.9-PSI offset…" | `chapters/02-theoretical-background.tex`, `chapters/sections/design-rationale.tex` |
| Kết luận: bỏ khẳng định "the same source does not transfer to the other designs", thay bằng "the same labels barely change ridge" (khớp §4.3.5: 0.4047 so với 0.4078, không có khoảng tin cậy). Giữ độ dài câu để Kết luận không tràn thêm trang | `chapters/conclusion.tex` |

### Tài liệu tham khảo
| Mục | Thay đổi | Nguồn đã tra (08/12) |
| --- | --- | --- |
| meier2021 | bioRxiv → NeurIPS 2021 (Advances in NeurIPS 34) | proceedings.neurips.cc, hash f51338d7… |
| notin2023 | bioRxiv → NeurIPS 2023 Datasets and Benchmarks; tên bài theo bản hội nghị ("…Protein Fitness Prediction and Design") | proceedings.neurips.cc, hash cac723e5… |
| guo2017 | arXiv → ICML 2017, PMLR 70:1321–1330 | proceedings.mlr.press/v70/guo17a |
| paszke2019 | arXiv → NeurIPS 2019 (Advances in NeurIPS 32) | papers.nips.cc/paper/9015 |
| geo240610 | thêm năm 2023 | OmicsDI ghi ngày 2023-09-21 |
| degformer, larsen2025 | bỏ "inspected" và năm bị lặp; Degformer ghi "dated 30 September 2026; accessed 6 November 2026" | — |

Chưa tra được số trang của ba bài NeurIPS, nên các mục này để trống trang thay vì đoán.
`scripts/submission-text-allowlist.json`: mở rộng ngoại lệ "mã băm trong URL proceedings.neurips.cc" thêm hai hash
mới, cùng lý do với hash Vaswani 2017 đã có.

## Kiểm tra (bản cuối)

| Bước | Kết quả |
| --- | --- |
| `make -C report all` | PASS cả hai bản, không lỗi, không overfull |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: 69 hình, 75 bảng, cả hai bản |
| `check_layout.py` | 0 chặn; 0 tràn lề; 0 float cắt đoạn; 19 trang trống hơn ⅓ (mỗi bản), phân loại bên dưới |
| `check_submission_text.py --pdf` | 0 chặn, 43 cảnh báo (như trước), 97 ngoại lệ |
| `validate_campaign_report.py`, `validate_prioritization_report.py`, `validate_progress_report.py` | **FAIL** ở assertion hash/bảng của đầu vào lượt này **không sửa** (`research/.../integrity-recheck.json`, `tab-priority-main.tex`, `local-audit.py`). Đây là lỗi có từ trước của các validator lịch sử, chưa điều tra trong lượt này |
| Xem ảnh | Thu nhỏ toàn bộ Ch.1, Ch.3, Ch.4 §4.8–§4.14; phóng to tr. 14 (bảng UC), 53 (Hình 3.2 đứng) |

**Trang trống hơn ⅓ (số in):**
- **Hợp lệ theo chức năng:** iv (cam kết); xiii, xvi (cuối danh mục); 9 (cuối Mở đầu); 93 (cuối Ch.3);
  149 (cuối Ch.4A); 162 (cuối Ch.4); 172 (cuối Tài liệu tham khảo); 192, 198 (Phụ lục B.8, Trọng chấp nhận);
  201 (cuối sách).
- **Giữ có chủ đích, theo yêu cầu không tách bảng UC:** tr. 14, 16, 18, 21, 24, 25, 26, 29 (38–51%). Mỗi bảng UC cao
  khoảng 40–55% trang; khi bảng sau không vừa phần còn lại, cả bảng sang trang mới. Đã giảm cỡ chữ và giãn dòng để
  phần lớn trang chứa được hai bảng. Ch.1 giữ nguyên độ dài so với bản cũ (Ch.2 vẫn bắt đầu ở trang PDF 58).
- Không còn: tr. 73, 78 (35–37%) và tr. 147 (46%) của bản trước; trang 74% trước §3.6 phát sinh giữa chừng đã xử lý.

**Số trang:** 228 → **225** (cả hai bản).

**SHA-256:**
- `build/content/content.pdf`: `478f6348e267ca1fa7bff3401716bf52e4da2bfb8e57735ae2af73d8d1fef6d7`
- `build/content-twoside/content.pdf`: `500a31febc5cd81fd23a720de72f8b06dfe34d4cf3fdb081531df39c34e80f95`

Dựng lần cuối sau khi thêm khoảng 2bp dưới chú thích bảng UC; hash trên là của lần dựng đó.

## Chưa làm (cần quyết định hoặc nội dung mới)

- §2.5 lý thuyết kỹ thuật phần mềm và trích dẫn tương ứng (đánh giá 0 #7, 4.4).
- Nửa trang quy trình / kế hoạch thực hiện (tiêu chí quản lý dự án).
- Đo lại hiệu năng bản cuối (Table 4.33; đánh giá 0 #6). Cần chạy stack ứng dụng.
- Giảm rào đón lặp (4.2); sắp lại Ch.4A theo quần thể (L-1); rút §4.2.5 (L-2); §4.9.5 (L-5); bớt số trong Kết luận (L-6).
- Điều tra ba validator lịch sử đang FAIL.

Build thành công không đồng nghĩa nghiệm thu nghiên cứu.
