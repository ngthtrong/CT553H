# Kế hoạch chỉnh sửa luận văn — đánh giá tổng thể bản 186 trang

Lập ngày **30/11/2026** theo yêu cầu của Trọng. Đối tượng: `report/build/content/content.pdf` (186 trang, 42 hình,
68 bảng; SHA-256 một mặt `bef1f3d0…ce13`). Chỉ đánh giá, **chưa sửa nguồn**. Mỗi điểm có phương án; phương án in
đậm là đề xuất. Cột *Chốt* ghi lựa chọn của Trọng (**chốt 30/11/2026**, mọi mục F/C; khác đề xuất duy nhất:
F-3 trả về khuôn `usecasespec`).

## Cách đánh giá

| Bước | Công cụ / skill | Kết quả |
| --- | --- | --- |
| Kiểm xác định | `make check`, `check_float_references.py`, `check_layout.py`, `check_submission_text.py --pdf`, `chktex` | 0 chặn; 20 cảnh báo khoảng trống; chktex W12 136, W13 43, W44 61 |
| Xem bằng mắt | Ảnh render cả 186 trang (6 tờ tổng quan) + 3 trang sơ đồ dày ở cỡ đọc được | Mục F |
| Đọc nội dung | Đọc mẫu từng chương; thống kê độ dài câu; grep thuật ngữ nội bộ, số gõ tay, trích dẫn | Mục C |
| Đối chiếu kế hoạch cũ | `thesis-review-2026-11-30.md`, `prompt-review-fixes-2026-11-30.md`, biên bản 30/11 | Các mục còn mở được đưa vào đây |
| Skill | `academic-research-suite` (khung rà bản thảo/peer review) dùng làm danh mục tiêu chí; kiểm trích dẫn theo DOI (tip-report N-8) | — |

**Hiện trạng theo chương** (trang in, số từ, độ dài câu trung bình):

| Phần | Trang | Từ | Câu TB (từ) | Câu > 45 từ | Hình | Bảng |
| --- | --- | --- | --- | --- | --- | --- |
| Mở đầu | 1–7 | 2 120 | 21.6 | 5 | 0 | 0 |
| Ch.1 Mô tả bài toán | 8–24 | 4 213 | 17.1 | 7 | 0 | 15 |
| Ch.2 Cơ sở lý thuyết | 25–38 | 4 904 | 22.9 | 18 | 10 | 1 |
| Ch.3A Phương pháp | 39–51 | 4 683 | 20.9 | 8 | 4 | 1 |
| Ch.3B Phần mềm | 52–80 | 10 027 | **26.5** | 35 | 15 | 4 |
| Ch.4A Thực nghiệm | 81–126 | 15 420 | 24.0 | 62 | 9 | **27** |
| Ch.4B Kiểm thử | 127–138 | 4 101 | **29.6** | 20 | 0 | 4 |
| Kết luận | 139–143 | 1 682 | 23.6 | 7 | 0 | 0 |
| Tài liệu tham khảo | 144–146 | — | — | — | — | — (**24 mục**) |
| Phụ lục A | 147–153 | 1 773 | 21.8 | 7 | 4 | 0 |
| Phụ lục B | 154–164 | 2 973 | 33.7 | 12 | 0 | 16 |

Điểm mạnh giữ nguyên: Ch.2 có 10 hình tự vẽ rõ ràng, đọc được; kết quả âm và giới hạn được giữ đầy đủ; số liệu qua
macro; Abstract/Tóm tắt mỗi bản một trang; mọi kiểm tra tự động 0 chặn.

---

## F. Trình bày và định dạng

| # | Vị trí | Vấn đề | Phương án | Chốt |
| --- | --- | --- | --- | --- |
| F-1 | Bảng 3.1 (Design steps), các bảng nguồn dữ liệu/công nghệ Ch.3, Bảng 4.27, glossary | Hai kiểu bảng lẫn nhau: lưới `\hline` + đường dọc (≈69 `\hline`) và `booktabs` (đa số). Bảng UC dùng lưới theo mẫu Khoa | **(a) Chuyển mọi bảng sang `booktabs`, trừ bảng đặc tả UC và glossary (kiểu của mẫu Khoa).** (b) Giữ lưới cho mọi bảng chữ, `booktabs` cho bảng số. (c) Giữ nguyên || (a) |
| F-2 | Hình 3.18 (model card), 3.19 (so sánh) | Được dẫn ở §3.6.5 (tr. 72) nhưng in ở §3.8 Deployment View (tr. 79) — trôi khoảng 7 trang, sang mục không liên quan | **(a) Đặt nguồn float ngay sau đoạn dẫn ở §3.6.5, chặn ở ranh giới §3.7.** (b) Chuyển đoạn văn xuống gần hình || (a) làm luôn |
| F-3 | Bảng 1.15 UC-14…19 (tr. 19–21) | Bảng gộp 4 cột hẹp làm hàng rất cao, chiếm ≈2,5 trang; trông khác 13 bảng UC phía trên | (a) Trả về khuôn `usecasespec` như UC-01…13 (đồng nhất, +≈1,5 trang). **(b) Giữ một bảng nhưng 3 cột rộng (UC/actor gộp một cột), ≈1,5 trang.** (c) Rút gọn cả UC-01…19 về dạng bảng gọn (Ch.1 từ 17 xuống ≈9 trang) || **(a) trả về khuôn usecasespec** (khác đề xuất) |
| F-4 | Hình 3.6 kiến trúc (tr. 58) | Chữ trong hộp nhỏ (≈6 pt khi in), nhiều logo | **(a) Phóng hết bề rộng trang, bớt chữ trong hộp (chi tiết chuyển vào chú thích).** (b) Tách hai hình: thành phần / luồng dữ liệu. (c) Giữ || (a) |
| F-5 | Toàn văn | chktex: 136 khoảng trắng sau "et al."/"e.g." (W12), 43 cuối câu sau chữ hoa (W13) | **(a) Sửa cơ học (`et al.\ `, `\@`).** (b) Bỏ qua || (a) làm luôn |
| F-6 | 20 trang có khoảng trống > 1/3 | Đa số là cuối chương, cuối danh mục, trang biểu mẫu — hợp lệ. Hai trang đáng xem: tr. 38 (cuối Ch.2) và tr. 80 (cuối Ch.3) | **(a) Chấp nhận, ghi lý do trong biên bản.** (b) Cố lấp || (a) mặc định, không hỏi |

## C. Nội dung

| # | Vị trí | Vấn đề | Phương án | Chốt |
| --- | --- | --- | --- | --- |
| C-1 | Kết luận §1.1, §1.2 (tr. 139–141) | Vẫn là bản cũ: kể theo thời gian ("initial restricted-PSI studies… full-PSI extension… A final refit then"), chép lại số của Abstract; §1.2 mở bằng "calibrated restricted-domain ridge baseline" | **(a) Claude viết lại theo brief §2.4 (theo RQ1–RQ6 + một đoạn kỹ năng), Trọng duyệt.** (b) Trọng tự viết (như đã chọn trước). (c) Giữ || (a) |
| C-2 | Mở đầu §2.1, Ch.2, Ch.3 | 24 tài liệu tham khảo; 13 mục mới đã có trong `.bib` (ESM-1b/1v, ProtT5, Ankh, ClinVar, UniProt, AlphaFold DB, MaveDB, Brier, ECE, PyTorch, scikit-learn, ProteinGym) nhưng **chưa được trích** nên không in. Related Work chỉ ≈1 trang | **(a) Gắn trích dẫn ở lần nhắc đầu + viết thêm ≈1 trang Related Work (pLM cho hiệu ứng biến thể, MAVE/DMS).** (b) Chỉ gắn trích dẫn, không viết thêm. (c) Xoá các mục không dùng || (a) |
| C-3 | §3.2.7, §3.8 | In mã nội bộ trong văn xuôi (`m3-ext4.0-platt-v1`, `esm2-35m-lora-d-aa4fc2b7`); còn 5 cụm "serving decision" kiểu hồ sơ | **(a) Văn xuôi dùng tên mô tả (calibrated ridge / LoRA-D); mã chỉ còn trong ảnh và bảng thiết kế.** (b) Giữ mã như định danh sản phẩm || (a) |
| C-4 | §3.8, §4.14, Phụ lục A, ảnh 03 | Thời gian chấm LoRA-D một tile xuất hiện bốn giá trị: 39,1 s (p95, máy phát triển), 46,1 s (giả lập 2 nhân), "khoảng 40 s" (Phụ lục A, gõ tay), 40,8 s (giao diện) | **(a) Mỗi chỗ ghi rõ điều kiện đo; Phụ lục A dùng macro; chú thích ảnh 03 nói số trên giao diện là ước lượng của máy đó.** (b) Chỉ giữ một con số || (a) làm luôn |
| C-5 | Ch.3A (5 chỗ) | Dòng cụt "Reported in Section 4.x." đứng riêng sau mỗi khối Purpose/Flow/Limits | **(a) Gộp vào câu cuối của khối ("…; results in Section 4.x").** (b) Giữ || (a) làm luôn |
| C-6 | Ch.3B (29 trang, 10 027 từ) | Phần dài nhất sau Ch.4A; câu dài (TB 26,5 từ); §3.8 Deployment ≈5 trang lặp ý của §3.7 và Phụ lục A; §3.4.3 Technology choices dài | **(a) Rút ≈20% (mục tiêu ≈23 trang): cô đọng §3.8, §3.4.3, đoạn mô tả PDM; tách câu dài.** (b) Chỉ tách câu dài, giữ nội dung. (c) Giữ || (a) |
| C-7 | Ch.4A (46 trang, 27 bảng, 9 hình) | Kết quả chính nằm trong bảng; các tiểu mục benchmark 91 peptide (RQ1 §4.3.1–4.3.3, RQ2 §4.4.1–4.4.4) dài so với vai trò lịch sử của chúng | (a) Cô đọng các tiểu mục benchmark 91 peptide (mỗi tiểu mục ≈½ độ dài, giữ bảng chính, bỏ bảng phụ trùng ý), không chuyển sang phụ lục. (b) Thêm một hình tổng hợp mỗi RQ (forest plot các hiệu so sánh) thay cho 1–2 bảng. **(c) Làm cả (a) và (b).** (d) Giữ || (c) cả hai |
| C-8 | Ch.4B Bảng 4.27 và Bảng truy vết | Bảng 4.27 (nhóm ca kiểm thử theo kịch bản) trùng phần lớn với bảng truy vết UC→FR→test mới | **(a) Gộp: giữ bảng truy vết, đưa cột "executed in" của 4.27 vào; bỏ 4.27.** (b) Giữ cả hai || (a) |
| C-9 | Ch.4B (câu TB 29,6 từ) | Văn bản kiểm thử nặng, câu nhiều mệnh đề | **(a) Tách câu > 45 từ (20 câu), không đổi nội dung.** (b) Giữ || (a) làm luôn |
| C-10 | Văn xuôi Ch.3–4 | ≈56 số thập phân gõ tay trong văn xuôi (ví dụ §RQ2 *Context and Encoding Controls* 0.4017…, §4.2.5 4 278 artefact), trái Q-1 | **(a) Đưa vào generator thành macro.** (b) Giữ, ghi vào biên bản || (a) |
| C-11 | Phụ lục B (11 trang, mục tiêu 8) | Bảng 88 cấu hình ≈3 trang | (a) Bỏ cột AP+/AUC− khỏi bảng 88 cấu hình (giữ MAE/AUC+), in hai cột song song → ≈1,5 trang. **(b) Chấp nhận 11 trang, ghi lý do.** (c) Bỏ nhóm hosted-GPU khỏi bảng || (b) |

## H. Hình và bảng cụ thể

| # | Hình/Bảng | Đánh giá | Phương án | Chốt |
| --- | --- | --- | --- | --- |
| H-1 | Hình 3.5 use case | Đọc được; đường actor nối vào khung nhóm, không vào từng UC | **Giữ** (đúng ký pháp gộp nhóm, chú thích đã giải thích) | |
| H-2 | Hình 3.10 CDM, Bảng 3.5 PDM | Rõ; PDM 33 bảng chiếm ≈1 trang chữ nhỏ | Gắn với C-6 | |
| H-3 | Ảnh giao diện (Hình 3.12–3.19, A.1–A.4) | Cùng phiên bản; ảnh A.1–A.4 cỡ 0,74 trang, chữ giao diện ≈7 pt | **Giữ** | |
| H-4 | Bảng 4.x của RQ1/RQ2 benchmark | Nhiều bảng 3–5 dòng, mỗi bảng một float | Gắn với C-7 | |

## Việc cơ học sẽ làm luôn khi được duyệt (không đổi nội dung)

F-5 (chktex), C-5 (dòng cụt), C-9 (tách câu Ch.4B), C-4 (ghi rõ điều kiện đo). Sau mỗi đợt: `make all`, `make check`,
float, layout, RS-1, so `snapshot_report_state.py`, xem ảnh render, biên bản validation mới.

## Thứ tự đề xuất sau khi chốt

1. F-1, F-2, F-3, F-5, C-3, C-4, C-5 (định dạng và câu chữ, rủi ro thấp).
2. C-1, C-2 (Kết luận, trích dẫn + Related Work).
3. C-6, C-7, C-8, C-9 (rút gọn Ch.3B, Ch.4).
4. C-10, C-11, F-4.
5. Rà độc lập theo vai (P6 của kế hoạch trước) trên bản đã sửa.

---

## Trạng thái thực hiện (30/11/2026, biên bản [report-validation-2026-11-30-revision.md](report-validation-2026-11-30-revision.md))

Đã làm: F-1, F-2, F-3, F-5, F-6 (chấp nhận), C-3, C-4, C-5, C-8, C-9, C-11 (chấp nhận). Làm một phần: F-4, C-6 (Ch.3B
42 → 41 trang, chưa đạt 23), C-7 (hai hình forest; Ch.4 vẫn 58 trang), C-10 (102 macro, còn số hiệu năng ở Ch.3B).
**Chưa làm: C-1 (Kết luận) và C-2 (trích dẫn, Related Work)**: bộ lọc an toàn chặn phần viết lại, Trọng tự viết.
Chưa chạy bước rà độc lập theo vai.

**01/12/2026b:** bước 5 (rà độc lập theo vai) đã chạy — xem
[report-validation-2026-12-01-p6.md](report-validation-2026-12-01-p6.md).

**Cập nhật 01/12/2026** (biên bản [report-validation-2026-12-01-c1c2.md](report-validation-2026-12-01-c1c2.md)):
C-1 và C-2 **đã làm**. Kết luận §1.1 viết lại theo RQ1–RQ6 cộng một đoạn kỹ năng, §1.2 mở bằng hai cấu hình ứng
dụng; không ý kết quả âm hay giới hạn nào bị bỏ. 13 mục `.bib` còn lại đã được trích (danh mục 24 → 37 mục) và Mở
đầu có tiểu mục 2.2 *Variant Effects, Shared Data and Evaluation Practice* dài khoảng một trang. Bản dựng 191 trang,
mọi kiểm tra 0 chặn, 0 macro mất, 0 tiêu đề đơn độc sau khi thêm bốn `\needspace`. Còn mở: C-6 (23 trang) và bước
rà độc lập theo vai.
