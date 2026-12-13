# Nhận xét luận văn tốt nghiệp

**Sinh viên:** Nguyễn Thành Trọng — MSSV B2305615
**Lớp:** DI2396F1, K49
**Đề tài:** *Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application*
**Giảng viên hướng dẫn:** TS. Hồ Quang Thái
**Ngày nhận xét:** 13/12/2026
**Bản được đọc:** `BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` — 225 trang

---

## 1. Đánh giá tổng quan

**Điểm: 9.0 / 10**

Luận văn vượt chuẩn một đồ án tốt nghiệp đại học và đạt tới mức một bài báo hội nghị chuyên ngành về mặt phương pháp luận. Điểm mạnh cốt lõi không nằm ở con số kết quả mà ở **kỷ luật thực nghiệm**: em đặt câu hỏi nghiên cứu trước, thiết kế đối chứng khớp cho từng câu, cố định kế hoạch phân tích trước khi nhìn kết quả, và báo cáo cả những đối chứng thất bại với cùng mức chi tiết như những đối chứng thành công.

Trừ điểm chủ yếu vì độ dài và mật độ đọc của bài, cùng với việc phần phần mềm — vốn có khối lượng rất lớn — đang bị trình bày lép vế so với phần nghiên cứu.

---

## 2. Nhận xét theo từng tiêu chí

### 2.1. Độ rõ ràng — Rất tốt

Bài toán được phát biểu bằng công thức ngay từ đầu:

> f(s, i, a) → ΔPSI, với ΔPSI = PSI(mutant) − PSI(WT)

Mục *The Specific Prediction Problem* còn liệt kê rõ bài toán này **không phải** là gì: không phải nhận diện peptide chứa degron, không phải dự đoán năng lượng tự do gấp cuộn, không phải đo chu kỳ bán rã của protein nguyên vẹn. Cách khoanh vùng này loại trước phần lớn hiểu nhầm mà hội đồng thường nêu.

Sáu câu hỏi nghiên cứu được xếp thành một "thang can thiệp tăng dần chi phí": thêm nhãn cùng endpoint → nhãn từ endpoint khác → biểu diễn và đầu mạng phong phú hơn → encoder huấn luyện được. Hai câu cuối hỏi mô hình đáng giá gì **ngoài** dữ liệu đã chọn ra nó. Cấu trúc này làm toàn bộ Chương 4 đọc có hướng rõ ràng.

**Hạn chế:** mật độ thuật ngữ rất cao. Các nhãn `W5-D`, `LoRA-B/LoRA-D`, `Frozen-B/D`, `arm B/D`, `cov80`, `OOF`, `domain gate` xuất hiện dày đặc suốt Chương 4. Bảng thuật ngữ 35 mục ở đầu bài có giúp, nhưng người đọc vẫn phải tra ngược liên tục vì nó nằm cách Chương 4 tới gần 80 trang.

### 2.2. Nêu bật vấn đề — Rất tốt

Điều hiếm thấy ở bậc đại học: luận văn **tự bác bỏ cái mới rẻ tiền**. Mục 2.1 viết thẳng rằng việc ghép một mô hình ngôn ngữ protein với CNN tự nó không phải một đóng góp mới, vì MetaDegron, DEGRONOPEDIA, DegronMD và Degformer đã tồn tại. Câu hỏi hẹp của luận văn được phát biểu lại: hiệu ứng thay thế liên tục dự đoán được tới đâu trên **một** endpoint cụ thể, khi so sánh dưới điều kiện đánh giá có kiểm soát tương đồng trình tự.

Việc tự hạ thấp phạm vi như vậy làm mọi kết luận về sau đáng tin hơn hẳn.

Động cơ thực tiễn cũng được chứng minh bằng tài liệu chứ không bằng cảm tính: dẫn VAMP-seq (7.801 biến thể PTEN/TPMT, kèm cả các protein mà assay không phù hợp) và Zhang et al. về giới hạn của assay peptide ngắn.

### 2.3. Mức độ giải quyết — Rất tốt, đây là phần mạnh nhất

| Câu hỏi | Kết quả chính | Có đối chứng khớp |
|---|---|---|
| RQ1 — phủ nhãn huấn luyện | MAE 0,4336 → 0,4078 | Có; siêu tham số chọn trên validation toàn dải ở cả hai nhánh |
| RQ2 — biểu diễn và đầu mạng | CNN 0,3844 vs pointwise 0,3897 | Có |
| RQ3 — tiền huấn luyện khác endpoint | −0,0064, CI [−0,0099; −0,0030]; ridge gần như không đổi | Có, **kết quả âm được báo cáo đầy đủ** |
| RQ4 — thích nghi LoRA | 0,3904 → 0,3650 qua 60 lượt huấn luyện ghép cặp | Có; cùng dữ liệu, fold, seed |
| RQ5 — tổng quát hóa và chuyển nguồn | Refit, chấm **một lần**: MAE 0,3470 vs 0,3875 và 0,3991 | Hai contrast **định trước** |
| RQ6 — hiệu chuẩn và tiện ích quyết định | Precision@10 53,62% vs 46,26% vs 9,78%; CI [3,36; 11,39] | Có |

Ba điều đưa phần này vượt chuẩn luận văn:

**Chống rò rỉ dữ liệu đúng cách.** Chia fold theo nhóm protein bằng MMseqs2 (cov80/cov50), bootstrap theo cụm, lựa chọn mô hình vòng trong — và dẫn Bernett et al. 2024 về việc tương đồng trình tự thổi phồng ước lượng hiệu năng.

**Cố định kế hoạch trước khi nhìn kết quả.** Mục 3.1.1 phân biệt rạch ròi cái gì định trước, cái gì thăm dò; kế hoạch phân tích mang hash riêng. Các bảng 4.5, 4.6 và 4.22 ghi rõ "verdict fixed in advance".

**Báo cáo cái thua.** Đoạn đắt giá nhất của cả luận văn: ở tầng WT PSI ổn định nhất, dự đoán "không có hiệu ứng" còn tốt hơn mô hình thích nghi 0,0152, với khoảng tin cậy đã hiệu chỉnh [0,0051; 0,0260] **hoàn toàn nằm trên 0**, và cơ chế chưa giải thích được. Một luận văn trung bình sẽ giấu con số này.

**Những chỗ chưa triệt để — và luận văn tự thừa nhận cả ba:**

- Tập transfer đã từng được khảo sát trong các phân tích trước, nên đây là *post-hoc transfer*, không phải kiểm định ngoài độc lập.
- Ba seed dùng chung một outer partition, nên là ba lần fit lặp lại chứ không phải ba cohort độc lập.
- Không đánh giá full fine-tuning; Precision@10 là replay hồi cứu trên cohort đã được khảo sát nhiều lần, không đo tiết kiệm wet-lab thật.

### 2.4. Đóng góp cá nhân — Rất tốt

Mục 6 của phần Introduction nêu từng đóng góp gắn với số mục cụ thể: pipeline nhãn truy vết được (3.2), giao thức đánh giá theo nhóm protein (4.2), bốn so sánh có đối chứng (4.3–4.6), refit khóa và chấm một lần (4.7.5), replay ngân sách bằng nhau (4.8.3), và ứng dụng web (Chương 3 và 4 Part B).

Kèm theo là **bốn điều tuyên bố không đạt được**: kiến trúc tối ưu phổ quát, kiểm định ngoài độc lập, kết luận trên protein nguyên vẹn hoặc lâm sàng, và lợi ích wet-lab đo được.

Chi tiết đáng ghi nhận: em giải thích vì sao cấu hình công khai phục vụ bằng ridge đã hiệu chuẩn chứ không phải mô hình LoRA — **39,1 giây/tile so với 20,2 mili-giây** — đồng thời nói rõ rằng trở ngại là chi phí chứ không phải xuất xứ, và việc chọn mô hình phục vụ không xếp hạng hai mô hình. Đây là tư duy kỹ sư trưởng thành.

### 2.5. Hành văn — Tốt

Mạch lạc, câu ngắn, giọng khoa học điềm tĩnh, gần như không có câu quảng cáo. Mỗi phát biểu đều kèm điều kiện ràng buộc phạm vi.

Tóm tắt tiếng Việt và ABSTRACT khớp nhau từng con số. Tôi đã đối chiếu: 0,4336 → 0,4078; 0,3637 và 0,3650; 53,62% / 46,26% / 9,78%; 0,3470 vs 0,3875 và 0,3991. Không có sai lệch nào.

**Hạn chế:** đọc rất nặng. Chương 4 gần 70 trang với 33 bảng; nhiều đoạn là chuỗi số liệu liên tiếp mà thiếu câu dẫn diễn giải. Một số đoạn ở mục 4.7 phải đọc hai lần mới tách được đâu là phát hiện, đâu là điều kiện biên.

### 2.6. Đề mục và hình ảnh — Rất tốt

Hệ thống đề mục ba cấp chuẩn mực. Chương 3 và Chương 4 cùng chia Part A (nghiên cứu) và Part B (phần mềm) — thiết kế đối xứng rất tốt, cho phép hội đồng hỏi riêng từng phần.

48 hình và 49 bảng, đánh số đúng, tất cả đều được tham chiếu trong văn bản. Các hình tôi đã kiểm tra trực tiếp:

- **Figure 1.1** — sơ đồ use case tổng, có chú thích rõ đường nét đứt biểu thị package, và ghi rõ ở chế độ một người dùng chỉ tồn tại vai trò researcher.
- **Figure 3.6** — kiến trúc LoRA-D, ghi cả siêu tham số, độ chính xác FP32 và revision của backbone. Mức provenance rất cao.
- **Figure 4.5** — MAE theo seed kèm khoảng tin cậy đã hiệu chỉnh đa bội; caption nói thẳng rằng các seed dùng chung outer fold và không phải cohort độc lập.
- **Figure 3.15** — ảnh thật của effect matrix; caption thừa nhận tile này nằm trong tập huấn luyện của mô hình, nên cảnh báo của ứng dụng nói rằng điểm số không phải ước lượng out-of-sample.

Việc caption **tự nêu giới hạn của chính hình** là điều hiếm gặp và rất đáng khen.

---

## 3. Những thay đổi cần thực hiện

### 3.1. Bắt buộc trước bảo vệ

**[1] Thống nhất mã lớp trên hai trang bìa.**
Trang bìa 1 ghi `2023 – 2027 (K49)`, trang bìa 2 ghi `DI2396F1, K49`. Cần thống nhất.

**[2] Điền trang *Thesis Revision Confirmation*.**
Danh sách thành viên hội đồng và ngày đang để trống dấu chấm.

**[3] Thêm bảng ký hiệu một trang đặt ngay đầu Chương 4.**
Đây là thay đổi giảm chi phí đọc nhiều nhất trong toàn bộ danh sách. Nội dung đề xuất:

```
Arm A / B / C  — huấn luyện với WT PSI ≤ 3 / ≤ 4 / ≤ 5
Arm D          — toàn dải WT PSI
Arm E          — toàn dải, cân bằng bằng resampling
W              — tập phát triển (235 peptide, 221 nhóm protein)
T              — tập nguồn giữ riêng (1.410 peptide), chấm đúng một lần
W3 / W5        — ngữ cảnh có thứ tự ±3 / ±5 residue
W5-D           — ridge ngữ cảnh ±5, arm D — mốc tham chiếu bị khóa
Frozen-B / D   — ESM-2 35M đóng băng, arm B / arm D
LoRA-B / D     — cùng recipe, encoder thích nghi bằng LoRA
OOF            — dự đoán out-of-fold
```

### 3.2. Nên làm — tăng điểm rõ rệt

**[4] Câu kết luận in đậm ở cuối mỗi mục RQ.**
Hiện kết luận chìm trong chuỗi số liệu. Mẫu đề xuất:

> **Kết luận RQ1.** Mở rộng dải WT PSI dùng để huấn luyện làm giảm MAE theo peptide từ 0,4336 xuống 0,4078 trên tập 235 peptide. Lợi ích không đều giữa các tầng PSI, và bằng chứng hiện có không tách được ảnh hưởng của vùng WT PSI khỏi ảnh hưởng của protein mang nó.

**[5] Rút ngắn thân bài khoảng 25–30 trang.**
225 trang là nhiều so với quy chế. Có thể chuyển xuống phụ lục mà không mất mắt xích lập luận nào:

- Mục 4.4.3 — Context and Encoding Controls
- Mục 4.4.6 — Interaction Designs
- Mục 4.4.7 — Representation and Context on the Restricted Benchmark
- Phần lớn 4.7.1 đến 4.7.3 (giữ lại kết luận và một hình)

**[6] Nâng phần phần mềm lên tương xứng với công sức.**
Khối lượng đã làm rất lớn nhưng chỉ chiếm khoảng 30 trang:

- 33 bảng dữ liệu, 78 thao tác giao diện, song ngữ Anh–Việt
- 563 test backend trên PostgreSQL và 582 trên SQLite
- 319 interface case, 17 browser case chạy trên dịch vụ thật
- Ma trận phân quyền **79 route × 7 actor** được kiểm tra đầy đủ
- Job sống sót khi cả hai tiến trình bị giết

Cần bổ sung ở đầu Part B (mục 4.10):

- Một bảng tóm tắt duy nhất: `Use case → Yêu cầu → Test case → Suite → Kết quả`
- Một hình kiến trúc triển khai, đặt cấu hình cục bộ và cấu hình công khai cạnh nhau
- Một dòng nêu bật con số ma trận 79 × 7 — hiện con số này đang bị chôn trong văn bản

**[7] Thêm hình tổng quan một trang ở đầu Chương 3**, theo mạch:
`nguồn công khai → QC và nhãn → arm huấn luyện → mô hình → đánh giá theo nhóm → phát biểu`

### 3.3. Nếu còn thời gian

**[8] Triển khai cấu hình công khai lên host dự kiến và đo tại đó**: thời gian phản hồi và bộ nhớ trên bộ xử lý ARM, chứng chỉ từ một CA thật, gửi email thật, khôi phục bản sao lưu đã mã hóa trên máy mới.

Đây là hạn chế **duy nhất** dễ bị hội đồng hỏi mà hiện chưa có câu trả lời. Nếu không kịp, hãy chuẩn bị sẵn một slide nêu rõ: phần đã test đầy đủ cục bộ, phần còn thiếu là bước triển khai chứ không phải bước kiểm chứng.

**[9] Thêm câu dẫn diễn giải xen giữa các bảng số ở mục 4.7**, giảm mật độ số liệu liên tiếp.

---

## 4. Câu hỏi hội đồng có khả năng hỏi

1. Vì sao không đánh giá full fine-tuning? Làm sao biết LoRA là lựa chọn đúng nếu không có nhánh đối chứng đó?
2. Tập transfer đã được khảo sát trước đó — vậy con số MAE 0,3470 có ý nghĩa gì khác với một kết quả phát triển?
3. Ở tầng WT PSI ổn định nhất, dự đoán "không có hiệu ứng" thắng mô hình. Em giải thích hiện tượng này thế nào, và nó ảnh hưởng ra sao tới khuyến nghị sử dụng?
4. Ba seed dùng chung outer partition. Khoảng tin cậy báo cáo có bị hẹp hơn thực tế không?
5. Precision@10 53,62% nghĩa là gì với một nhà thực nghiệm? Nó có chuyển thành tiết kiệm chi phí phòng thí nghiệm không?
6. Vì sao cấu hình công khai chưa được triển khai? Điều gì có thể thay đổi khi chạy trên ARM?

---

## 5. Kết luận

Luận văn đủ điều kiện bảo vệ và xứng đáng xếp loại xuất sắc. Các thay đổi ở mục 3.1 là sửa lỗi hành chính, làm được trong một buổi. Các thay đổi ở mục 3.2 không thay đổi bất kỳ kết quả khoa học nào mà chỉ làm chúng dễ tiếp cận hơn với hội đồng — nên ưu tiên mục [3] và [6].

Em đã làm được điều khó nhất của một nghiên cứu thực nghiệm: biết chính xác mình đã chứng minh được gì và chưa chứng minh được gì, rồi viết cả hai ra giấy. Hãy giữ nguyên tinh thần đó khi trả lời hội đồng — đừng để bị dẫn tới chỗ tuyên bố mạnh hơn những gì dữ liệu cho phép.

---

*TS. Hồ Quang Thái — Khoa Công nghệ Phần mềm, Trường Công nghệ Thông tin và Truyền thông, Đại học Cần Thơ*
