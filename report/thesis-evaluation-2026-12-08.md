# Đánh giá quyển luận văn hiện tại — 08/12/2026

Lập ngày **08/12/2026** theo yêu cầu của Trọng. Chỉ đọc và kiểm tra, **không sửa nguồn LaTeX**.

**Đối tượng:** `report/build/content/content.pdf` (dựng 08/12 17:34, mới hơn mọi tệp nguồn): **228 trang**
(xxii trang đầu + 204 trang đánh số), 69 hình, 75 bảng, 37 tài liệu tham khảo, khoảng 72 000 từ.
Trang ghi theo **số in trên trang**; ở thân bài, trang PDF = số in + 24.

**Thang đánh giá:** **Mạnh** / **Đạt** / **Cần sửa**. Đây là nhận định của người rà, không phải điểm. Đề cương CT553H
chỉ nêu ba nhóm A 40% / B 40% / C 20%, còn rubric chi tiết của Bộ môn **không có trong repo**.

**Cách làm:**

| Bước | Công cụ / cách | Kết quả |
| --- | --- | --- |
| Tham chiếu hình/bảng | `scripts/check_float_references.py` | PASS cả hai bản (69 hình, 75 bảng) |
| Bố cục | `scripts/check_layout.py` | 0 chặn; 0 tràn lề; 0 float cắt đoạn; 14 trang có khoảng trống > ⅓ (mỗi bản) |
| Văn bản nộp (Q-11/Q-12) | `scripts/check_submission_text.py --pdf` | 0 chặn; 43 cảnh báo (phần lớn "session", "current" trong mã TikZ, ngày bìa); 97 ngoại lệ đã duyệt |
| Đọc toàn văn | `pdftotext`, đọc theo chương | Đọc phần đầu, Mở đầu, Ch.1–Ch.4, Kết luận, Tài liệu tham khảo, đầu Phụ lục A |
| Xem trang | ảnh thu nhỏ cả 228 trang; phóng to tr. 54, 76, 146 | xem mục 6 |
| Thống kê câu | đếm trên văn bản PDF | 20,6 từ/câu trung bình; 239 câu dài hơn 40 từ |

**Chưa làm:** đọc chi tiết từng dòng Phụ lục B; kiểm ngữ pháp bằng LanguageTool/TeXtidote (chưa cài); kiểm DOI tự
động; đối chiếu lại từng con số với JSON (bản dựng dùng macro sinh từ JSON, lượt này không kiểm lại).

**Cập nhật cùng ngày — phản hồi của Trọng và việc đã sửa** (biên bản:
[report-validation-2026-12-08-evaluation-fixes.md](report-validation-2026-12-08-evaluation-fixes.md)):

| Mục | Quyết định của Trọng | Trạng thái |
| --- | --- | --- |
| 0 #1 trang Revision Confirmation | Không phải lỗi, **giữ nguyên** | Không đổi |
| 0 #8 thập phân trong Tóm tắt | (Người rà rút lại) đây là quy ước đã ghi ở `thesis-terms.md`: dấu chấm ở cả Abstract lẫn Tóm tắt, vì dùng macro chung | Không đổi |
| 6.2 bảng use case bị chia vụn | Ưu tiên xử lý | Đã sửa |
| 6.2 Table 4.29 | Chỉnh lại, có thể dùng chữ nhỏ hơn | Đã sửa |
| 6.3 năm hình xoay ngang | Xoay lại | Đã sửa (dựng đứng, rộng bằng khối chữ) |
| 6.3 Hình 3.1 chữ nhỏ | Không sao | Không đổi |
| 6.3 Phụ lục B.8 | Không sao | Không đổi |
| 0 #2–#5, 4.3, 4.4 (trừ tài liệu kỹ thuật phần mềm), L-3, L-4, L-7, 2 (phương trình 0.1), 6.2 (dấu trừ) | Sửa các điểm tìm được | Đã sửa |
| 4.2 rào đón lặp; L-1 thứ tự quần thể; L-2 §4.2.5; L-5 §4.9.5 | Chỉ làm giảm rào đón và sắp lại Ch.4A | Đã sửa ([report-validation-2026-12-08-ch4a-reorder.md](report-validation-2026-12-08-ch4a-reorder.md)) |
| 0 #6, #7; 1A quản lý dự án; L-6 | Không làm trong lượt này | Chưa làm |

---

## 0. Tóm tắt

Luận văn **đủ cấu trúc mẫu Khoa**. Nó **mạnh về phương pháp và tính trung thực của bằng chứng**: có câu hỏi nghiên cứu
rõ ràng, đối chứng ghép cặp, giữ cả kết quả âm, truy vết use case → test và kiểm thử bảo mật theo ma trận. So với bản rà 30/11, phần lớn lỗi
mức A đã sửa:

- Abstract và Tóm tắt mỗi bản còn một trang.
- Discussion viết lại theo RQ.
- Tài liệu tham khảo tăng từ 23 lên 37 mục.
- Có bảng truy vết UC → test (Table 4.30).
- Đã bỏ các từ "now" và nhãn "M3".

Điểm yếu chính nằm ở **khả năng đọc**: Ch.4A dày đặc số, câu rào đón lặp nhiều, nhiều hình xoay ngang chữ nhỏ.
Ngoài ra còn **một số lỗi cụ thể nên sửa trước khi in nộp**:

| # | Vấn đề | Vị trí | Mức |
| --- | --- | --- | --- |
| 1 | **Trang "Thesis Revision Confirmation" đang được in** trong bản nộp trước bảo vệ. Trang này ghi "The thesis has been revised in accordance with the Committee's comments", trong khi hội đồng chưa họp (15/12). Chính ghi chú trong `config/metadata.tex` nói trang này chỉ bật cho bản sau bảo vệ, nhưng `\PostDefencetrue` đang bật | tr. i; `config/metadata.tex:46` | A |
| 2 | **Gán sai câu hỏi nghiên cứu:** mục Equal-Budget Retrospective Prioritisation ghi "(RQ5, usefulness)". Theo §2.3 và §4.8.4, replay thuộc **RQ6** | tr. 63; `chapters/sections/prioritization-methods.tex:3` | A |
| 3 | **Mâu thuẫn về model đang phục vụ:** §4.7.5 viết "the served model is unchanged", nhưng chính §4.7.5 (tr. 135), §3.2.7, §4.14.5 và Kết luận đều nói LoRA-D đang phục vụ bản cài local của tác giả | tr. 134; `chapters/sections/transfer-refit.tex:163` | A |
| 4 | **Câu cụt mở đầu Ch.4:** §4.1 bắt đầu bằng "To assess reproducibility … and to plan verification that …" và không có mệnh đề chính | tr. 97; `chapters/04-testing-evaluation.tex:7` | A |
| 5 | **Còn câu tiến độ:** "the Vietnamese wording of some new limitation labels still awaits the author's review" | tr. 165; `chapters/04-testing-evaluation.tex:578` | A |
| 6 | **Hiệu năng chỉ đo trên bản phát hành đầu** (Table 4.33). Luận văn tự ghi các số này "do not describe its performance" cho bản cuối. Đây là lỗi B-7 cũ, chưa sửa | tr. 162–166 | A (nhóm A rubric) |
| 7 | **Ch.2 gần như không có lý thuyết kỹ thuật phần mềm:** §2.5 chỉ có 5 dòng; không có tài liệu nào về kiến trúc web, REST, hàng đợi, RBAC, kiểm thử, bảo mật | tr. 47; mục Tham khảo | A (nhóm A, B rubric) |
| 8 | **Tóm tắt tiếng Việt vẫn dùng dấu chấm thập phân** ("0.4336", "53.62%"). Đây là lỗi A-7 cũ, mới sửa phần phân cách nghìn | tr. xxi | B |

---

## 1. Theo tiêu chí chính thức của học phần (CT553H.pdf, mục 10)

### A. Kỹ năng – kết quả phát triển ứng dụng (40%)

| Tiêu chí con | Đánh giá | Bằng chứng / nhận xét |
| --- | --- | --- |
| Phân tích yêu cầu | **Mạnh** | 19 use case chia 4 gói, mỗi gói có sơ đồ riêng (Hình 1.1–1.5). Có bảng đặc tả đủ trường. Yêu cầu phi chức năng có chỉ tiêu số (p95 300 ms, 1,5 s). Ma trận quyền Table 1.20 phân biệt 401/403/404 có lý do |
| Thiết kế | **Mạnh** | Kiến trúc (Hình 3.8), tuần tự job và import (Hình 3.9, 3.11), máy trạng thái (Hình 3.10), CDM → LDM → PDM sinh từ ORM và migration (Table 3.4–3.5, Phụ lục B.8). Lý do chọn công nghệ ở §3.4.3 còn mỏng: chỉ 2 đoạn, không so sánh phương án thay thế |
| Cài đặt | **Mạnh** | 33 bảng, 13 migration, 78 operation. Hàng đợi dùng compare-and-set, kèm lease và ràng buộc unique chống trùng (§3.4.1). Đây là chi tiết kỹ thuật có giá trị cho hội đồng |
| Đảm bảo chất lượng, kiểm thử | **Đạt → Mạnh** | Có truy vết UC → FR → test (Table 4.30). Có 11 ca back-to-back và 9 ca parity LoRA-D. 563/582/543 ca backend, 319 ca giao diện, ma trận 79 route × 7 actor, fuzz và property test, rà bảo mật tìm ra 2 lỗi thật. **Thiếu:** hiệu năng của bản cuối (mục 0, #6); chưa có người dùng ngoài tác giả; chưa có lượt kiểm bằng trình đọc màn hình |
| Quản lý dự án | **Cần sửa** | Không có mục nào về kế hoạch, mốc thời gian, quy trình làm việc hay quản lý phiên bản. Mẫu Khoa không bắt buộc, nhưng đề cương liệt kê "project management" là tiêu chí chấm và CLO3 là "Make and perform the plan". Có thể thêm nửa trang vào §5 Mở đầu (quy trình nghiên cứu) hoặc §4.11.1 |
| Sản phẩm chạy được | **Đạt** | Chạy local, có Phụ lục A hướng dẫn cài đặt và sử dụng. Bản công khai chưa triển khai; luận văn ghi rõ điều này |

### B. Kiến thức – viết khoa học (40%)

| Tiêu chí con | Đánh giá | Bằng chứng / nhận xét |
| --- | --- | --- |
| Bài toán, động lực | **Mạnh** | §1.3 Mở đầu định nghĩa ΔPSI bằng công thức và phân biệt rõ với các bài toán gần (độ bền gấp, half-life) |
| Lịch sử giải quyết vấn đề | **Đạt** | §2.1–2.2 khoảng 2,5 trang, nhóm theo ba mạch. Còn thiếu so sánh định lượng với công trình gần nhất, kể cả khi chỉ nói được là "không so sánh được" (có ở §4.9.4) |
| Cơ sở lý thuyết | **Mạnh (sinh học, học máy) / Cần sửa (kỹ thuật phần mềm)** | Ch.2 giải thích UPS, GPS, PSI, pLM, LoRA, đánh giá và hiệu chỉnh xác suất rất tốt, kèm 10 hình tự vẽ. Phần kỹ thuật phần mềm (§2.5) gần như trống, như mục 0, #7 |
| Áp dụng toán / thống kê | **Mạnh** | Nested CV, bootstrap theo nhóm, Bonferroni cho họ so sánh khai báo trước, Spearman–Brown, sàn đo lường (§4.7.2) |
| Kết quả, kết luận, hướng phát triển | **Mạnh về nội dung / Đạt về trình bày** | Mỗi RQ mở bằng "Answer". Kết quả âm được giữ (gt5, Koren, tile-label). Kết luận theo RQ và có đoạn kỹ năng. Nhưng xem mục 4 và 5 về độ dày đặc |
| Trích dẫn | **Đạt** | 37 mục, có DOI. Nhận xét chi tiết ở mục 4.4 |
| Văn phong | **Đạt** | Tiếng Anh đúng ngữ pháp, nhất quán. Nhưng câu dài và rào đón nhiều; chi tiết ở mục 4 |

### C. Thái độ & trình bày (20%)

| Tiêu chí con | Đánh giá | Nhận xét |
| --- | --- | --- |
| Trình bày rõ, dễ hiểu (trong báo cáo) | **Đạt** | Bố cục rõ, có tóm tắt đầu mục. Khó đọc ở Ch.4A và ở các hình xoay ngang (mục 6) |
| Sáng tạo, đóng góp | **Mạnh** | §6 Mở đầu nêu đóng góp kèm số mục, đồng thời ghi rõ điều **không** khẳng định |
| Thái độ, trung thực | **Mạnh** | Ghi rõ T đã từng xem, kết quả âm, giới hạn L1–L10. Có thể *quá* nhiều, xem mục 4.2 |

---

## 2. Theo mẫu luận văn của Khoa

| Phần mẫu | Có | Ghi chú |
| --- | --- | --- |
| Bìa chính, bìa phụ | ✓ | Đúng khối chữ viết hoa |
| Trang xác nhận chỉnh sửa | ⚠ | **Không nên in trước bảo vệ** (mục 0, #1) |
| Nhận xét GVHD, Lời cảm ơn, Cam kết | ✓ | Trang cam kết trống 49% phía dưới, chấp nhận được vì là biểu mẫu ký |
| Mục lục, Danh mục hình, Danh mục bảng, Thuật ngữ | ✓ | Mục lục 8 trang, sâu 4 cấp ở §1.2 (1.2.1.1…). Thuật ngữ đã có W5-D, LoRA-D |
| Tóm tắt, Abstract | ✓ | Mỗi bản 1 trang; Tóm tắt đứng trước Abstract như mẫu |
| Phần giới thiệu, 7 mục | ✓ | Mẫu tách 4.1/4.2 (đối tượng / phạm vi) và 5.1–5.3 (quy trình / công nghệ / công cụ); bản này gộp mỗi nhóm thành một mục. Chấp nhận được, nhưng **§5 "Research Process and Technologies" chỉ có 1 đoạn**, còn mỏng so với mẫu |
| Ch.1 Mô tả bài toán | ✓ | Đủ chức năng, NFR (thêm Usability), ràng buộc |
| Ch.2 Cơ sở lý thuyết | ✓ | Thiếu lý thuyết kỹ thuật phần mềm |
| Ch.3 Thiết kế và cài đặt | ✓ | Đủ tổng quan, kiến trúc, dữ liệu, chức năng. Có thêm Part A (phương pháp nghiên cứu), hợp lý với đề tài |
| Ch.4 Kiểm thử và đánh giá | ✓ | Part B theo đúng dàn mục kiểm thử của mẫu (4.10–4.13). Các mục 4.11.3–4.11.5 rất ngắn (1–2 câu) vì chỉ có một người làm, chấp nhận được |
| Kết luận (kết quả, hạn chế, hướng phát triển) | ✓ | |
| Tài liệu tham khảo, Phụ lục | ✓ | |
| Header/footer (tên đề tài, tên – MSSV, số trang) | ✓ | Header dùng tên rút gọn "EFFECTS OF SINGLE-RESIDUE MUTATIONS ON PSI" |
| Đánh số phương trình theo chương | ⚠ | Phương trình ở Mở đầu đánh số **(0.1)** (tr. 2), lạ với người đọc. Nên bỏ số hoặc đánh theo phần |

---

## 3. Theo quy tắc nội bộ của repo

| Quy tắc | Kết quả |
| --- | --- |
| `make all/check`, float, layout | PASS / 0 chặn (lượt này chạy float và layout; `make check` không chạy lại) |
| RS-1 (Q-11/Q-12) | 0 chặn. Các cảnh báo còn lại là thuật ngữ ứng dụng. **Công cụ không bắt được** mục 0, #5 ("still awaits") |
| Giới hạn L1–L10, kết quả âm gt5 | Giữ đúng: Table 4.21, §4.7.5, Kết luận §1.1 và §2 |
| "Chưa triển khai" bản công khai | Giữ đúng ở Mở đầu, Ch.1, Ch.3, §4.14.5, Kết luận |
| G2/G3 | Không thấy câu nào nói đóng G2/G3 |
| Trạng thái các lỗi A-1…A-10 của bản rà 30/11 | A-1 ✓, A-2 ✓, A-3 ✓ (còn nặng số), A-4 ✓ một phần (37 mục, chưa có tài liệu kỹ thuật phần mềm), A-7 ✗ (thập phân), A-8 ✓, A-9 ✓, A-10 ✓ (còn #5). A-5 và A-6 (ảnh model card, ảnh giao diện) chưa kiểm lại từng ảnh |
| B-7 hiệu năng bản cuối | ✗ chưa đo lại |

---

## 4. Từ ngữ và câu văn

### 4.1 Ưu điểm
- Ngữ pháp tiếng Anh tốt. Thuật ngữ nhất quán theo bảng thuật ngữ. Chính tả Anh–Anh thống nhất (prioritise, generalisation).
- Nhiều câu mở mục tốt: "Answer." đầu mỗi RQ; khối "Purpose / Flow / Limits" ở §3.2.

### 4.2 Rào đón lặp quá mức
Một ý giới hạn được nói lại ở hầu như mọi đoạn và mọi chú thích hình. Đếm trên toàn văn:

| Cụm | Số lần |
| --- | --- |
| "rather than" | 73 |
| "descriptive" | 28 |
| "post-hoc" | 16 |
| "not independent" | 15 |
| "does not establish" | 13 |
| "inspected" | 12 |
| "examined in earlier (work)" | 9 |
| "independent external validation" | 9 |

Ví dụ: ý "T đã từng được xem nên đây là post-hoc, không phải kiểm định độc lập" xuất hiện trong chú thích Hình 3.1,
3.2, 3.4, 3.7, trong ba khối "Limits" ở §3.2, ở §4.7.5 (hai lần), Table 4.21, Threats to validity và Kết luận.
Hội đồng sẽ đọc thấy ý này là **phòng thủ**, và đoạn văn khó theo dõi.
**Đề xuất:** nói đầy đủ một lần ở §4.2.3 (Evaluation Populations) và một lần ở Table 4.21. Ở các chỗ khác chỉ cần
gọi tên ngắn ("post-hoc transfer, Section 4.2.3"). Chú thích hình chỉ mô tả hình.

### 4.3 Câu khó hiểu, cụm từ kỳ cục (ví dụ)

| Vị trí | Câu hiện tại | Vấn đề |
| --- | --- | --- |
| tr. 2 | "the last source is cited here as the inspected 2025 preprint" | "inspected" là ngôn ngữ nhật ký kiểm tra; nên viết "cited as the 2025 preprint" |
| tr. 38 | "Two wild-type PSI values of a tile must not be confused: the intrinsic WT PSI of this definition, the reference of a saturation or scanning experiment, and the screen PSI…" | Nói "hai" nhưng liệt kê như ba; nên tách thành hai câu, mỗi câu một đại lượng |
| tr. 51 | "Nor is the approximately 0.9-PSI offset observed between the peptidome screen and intrinsic WT measurements an offset between scanning and saturation mutation labels." | Đảo ngữ kép, phủ định kép |
| tr. 37 | "The inspected processing code uses…" | Như trên; "the processing code of [7] uses…" |
| tr. 97 | §4.1 câu cụt | mục 0, #4 |
| tr. 165 | "A further 1 defect was found…" | Viết "One further defect…" |
| tr. 134 | "The limitations of Table 4.21 are part of that claim rather than qualifications added to it." | Ý hay nhưng trừu tượng; người ngoài ngành khó hiểu |
| Tham khảo [9], [13] | "cited version inspected"; "repository snapshot inspected 6 November 2026, 2026" | Năm bị lặp; "inspected" không phải trường thư mục chuẩn |

### 4.4 Tài liệu tham khảo
- Tăng từ 23 lên 37 mục, có DOI. Đây là cải thiện rõ.
- **Thiếu hẳn tài liệu kỹ thuật phần mềm:** FastAPI, React, PostgreSQL, Docker, kiến trúc REST, chuẩn kiểm thử
  (IEEE 829 / ISO/IEC/IEEE 29119), OWASP ASVS, WCAG 2.1, Argon2 (RFC 9106). Luận văn nhắc các tên này nhưng không trích.
  Với ngành Kỹ thuật phần mềm, đây là điểm hội đồng dễ hỏi.
- Bốn mục trích bản preprint dù đã có bản chính thức: Meier 2021 (NeurIPS 2021), ProteinGym (NeurIPS 2023
  Datasets & Benchmarks), Guo 2017 (ICML 2017), PyTorch (NeurIPS 2019). Nên tra DOI/proceedings bản chính thức
  (tip-report N-8) rồi thay.
- [37] GEO GSE240610 không có năm hay ngày truy cập.

### 4.5 Tóm tắt tiếng Việt
- Dấu thập phân vẫn là dấu chấm (mục 0, #8).
- Đã bớt trộn tiếng Anh so với bản 30/11. Còn: "reporter peptide", "fold", "validation", "ridge", "wet lab".
  Nên in nghiêng các từ giữ nguyên tiếng Anh, hoặc Việt hoá ("tập kiểm định").

---

## 5. Luồng logic trình bày

### 5.1 Điểm mạnh
- Mạch chung rõ: Mở đầu (RQ1–RQ6) → Ch.3A (vì sao thiết kế như vậy, Table 3.1) → Ch.4A (mỗi RQ một mục, mở bằng
  câu trả lời) → §4.9 (bảng tổng hợp RQ, Discussion theo RQ) → Kết luận theo RQ. Hình 3.3 nối mỗi RQ với phép so
  sánh và mục báo cáo. Đây là xương sống tốt.
- Ch.1 → Ch.3B → Ch.4B nối bằng mã UC/FR và Table 4.30.

### 5.2 Chỗ làm gãy mạch hoặc khó theo dõi

| # | Vấn đề | Đề xuất |
| --- | --- | --- |
| L-1 | **Mỗi RQ trộn hai quần thể** (91 peptide với AUROC, full-PSI với MAE), lại theo thứ tự thời gian: "on the restricted benchmark first and on the full-PSI population second" (tr. 97). Người đọc phải đổi thước đo giữa các tiểu mục. RQ1 và RQ2 mỗi RQ có 5–7 tiểu mục | Để kết quả full-PSI (thước đo chính) lên trước; benchmark 91 peptide thành tiểu mục "Earlier restricted benchmark" ở cuối mỗi RQ, hoặc dồn sang phụ lục. Hoặc ít nhất mở mỗi tiểu mục bằng một nhãn quần thể in đậm |
| L-2 | **§4.2.5 Scope and Integrity** toàn chi tiết kiểm toán nội bộ (4 278 tham chiếu, 5,77 GB, 76 nguồn, một tệp tái tạo hash sau khi dựng lại line-ending) | Rút còn 3–4 câu; phần còn lại đưa sang Phụ lục B |
| L-3 | **Mâu thuẫn "served model unchanged"** (mục 0, #3) làm người đọc nghi ngờ mạch §4.7.5 → §3.2.7 | Sửa câu ở tr. 134 thành "the built-in default and the public configuration still serve the ridge" |
| L-4 | **Gán sai RQ** ở §3.2.6 (mục 0, #2) | Sửa thành RQ6 |
| L-5 | §4.9.5 *Reproducibility* chỉ có các câu chung chung, không chỉ ra nơi lấy mã/dữ liệu | Trỏ tới Phụ lục A.4 và B.1, nêu cụ thể cần gì để chạy lại |
| L-6 | Kết luận §1.1 còn nhiều số lặp lại từ Abstract (0.4336, 0.4078, 0.3650, 0.3470, −0.0405, −0.0522, 0.0152, 1 260/1 087/229.9, 39.1 s…) | Mỗi RQ giữ 1 số then chốt, phần còn lại trỏ về Ch.4 |
| L-7 | Kết luận viết "the same source does not transfer to the other designs" về nhãn scanning. Ch.4 (§4.3.5, §4.5) chỉ nói ridge thêm scanning giảm MAE rất ít và không xác lập được lợi thế; phần "không hiệu quả" là của nhãn tile, một nguồn khác | Kiểm lại cho khớp với §4.5, tránh nói mạnh hơn bằng chứng |
| L-8 | Ch.2 kết thúc bằng §2.5 dài 5 dòng; Ch.3B dùng nhiều khái niệm (REST contract, compare-and-set, lease, RBAC, migration, CSP) chưa được giới thiệu ở Ch.2 | Mở rộng §2.5 khoảng 1,5–2 trang lý thuyết kỹ thuật phần mềm, có trích dẫn |

---

## 6. Hình thức của PDF

### 6.1 Khoảng trắng
Công cụ báo 14 trang có khoảng trống hơn ⅓ vùng chữ. Phân loại sau khi xem ảnh:

| Trang (số in) | Trống | Nhận định |
| --- | --- | --- |
| iv (Cam kết), xiii, xvi (cuối danh mục), 9 (cuối Mở đầu), 33 (cuối Ch.1), 96 (cuối Ch.3), 153 (cuối Ch.4A), 166 (cuối Ch.4), 204 | 35–80% | **Hợp lệ:** cuối chương, cuối danh mục hoặc biểu mẫu |
| **73** | 35% | Hình 3.10 bị đẩy sang trang sau. Có thể thu nhỏ hình hoặc đặt sớm hơn một đoạn |
| **78** | 37% | Table 3.4 trôi sang tr. 79; có thể cho phép bảng tách hoặc đặt trước đoạn cuối §3.5.3 |
| **147** | 46% | Table 4.29 (bảng RQ) chia 3 trang; cột hẹp nên mỗi trang trống phần dưới và phần bên phải (xem 6.2) |
| 195, 201 (Phụ lục B.8) | 35–37% | Sơ đồ nhỏ đặt một mình một trang |

### 6.2 Bảng
- **Bảng use case (Table 1.1–1.19, tr. 13–30):** 19 bảng nhỏ, hầu hết **bị tách sang trang sau chỉ với 2–4 dòng**
  kèm "(continued)". Mắt phải nhảy trang liên tục; 18 trang của §1.2 trông vụn. Cách sửa: cho phép mỗi bảng UC đẩy
  nguyên sang trang mới khi chỉ còn ít dòng (dùng `\needspace`, hoặc bảng không tách nếu ngắn hơn nửa trang). Bản rà
  30/11 đề xuất gộp UC-14…19 (B-3), chưa làm.
- **Table 4.29 (tr. 146–148):** ba cột hẹp, chữ xuống dòng nhiều, kéo dài 3 trang, bỏ phí khoảng nửa bề rộng trang.
  Cho cột rộng hết khối chữ thì bảng gọn lại khoảng 1,5 trang.
- **Table 4.30 (tr. 157–159):** mã test ở dạng danh sách dài ("ANN-01; API-01, 31; BATCH-06…"); khó đọc nhưng chấp
  nhận được vì là bảng truy vết.
- Bảng số Ch.4 (4.12, 4.13, 4.17–4.20): định dạng booktabs, nhất quán. Một số bảng dùng dấu trừ ASCII "-0.0405"
  (Table 4.18) trong khi chỗ khác dùng dấu trừ toán "−". Nên thống nhất.

### 6.3 Hình
- **Năm hình xoay ngang cả trang:** Hình 3.1, 3.2, 3.5, 3.7 (tr. 54–62) và Hình 3.12 (tr. 76). Người đọc phải xoay
  sách 5 lần trong 22 trang. **Hình 3.1 chữ rất nhỏ** khi in (xem ảnh render tr. 54), nhiều chữ, trái với tiêu chí "ít chữ,
  chữ to". **Hình 3.12** (mô hình dữ liệu khái niệm) chữ nhỏ và nhiều khoảng trống trong hình. Đề xuất: Hình 3.1
  chỉ giữ ba khối (a), (b), (c) với 1–2 dòng mỗi khối, vì chi tiết đã có ở Hình 3.2, 3.5, 3.7; Hình 3.12 thử bố cục
  đứng.
- **Phụ lục B.8 (tr. 193–204):** 12 trang sơ đồ LDM/PDM đặt nhỏ giữa trang, nhiều chỗ chữ khó đọc khi in. Có thể
  phóng to mỗi sơ đồ hết khối chữ, hoặc ghép hai sơ đồ nhỏ một trang.
- Hình tự vẽ ở Ch.2 (Hình 2.1–2.10): rõ, chú thích đầy đủ, ghi nguồn "Original schematic, informed by…". Điểm cộng.
- Ảnh giao diện (Hình 3.15–3.19, Phụ lục A): rõ ở cỡ in. Lượt này không kiểm lại nội dung từng ảnh (A-5, A-6).

### 6.4 Chỗ khó đọc nhất (xếp theo mức độ)
1. **Ch.4A §4.3–4.4** (tr. 104–116): mỗi đoạn 4–8 con số kèm khoảng tin cậy, hai quần thể xen nhau. Ví dụ đoạn đầu
   tr. 107 có gần 20 con số.
2. **Chú thích Hình 3.1–3.7:** 3–5 dòng, lặp ý giới hạn.
3. **§3.2.6** (tr. 63–65): định nghĩa replay chính xác nhưng dày đặc (hash tie-break, seed 1729, seed gốc 20261107,
   SHA-256). Hội đồng ngành Kỹ thuật phần mềm khó theo. Phần seed và tie-break nên đưa sang phụ lục.
4. **§4.2.5** (tr. 103–104): chi tiết kiểm toán (L-2).

---

## 7. Danh sách sửa đề xuất, theo thứ tự ưu tiên

| Ưu tiên | Việc | Ước lượng |
| --- | --- | --- |
| 1 | Tắt trang Revision Confirmation cho bản nộp trước bảo vệ (`\PostDefencefalse`), nếu mẫu nộp của Khoa không yêu cầu khác. **Cần Trọng xác nhận** | 1 phút |
| 2 | Sửa RQ5 → RQ6 (§3.2.6); sửa "served model is unchanged" (§4.7.5); sửa câu cụt §4.1; bỏ câu "still awaits…" (§4.14.5); "A further 1 defect" | 30 phút |
| 3 | Tóm tắt: thập phân phẩy, in nghiêng thuật ngữ tiếng Anh | 30 phút |
| 4 | Mở rộng §2.5 thành lý thuyết kỹ thuật phần mềm (kiến trúc client–server/REST, hàng đợi bền, RBAC, mô hình kiểm thử, bảo mật web, WCAG), thêm 6–10 trích dẫn tra theo DOI/URL chuẩn | 0,5–1 ngày |
| 5 | Thêm nửa trang quy trình / kế hoạch thực hiện (mốc, công cụ quản lý, Git) cho tiêu chí quản lý dự án | 1–2 giờ |
| 6 | Đo lại hiệu năng trên bản cuối (Table 4.33), hoặc ít nhất chuyển nhận xét vào bảng như giới hạn đã biết | 2–4 giờ |
| 7 | Giảm rào đón: nói giới hạn T một lần, gọn chú thích Hình 3.1–3.7 | 2–3 giờ |
| 8 | Bố cục: bảng UC không tách vụn; Table 4.29 dùng hết bề rộng; Hình 3.1 rút gọn chữ; phóng to sơ đồ Phụ lục B.8 | 0,5 ngày |
| 9 | Ch.4A: để full-PSI trước trong mỗi RQ, rút §4.2.5, đưa chi tiết seed/hash sang phụ lục | 0,5–1 ngày |
| 10 | Thay 4 trích dẫn preprint bằng bản chính thức; bổ sung năm cho [37]; sửa trường "inspected" ở [9], [13] | 1 giờ |

Sau khi sửa: chạy `make -C report all` và `check`, `check_float_references.py`, `check_layout.py`,
`check_submission_text.py --pdf`, xem lại các trang đổi ở cả hai bản, rồi lập biên bản validation mới.
Việc build thành công **không** đồng nghĩa nghiệm thu nghiên cứu.
