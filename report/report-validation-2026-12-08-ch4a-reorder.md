# Biên bản sắp lại Ch.4A và giảm rào đón — 08/12/2026

Làm theo yêu cầu của Trọng cùng ngày: *"chỉ giảm rào đón lặp lại và sắp xếp lại Ch.4A"*, ứng với mục 4.2, L-1, L-2,
L-5 của [thesis-evaluation-2026-12-08.md](thesis-evaluation-2026-12-08.md). Lượt này nối tiếp
[report-validation-2026-12-08-evaluation-fixes.md](report-validation-2026-12-08-evaluation-fixes.md).

- Không thay đổi số liệu nào: mọi con số vẫn là macro sinh từ JSON.
- Không xoá kết quả nào. Đoạn văn chỉ được chuyển chỗ, thêm câu nối, hoặc bỏ các câu lặp lại một giới hạn đã nêu đầy đủ ở chỗ khác.
- Giới hạn L1–L10 (Table 4.21), kết quả âm ở tầng WT PSI > 5, mục Threats to validity, Abstract, Tóm tắt và Kết luận giữ nguyên.
- Chưa commit.

**Khác với quyết định 22/11:** `rq-structure-decision-2026-11-22.md` §4 đề xuất trong mỗi RQ trình bày benchmark giới hạn
trước, full-PSI sau. Lượt này đảo thứ tự đó theo yêu cầu mới của Trọng. Bộ câu hỏi RQ1–RQ6 (phương án A) không đổi.

## 1. Sắp lại Ch.4A

| RQ | Thứ tự mới | Câu thay đổi |
| --- | --- | --- |
| RQ1 | full-PSI (Coverage on the Full-PSI Population; Coverage and Label-Quality Controls) → benchmark giới hạn (learning curve, số cụm, ngưỡng) | Đoạn *Populations*; thêm một câu mở đầu khối giới hạn ("The restricted benchmark tests only peptides with PSI_WT ≤ 3.0.") |
| RQ2 | full-PSI (Heads; Nine-Checkpoint; Context and Encoding Controls) → benchmark giới hạn (Direct Learning; Degformer; Interaction Designs; Representation and Context) | Đoạn *Populations*; thêm câu mở khối giới hạn; "matched neural-head experiment below" → "neural-head experiments" (chữ "below" không còn đúng); "motivated the matched pointwise/CNN control in the full-PSI study" → trỏ nhãn mới `sec:res-heads-fullpsi` |
| RQ3 | full-PSI scanning → scanning trên benchmark giới hạn → tile labels | Đoạn *Populations* |
| RQ4, RQ5 | Không đổi (chỉ có một quần thể) | — |
| RQ6 | three-class calibration → footprint → equal-budget replay → hiệu chuẩn ridge trên benchmark giới hạn (xuống cuối) | Đoạn *Populations*; nêu rõ ridge này là model mặc định của ứng dụng |

- Câu dẫn Part A (§4.1) đổi thành "on the full-PSI development population and its primary metric first, and on the
  earlier restricted benchmark second".
- Thêm hai nhãn ở §3.1 (`sec:why-coverage`, `sec:why-controls`) để đoạn *Populations* trỏ về lý do thiết kế.
- Mọi nhãn cũ giữ nguyên. Số hình và bảng của Ch.4 tự đánh lại theo thứ tự mới; `check_float_references.py` PASS.

**§4.2.5 Scope and Integrity (L-2):** hai đoạn kiểm toán chi tiết (4 278 tham chiếu, 5,77 GB, 76 nguồn ghim, kiểm 41
recipe, 88 dòng) được **chuyển nguyên văn** sang mục mới Phụ lục **B.5 Integrity of the Recorded Campaign**
(`sec:campaign-integrity`). §4.2.5 còn đoạn phạm vi và một đoạn tóm tắt 6 câu, trỏ sang phụ lục. Đoạn tóm tắt ghi
"no unexplained mismatch", vì một tệp nguồn chỉ khớp hash sau khi dựng lại line-ending, như đã ghi trong phụ lục.

**§4.9.5 Reproducibility (L-5):** viết lại. Đoạn mới trỏ cụ thể tới Phụ lục A.4 (chạy lại pipeline), B.1 (mã và dữ
liệu, thêm nhãn `sec:code-availability`) và B.5 (kiểm toán), và nói rõ đây là tái lập tính toán, không phải lặp lại
thí nghiệm.

## 2. Giảm rào đón lặp lại

Giới hạn "T đã từng được khảo sát nên đây là post-hoc transfer, không phải kiểm định độc lập bên ngoài" được nêu đầy
đủ ở hai chỗ: §3.2.5 (phương pháp) và §4.2.3 (đoạn quần thể đánh giá, có thêm câu "later sections refer to this
boundary rather than restating it"). Các chỗ lặp lại được rút gọn hoặc đổi thành tham chiếu:

| Vị trí | Trước | Sau |
| --- | --- | --- |
| Chú thích Hình 3.1 | câu giới hạn đầy đủ | "(post-hoc transfer, Section 3.2.5)" |
| Chú thích Hình 3.2 | "T, examined in earlier work, shares no group with W" | "T shares no group with W" |
| Chú thích Hình 3.7 | câu giới hạn đầy đủ | bỏ |
| §3.2.3 *Limits* | "…and T is a previously examined same-laboratory source" | bỏ vế này (thân §3.2.3 vẫn nêu) |
| §3.2.5 *Limits* | nhắc lại giới hạn T | "T carries the post-hoc boundary stated above" |
| §4.7.4 cuối | "previously explored… do not demonstrate independent external validity or clinical utility" | "carries the post-hoc boundary of Section 4.2.3; these results do not show clinical utility" |
| §4.7.5 *Protocol* | hai câu giới hạn + "repeated with every claim below" | một câu trỏ §4.2.3 và L1 của Table 4.21 |

Giữ nguyên có chủ đích:
- Câu ghi chú trong bản vẽ Hình 3.4 (`assets/figures/nested-evaluation.tex`), để không phải sửa hình.
- Mục Threats to validity, Table 4.21, Discussion, Kết luận và Abstract, vì đây là các chỗ tổng hợp.

## 3. Kiểm tra (bản cuối)

| Bước | Kết quả |
| --- | --- |
| `make -C report all` | PASS cả hai bản; references resolved; không overfull |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: 69 hình, 75 bảng, cả hai bản |
| `check_layout.py` | 0 chặn, 0 tràn lề, 0 float cắt đoạn; 19 trang trống hơn ⅓ |
| `check_submission_text.py --pdf` | 0 chặn, 43 cảnh báo, 99 ngoại lệ (các ngoại lệ đã có, khớp thêm vì văn bản dịch trang) |
| Xem ảnh | Thu nhỏ Ch.4A (PDF 125–154): thứ tự mục khớp mục lục, hình và bảng nằm cạnh lần dẫn |

**Trang trống hơn ⅓ đã thay đổi so với lượt trước:**
- Mới, giữ lại:
  - tr. 71 (PDF 95, 35%): Hình 3.10 cùng một đoạn chữ; Hình 3.11 cao hơn phần còn lại. Đây cũng là mức đã ghi trong bản đánh giá đầu.
  - tr. 190 (PDF 214, 45%): sơ đồ Phụ lục B.8, phần Trọng đã chấp nhận.
- Không còn: tr. 149 (cuối Ch.4A) và tr. 162 (cuối Ch.4), nhờ §4.2.5 ngắn lại và phần chữ dịch trang.

**Số trang:** 225 (không đổi).

**SHA-256:**
- `build/content/content.pdf`: `59f0b17b38fd1dc3c3ca48273ff1d2085b499811047d9243f7c3ecf9cc8250fd`
- `build/content-twoside/content.pdf`: `f6d06843b9d1eb2687c6bcca5db5bc8b10baebdafcd53517a38d6f4c6cebdfa4`

Ba validator lịch sử (`validate_*_report.py`) không chạy lại trong lượt này; lượt trước chúng đã FAIL ở những đầu vào
không bị sửa. Build thành công không đồng nghĩa nghiệm thu nghiên cứu.
