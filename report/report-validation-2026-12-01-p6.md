# Biên bản rà độc lập theo vai (P6) — 01/12/2026

Bước 6.1–6.4 của [prompt-review-fixes-2026-11-30.md](prompt-review-fixes-2026-11-30.md) §P6, chạy trên bản đã thực
hiện xong [revision-plan-2026-11-30.md](revision-plan-2026-11-30.md) (biên bản trước:
[report-validation-2026-12-01-c1c2.md](report-validation-2026-12-01-c1c2.md), 191 trang, hash một mặt
`5a8c2f5c…a516`). Đây là **kiểm hình thức và rà bản thảo**, không phải nghiệm thu nghiên cứu;
`development_not_gate_closure` giữ nguyên. Không sửa `system/`, `research/`, `presentation/`, `data/`,
`reportTemplate/`. Không commit.

## 6.1 Kiểm xác định (trước khi rà)

`make all` exit 0, `make check` PASS, float PASS, layout 0 chặn, RS-1 0 chặn, snapshot 0 macro mất. Grep sáu câu
giới hạn bắt buộc trên PDF đều còn.

## 6.2 Bốn lượt rà độc lập

Bốn agent mới, không mang ngữ cảnh viết, mỗi agent một vai, chỉ đọc, chỉ báo lỗi kèm trang và trích nguyên văn.
Đầu vào: bản dựng một mặt và văn bản tách theo trang. Tổng **106 phát hiện**: hội đồng 20, người ngoài ngành 24,
biên tập 35, Khoa 27.

Ba agent báo rằng harness chặn chúng ghi tệp báo cáo, nên nội dung được trả về dạng văn bản và tổng hợp tại đây.

## 6.3 Xử lý phát hiện

### A. Đã sửa trong lượt này (34 mục)

| # | Vai | Phát hiện | Xử lý |
| --- | --- | --- | --- |
| 1 | biên tập, hội đồng | Hình 3.3 in `scored once (17 Nov)` — ngày thực hiện trong thân bài (Q-11) | Bỏ ngày, giữ "scored once" |
| 2 | biên tập, ngoài ngành | Văn xuôi dẫn `limitation L3`, `(L4, L8)` nhưng bảng đánh số 1–10 (Q-12 + sai tham chiếu) | Dẫn theo thứ tự hàng của `tab:transfer-limits` |
| 3 | biên tập | Chú thích bảng in `The retired share-link requirement FR-20 is not listed.` (Q-12) | Bỏ câu |
| 4 | biên tập | Chú thích Hình 3.3 kể lịch sử sửa hình ("replaces an earlier diagram") | Bỏ mệnh đề |
| 5 | biên tập | `LoRA B`/`LoRA D` thiếu gạch nối trong Bảng 4.14 | Sửa generator → `LoRA-B`/`LoRA-D` |
| 6 | biên tập | Bảng 4.14–4.17 dùng dấu nối ASCII thay dấu trừ | Sửa generator: `f()` bọc `tex_minus` |
| 7 | biên tập | Bảng B.7 dùng `AUC+`/`AUC−` còn thân bài dùng `AUROC+`/`AUROC−` | Đổi tiêu đề cột trong generator |
| 8 | biên tập | Biến thể cấm `held source` / `held-source` (8 tệp, kể cả glossary và hình) | Đổi hết thành `held-out source` |
| 9 | biên tập | Ba tên cho cùng một phép đánh giá: `same-budget`, `fixed-budget`, `equal-budget` | Thống nhất `equal-budget` |
| 10 | biên tập | `original test population` / `original AUROC` / `original benchmark domain` | Đổi thành `restricted-benchmark …` |
| 11 | biên tập | `initial` làm định ngữ cho chính công việc của luận văn (5 chỗ) | Đổi thành `restricted-benchmark` hoặc bỏ |
| 12 | biên tập | `a first look at the number of peptides` | Đổi thành `after inspecting how many peptides` |
| 13 | biên tập | `the completed campaign` (văn phong tiến độ) | Đổi thành `the campaign reported here` |
| 14 | biên tập | Tiêu đề 4.7.2 viết hoa `Ridge` giữa tiêu đề | Đổi thành `Fixed W5-D Recipe` |
| 15 | biên tập | Lẫn `artifact` (Anh-Mỹ) với `artefact` (Anh-Anh) | Dùng `artefact` toàn văn xuôi |
| 16 | hội đồng | `made the model worse` trong khi khoảng tin cậy A chứa 0 (`−0.0077 [−0.0163, +0.0006]`) | Đổi thành `did not improve it … left it below the ridge reference` (2 chỗ) |
| 17 | hội đồng | Abstract gọi cả họ chín checkpoint là `A controlled study`, mâu thuẫn với §3.2.2 và §4.4.6 | Tách câu; nói rõ so sánh họ **không** phải phép kiểm có đối chứng về pre-training |
| 18 | hội đồng | Câu trả lời RQ2 dùng `improves` cho khoảng mô tả không hiệu chỉnh đa bội | Đổi thành `suggests a small advantage … descriptive interval without family-wide adjustment` (2 chỗ) |
| 19 | hội đồng | Claim similarity ở Kết luận và Bảng 4.25 rơi mất giới hạn dải identity | Thêm `within the narrow identity range … and for local identity only` (2 chỗ) |
| 20 | hội đồng | Kết luận nêu 17 ca browser mà bỏ điều kiện của §4.14.5 | Thêm "bỏ ca thời gian đáp ứng, ngoài chế độ tài khoản" |
| 21 | hội đồng | RQ5 trong Mở đầu bỏ giới hạn "T đã từng được khảo sát" | Thêm `previously examined` vào chính câu hỏi |
| 22 | hội đồng | Abstract `7.36-point gain` lệch với `percentage points` ở Ch.4 | Dùng `percentage points` |
| 23 | hội đồng | Abstract `not independent external, intact-protein or clinical validation` lược bổ ngữ | Thêm mạo từ cho rõ |
| 24 | hội đồng | Câu "makes the stratum a property of the task" suy ra cơ chế, làm nhẹ giới hạn 3 | Đổi thành `is consistent with … the mechanism remains unidentified` |
| 25 | hội đồng | Tóm tắt dịch "wet-lab benefit" thành "lợi ích thực nghiệm" (nhẹ hơn bản Anh) | Đổi thành "lợi ích thí nghiệm ướt (wet lab)" |
| 26 | ngoài ngành | `W5`/`W3` dùng xuyên suốt mà không định nghĩa trong thân bài | Định nghĩa ký hiệu W$w$ ở Ch.2; thêm dòng glossary |
| 27 | ngoài ngành | Arm A/C/E chỉ định nghĩa ở Phụ lục B.5, 68 trang sau chỗ dùng | Định nghĩa arm A–E ở Ch.2; đổi dòng glossary thành "Training arm A–E" |
| 28 | ngoài ngành | `stratum/strata` dùng mà không nêu bốn ranh giới | Định nghĩa reporting stratum và bốn ranh giới ở Ch.2 |
| 29 | ngoài ngành | `synonymous` (từ di truyền học) không định nghĩa, không có trong glossary | Thêm chú giải tại §2.2.3 |
| 30 | ngoài ngành | `micro` không định nghĩa (chỉ có macro) | Thêm định nghĩa ở §2.4.2 và một dòng glossary |
| 31 | ngoài ngành | `@k` và dấu `(+)/(−)` không giải thích | Thêm giải thích ở §2.4.3 |
| 32 | ngoài ngành | `PCA`, `DOME`, `FiLM`, `VAMP-seq`, `Swiss-Prot` dùng mà không mở ngoặc | Mở ngoặc tại lần dùng đầu |
| 33 | Khoa | Bảng 4.6 và Bảng B.2 không được dẫn trong thân bài | Thêm câu dẫn `Table~\ref{…}` |
| 34 | Khoa | Tên ngắn Bảng 4.4 lệch chủ đề mở đầu của chú thích đầy đủ | Sửa `\caption[…]` |
| 35 | Khoa | Chú thích Bảng 3.5 định nghĩa `Casc.` hai lần | Bỏ một định nghĩa |
| 36 | Khoa | Bảng 4.26 và B.7 không lặp chú thích `(continued)` như 13 bảng khác | Thêm `\caption[]{… (continued)}` vào hai generator |
| 37 | Khoa | Bảng 3.4 và 3.5 (§3.5) in sang mục 3.6 | Chuyển nguồn float về trước §3.6, thêm `\FloatBarrier` |
| 38 | Khoa | Bảng B.3 trôi sang mục B.3 | Thêm `\FloatBarrier` cuối B.2 |
| 39 | Khoa | Hình A.1–A.4 dồn cuối mục, A.4 một mình một trang (62% trống) | Đặt mỗi hình ngay sau đoạn dẫn nó; cảnh báo khoảng trống giảm 22 → 14 |

### B. Không sửa, có lý do

| Vai | Phát hiện | Lý do |
| --- | --- | --- |
| biên tập | 153 cảnh báo chktex W12 và 13 cảnh báo W13 còn lại | Báo nhầm: dấu chấm hết câu theo sau lệnh/ngoặc; W13 là dấu hai chấm hoặc chấm phẩy sau chữ hoa trong tiêu đề, ô bảng và nhãn, không phải hết câu |
| biên tập | Câu dài trên 45 từ (10 câu) và bốn cặp câu lặp giữa Ch.3/Ch.4/Phụ lục | Tách câu và gỡ lặp làm đổi bố cục nhiều chương; để lượt biên tập riêng, không trộn vào lượt sửa lỗi |
| biên tập | `recorded` xuất hiện 58 lần, giọng biên bản | Cùng lý do trên; nhiều chỗ "recorded" mang nghĩa "định trước/ghi nhận trước khi xem số", bỏ sẽ mất nghĩa |
| biên tập | MAE và hiệu MAE in 5 chữ số ở 5 chỗ (−0.00639, −0.01335, +0.00133, −0.02069) | Đổi làm tròn ở generator sẽ đổi số in ra ở nhiều bảng cùng lúc; cần Trọng quyết (xem mục C) |
| biên tập | `seed 20261107` mã hoá ngày | Là giá trị seed thật của một thí nghiệm, đổi số sẽ sai hồ sơ; chỉ đổi được bằng cách diễn đạt |
| ngoài ngành | `screen PSI` và `intrinsic PSI` chưa phân biệt trong Ch.2 | Cần kiến thức nguồn để viết đúng; không tự suy diễn. Chờ Trọng (mục C) |
| ngoài ngành | Ch.1 dùng thuật ngữ trước khi Ch.2 định nghĩa | Thứ tự chương theo mẫu Khoa; sửa bằng cách đổi thứ tự chương là quyết định cấu trúc |
| Khoa | Trang xviii mục lục chỉ có một dòng | Phân trang mục lục do LaTeX sinh; ép dồn sẽ phải can thiệp khoảng cách, trái quy tắc bố cục |
| Khoa | Hình A.1 và A.4 chữ trong ảnh nhỏ | Chụp lại ảnh cần chạy stack ứng dụng theo quy trình QĐ-5; ngoài phạm vi lượt này |
| Khoa | Hình 3.12 ảnh bị cắt ở cạnh dưới | Cùng lý do: cần chụp lại |
| hội đồng | Bốn câu hỏi hội đồng sẽ hỏi (chọn mô hình, rò rỉ, cỡ mẫu hiệu dụng, đa bội, kiểm thử một người) | Luận văn đã nêu các giới hạn này; đây là câu hỏi bảo vệ, không phải lỗi văn bản |

### C. Chờ Trọng quyết (không tự sửa)

**Cấu trúc và mẫu Khoa**

1. **Trang *Thesis Revision Confirmation*** in sẵn "The thesis has been revised in accordance with the Committee's
   comments" và ngày báo cáo, trong khi hội đồng chưa họp. Khoa xếp mức *chặn nộp*. Phương án: bỏ trang khỏi bản
   nộp trước bảo vệ, hoặc để trống dòng kết luận.
2. **Vị trí Abstract/Tóm tắt**: hiện đặt trước Mục lục; mẫu Khoa đặt sau bảng thuật ngữ và để TÓM TẮT trước
   ABSTRACT. Khoa xếp mức *chặn nộp*.
3. **Tên đề tài trên bìa** đang viết kiểu câu; mẫu Khoa và `config/metadata.tex` yêu cầu viết hoa.
4. **Sơ đồ use case trong Ch.1**: mẫu Khoa yêu cầu sơ đồ rồi mới tới bảng đặc tả; sơ đồ hiện chỉ có ở Hình 3.5.
5. **Kết luận §1**: mẫu Khoa có ba tiểu mục (lý thuyết / chương trình / khả năng ứng dụng); bản này có hai.
6. **Mục 4.11 Test Management** thiếu hai tiểu mục của mẫu (giao tiếp giữa các nhóm, huấn luyện).
7. **Phụ lục B.4** (so sánh phạm vi với MetaDegron) và **Phụ lục A.4** (tái lập nghiên cứu) đặt sai chỗ theo QĐ-8:
   B.4 là nội dung đánh giá thuộc thân bài; A.4 không phải hướng dẫn cài đặt.
8. **Bản hai mặt** không ép chương mở ở trang lẻ (`openright`); cần chốt với GVHD nếu in hai mặt.

**Số liệu cần kiểm trước khi sửa câu**

9. **Bảng B.4 vs Bảng 4.2**: cùng mô hình nhưng 0.8175/0.8009 so với 0.8154/0.8015, trong khi câu văn nói cổng tái
   lập đạt trong `6.0e-05`. Cần xác định hai số thuộc hai cấu hình nào rồi mới sửa câu.
10. **Đếm lỗi nghiệm thu**: §4.14.2 nói 8, liệt kê 6; §4.14.4 thêm 3; Kết luận nói 3. Cần một cách đếm thống nhất.
11. **Cơ sở đo 20.2 ms**: §4.14.2 có 9.48 ms (host) và 20.2 ms (container); §4.7.3 gọi 20.2 ms là "local host" và
    tỉ số "1938 lần" dựa trên hai cơ sở đo khác nhau.
12. **221 nhóm / 235 peptide**: trên W việc gom nhóm chỉ hợp nhất khoảng 14 peptide, nên fold và bootstrap theo
    nhóm gần bằng theo peptide. Hội đồng đề nghị ghi tỉ lệ này ngay tại §4.2.4.
13. **Rò rỉ nhẹ của đối chứng coverage**: inner validation phủ toàn dải ở cả hai arm; Abstract nêu số mà không kèm
    điều kiện này.
14. **Mốc cố định của việc chọn arm D** cho refit so với thời điểm phân tích strata — cần xác định để biết đây là
    lựa chọn định trước hay khám phá.
15. **Làm tròn 4 chữ số** cho mọi MAE và hiệu MAE (mục B) — đổi ở generator sẽ đổi số in ở nhiều bảng.
16. **Bảng B.7 có hai dòng trùng nhau** (`ordered-w5-D` và `sat-only-D` cùng số) nên cách đếm "88 cấu hình" có thể
    lệch một đơn vị.
17. **Trích dẫn**: số tác giả hiển thị không nhất quán (`et al.` vs liệt kê ba tác giả); mục [13] thiếu năm, [29]
    thiếu tập/số/trang.
18. **Tên use case** UC-19 và UC-06 khác nhau giữa Ch.1, danh mục bảng và Bảng 4.26 (bảng sinh từ đặc tả).

## 6.4 Kiểm tra sau khi sửa

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, **0 overfull** cả hai bản |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: 43 hình, 71 bảng cả hai bản |
| `check_layout.py` | **0 chặn, 14 cảnh báo** (trước lượt này 22) |
| `check_submission_text.py --pdf` | **0 chặn**, 59 cảnh báo, 93 ngoại lệ |
| Tiêu đề mục đứng một mình cuối trang | **0** cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất; 32 giá trị macro đổi đều là của lượt 30/11, không có giá trị mới đổi |
| `chktex` | 0 cảnh báo **mới** có thật; W12/W13 còn lại đã kiểm từng chỗ là báo nhầm |
| Câu giới hạn bắt buộc | Còn đủ: stratum ổn định nhất, T không độc lập, post-hoc transfer, chưa triển khai, không wet lab, ba seed một phân hoạch |
| Số trang | **190** cả hai bản (trước 191) |

SHA-256 một mặt `555056a7319fecbcae8f5619ccd28cdd7ecae6368e8a09853eb28519d5d7b456`, hai mặt
`847089f31fe47b79ef5193039b4ce74824276901de076f830f64b263a6c99194`.

## Còn mở

1. 18 mục của phần C ở trên, trong đó hai mục được vai Khoa xếp mức *chặn nộp* (trang xác nhận chỉnh sửa, vị trí
   Abstract/Tóm tắt).
2. C-6 của revision-plan: Ch.3B còn 41 trang, mục tiêu 23 trang chưa đạt.
3. Lượt biên tập riêng cho câu dài và câu lặp.
4. Chụp lại ba ảnh giao diện (A.1, A.4, 3.12).

---

## Phụ lục biên bản — hai mục Khoa xếp *chặn nộp* (cùng ngày, theo chỉ đạo của Trọng "sửa cả hai")

### 1. Trang *Thesis Revision Confirmation*

Đối chiếu: nội dung trang **giống nguyên văn** `reportTemplate/frontmatter/revision-confirmation.tex`, kể cả câu
"The thesis has been revised in accordance with the Committee's comments" — đây là chữ của biểu mẫu Khoa, không
phải câu tự viết. Vấn đề chỉ nằm ở chỗ in nó trong bản nộp **trước** bảo vệ.

Cách sửa: không đổi một chữ nào của biểu mẫu. Thêm công tắc `\ifPostDefence` trong `config/metadata.tex`
(mặc định `\PostDefencefalse`) và bọc dòng `\input` trong `main.tex`. Bản dựng hiện tại là bản **trước bảo vệ**:
không in trang này. Bản nộp sau bảo vệ chỉ cần đổi một dòng thành `\PostDefencetrue`; đã dựng thử bản bật công tắc
và trang in đúng, sau đó trả về mặc định.

Hệ quả cần biết: dòng *Reporting date: December 15, 2026* (Trọng chốt 30/11h) **chỉ nằm trên trang này**, nên bản
trước bảo vệ không in ngày đó nữa; bật công tắc là có lại. Số ngoại lệ RS-1 giảm 93 → 91 vì hai ngoại lệ Q-11 cho
chuỗi ngày này không còn được dùng.

`scripts/check_template.py` trước đây bắt buộc có mục "THESIS REVISION CONFIRMATION"; nay chỉ kiểm khi trang được
in, kèm chú thích lý do.

### 2. Vị trí Abstract và Tóm tắt

Đối chiếu nguồn gốc: `reportTemplate/main.tex` xếp Abstract rồi Tóm tắt **trước** mục lục — nhưng đó là bản dựng
lại bằng LaTeX, không phải biểu mẫu gốc. Mục lục trong `reportTemplate/guideline-thesis/Thesis template_SE_English.pdf`
ghi: BẢNG TRA CỨU THUẬT NGỮ (x) → TÓM TẮT (xi) → ABSTRACT (xii). Vai Khoa báo đúng theo hướng dẫn gốc.

Cách sửa: trong `report/main.tex`, chuyển hai dòng `\input` xuống **sau** `\input{frontmatter/glossary}` và đảo
thứ tự thành Tóm tắt trước, Abstract sau. Không sửa `reportTemplate/`. Mục lục mới:
GLOSSARY AND ABBREVIATIONS xvii → TÓM TẮT xix → ABSTRACT xx. Mỗi bản vẫn đúng **một trang**.

### Kiểm tra sau hai sửa đổi

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, 0 overfull cả hai bản |
| `make -C report check` | PASS (exit 0) |
| `check_float_references.py` | PASS: 43 hình, 71 bảng |
| `check_layout.py` | 0 chặn, 14 cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 59 cảnh báo, **91** ngoại lệ |
| Tiêu đề đơn độc | 0 cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất, không có giá trị macro mới đổi |
| Số trang | **189** cả hai bản (trước 190; bớt trang xác nhận chỉnh sửa) |
| Bản bật `\PostDefencetrue` | Dựng được, trang xác nhận in đúng |

SHA-256 một mặt `f56af6c8ed5cbd5c80038d4ab3443050ac0a53ad2623d5013b487a255f6ae1a5`, hai mặt
`ebd2c3dc3c7178f5fba6131eabf58bfb6b5cb72cde79ca5cdade0a96229622df`.

Hai mục này không còn mở; 16 mục còn lại của phần C vẫn chờ Trọng.
