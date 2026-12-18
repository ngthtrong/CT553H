# Kịch bản bảo vệ luận văn CT553H

- **Đề tài:** Dự đoán tác động của đột biến amino acid đơn lên chỉ số PSI trong thử nghiệm báo cáo degron và xây dựng ứng dụng web
- **Sinh viên:** Nguyễn Thanh Trọng · **GVHD:** TS. Hồ Quang Thái
- **Tổng thời lượng dự kiến:** ~19–20 phút (gồm ~3 phút demo trực tiếp)

## Tổng quan & phân bổ thời gian

| Phần | Nội dung chính | Slide | Thời lượng |
| --- | --- | --- | --- |
| 1 | Mở đầu & lý do nghiên cứu | Slide 1–4 | ~2:15 |
| 2 | Công trình trước & đề xuất phương pháp | Slide 5–6 | ~2:15 |
| 3 | Quy trình huấn luyện A–B–C *(trọng tâm)* | Slide 7–10 | ~6:00 |
| 4 | Kết quả thực nghiệm, 2 mô hình mặc định & ứng dụng | Slide 11–15 | ~5:45 |
| — | Demo ứng dụng trực tiếp | Chuyển màn hình sau Slide 15 | ~3:00 |
| 5 | Kết luận, tài liệu tham khảo & dự phòng | Slide 16–20 | ~1:15 |

> **3 lưu ý nhanh trước khi lên bục:**
> - **Slide 3:** Nói chuẩn là **"đột biến đơn (thay thế đúng 1 amino acid)"**, tránh nhầm sang "đột biến đơn tế bào".
> - **Slide 4:** Đặt *sinh học tổng hợp* và *thuốc phân hủy protein mục tiêu (TPD)* ở vai trò bối cảnh ứng dụng rộng, sau đó dẫn ngay sang bài toán tổ hợp và giữ chặt ranh giới luận văn (chỉ dự đoán ΔPSI trên thử nghiệm GPS, không thiết kế thuốc hay chẩn đoán lâm sàng).
> - **Slide 20:** Chỉ mở khi hội đồng hỏi về kích thước mô hình ngôn ngữ protein (pLM) hoặc so sánh với PAP / Degformer.

---

## Phần 1 — Mở đầu & Lý do nghiên cứu

### Slide 1 — Trang bìa `(0:20)`
*Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application*

Em xin kính chào quý thầy cô trong hội đồng. Em tên là **Nguyễn Thanh Trọng**, sinh viên ngành Kỹ thuật phần mềm, thực hiện luận văn tốt nghiệp dưới sự hướng dẫn của **TS. Hồ Quang Thái**.

Hôm nay em xin trình bày đề tài: **"Dự đoán tác động của đột biến amino acid đơn lên chỉ số PSI trong thử nghiệm báo cáo degron và xây dựng ứng dụng web"**.

Nói ngắn gọn, đề tài của em gồm hai phần gắn chặt với nhau: một là xây dựng và đánh giá nghiêm ngặt mô hình dự đoán tác động của đột biến đơn lên tín hiệu phân hủy protein, và hai là phát triển một ứng dụng web hoàn chỉnh giúp người dùng tra cứu và phân tích các dự đoán đó một cách minh bạch.

---

### Slide 2 — Tổng quan bài trình bày `(0:20)`
*Presentation overview*

Bài trình bày của em đi theo **4 phần mạch lạc**:

1. **Mở đầu và lý do nghiên cứu (Slide 3–4):** Làm rõ bài toán sinh học đang giải quyết và lý do không thể chỉ dựa vào đo đạc thực nghiệm.
2. **Công trình trước và đề xuất (Slide 5–6):** Khảo sát các nghiên cứu hiện có, chỉ ra khoảng trống và nêu rõ công thức huấn luyện em đề xuất.
3. **Phần trọng tâm — Quy trình huấn luyện từ tổng quan đến chi tiết (Slide 7–10):** Trình bày kỹ 3 giai đoạn **A, B, C** từ dữ liệu thí nghiệm thô đến mô hình cuối cùng.
4. **Kết quả, ứng dụng web và kết luận (Slide 11–16):** Báo cáo 3 kết quả thực nghiệm, giải thích lý do hệ thống đăng ký hai mô hình mặc định, giới thiệu ứng dụng, chạy demo trực tiếp khoảng 3 phút, rồi tổng kết.

Em xin bắt đầu ngay từ phần đầu tiên.

---

### Slide 3 — Bài toán sinh học & phạm vi `(0:55)`
*One amino-acid change can alter a degradation signal*

Để quý thầy cô dễ hình dung, em xin đi từ bức tranh sinh học cơ bản nhất.

Trong mỗi tế bào của cơ thể, các **protein** liên tục được tạo ra để đảm nhận những công việc thiết yếu như xúc tác phản ứng, vận chuyển chất hay truyền tín hiệu. Tuy nhiên, protein không tồn tại mãi mãi — khi hoàn thành nhiệm vụ hoặc hư hỏng, tế bào phải dọn dẹp chúng đúng lúc để giữ cân bằng.

**Degron** là một đoạn trình tự ngắn nằm trên protein, hoạt động như chiếc **"nhãn hết hạn"**. Như sơ đồ phía trên bên phải, khi nhận diện được nhãn này, hệ **ubiquitin–proteasome** sẽ gắn thẻ và đưa protein đi phân hủy.

Đề tài này tập trung vào **đột biến đơn** — tức là chỉ thay đổi **đúng 1 amino acid** trên một đoạn peptide dài 28 amino acid. Chỉ một thay đổi nhỏ như vậy cũng có thể làm chiếc "nhãn hết hạn" yếu đi, mạnh lên hoặc biến mất, và ta không thể chỉ nhìn tên amino acid mà đoán được kết quả.

Để định lượng mức độ bền của degron, giới sinh học dùng **thí nghiệm GPS** (Global Protein Stability): gắn đoạn peptide vào protein phát huỳnh quang trong tế bào rồi đo độ sáng để quy ra **chỉ số PSI**, chạy từ **1** (kém bền, phân hủy nhanh) đến **6** (rất bền).

Nhìn xuống sơ đồ dưới bên phải, bài toán em giải là bài toán hồi quy liên tục trên đúng một chỉ số đầu ra: cho chuỗi gốc và một phép thay thế đơn, hãy dự đoán:

- **ΔPSI = PSI(đột biến) − PSI(gốc)** *(ΔPSI dương nghĩa là đột biến làm peptide bền hơn — tín hiệu phân hủy yếu đi; ΔPSI âm là kém bền đi)*.

Em xin đóng khung phạm vi ngay từ đầu: mô hình chỉ dự đoán con số ΔPSI của thử nghiệm GPS này — **không** dự đoán enzyme E3 cụ thể nào nhận diện, **không** suy ra thời gian sống của protein nguyên chiếc trong cơ thể thật, và **không** kết luận bệnh lý lâm sàng.

---

### Slide 4 — Vì sao bài toán này cần thiết? `(0:45)`
*Why this is necessary: substitutions outnumber what any assay can measure*

Hiểu rõ bài toán rồi, câu hỏi tiếp theo là: *vì sao việc dự đoán ΔPSI lại cần thiết?*

Ở phần đầu slide là **bối cảnh ứng dụng rộng hơn** giải thích vì sao dữ liệu về độ bền degron có giá trị lớn:

- **Trong sinh học tổng hợp:** Giúp thiết kế các "công tắc sinh học" (degron nhân tạo) với tốc độ phân hủy tinh chỉnh để chủ động kiểm soát lượng protein mục tiêu trong tế bào.
- **Trong phát triển thuốc phân hủy protein mục tiêu (TPD)** như PROTAC hay molecular glues: Gợi ý vùng bề mặt tương tác với E3 ligase và cảnh báo sớm các vị trí dễ nảy sinh đột biến kháng thuốc.
- *(Như khung màu cam góc phải nhắc rõ, luận văn không trực tiếp thiết kế thuốc mà giải bài toán nền tảng phía trước là dự đoán ΔPSI.)*

Còn lý do cốt lõi **bắt buộc phải dùng mô hình tính toán** nằm ở **sự bùng nổ tổ hợp** ở phần hình bên dưới:

- **Bên trái — quy luật tổ hợp chung:** Riêng **một đoạn peptide dài 28 amino acid**, mỗi vị trí có **19 cách thay thế** sang amino acid khác, tức là đã có **28 × 19 = 532 đột biến đơn**. Nhân con số đó với hàng nghìn protein trong tế bào thì không gian đột biến trở nên khổng lồ.
- **Khung xám bên phải — thực tế đo đạc hiện nay:** Ngay cả bộ dữ liệu thực nghiệm lớn nhất cho bài toán này (Zhang và cộng sự, 2023) cũng chỉ đo gần kín được **235 peptide** bão hòa, thêm **1.410 peptide** quét (mỗi vị trí chỉ thử đúng 1 trên 19 cách đổi), còn đại đa số các peptide khác **chưa được đo trường hợp nào**.

Khoảng trống không nằm ở việc đo chưa kỹ từng peptide, mà ở việc thí nghiệm không thể nào chạy kịp quy mô tổ hợp. Từ đó nảy sinh câu hỏi cốt lõi của đề tài: *với một peptide chưa từng được đo, đột biến nào đáng để phòng thí nghiệm ưu tiên thử trước?*

---

## Phần 2 — Công trình trước & Đề xuất phương pháp

### Slide 5 — Công trình trước: đã có gì, còn thiếu gì, đề tài làm gì? `(1:15)`
*Prior work: what exists, what is missing, what this thesis adds*

Để trả lời câu hỏi đó, em khảo sát các nghiên cứu liên quan và chọn lọc **5 công trình tiêu biểu** ở bảng bên trái, mỗi công trình đại diện cho một vai trò rõ ràng:

1. **Zhang và cộng sự (2023) — Nguồn nhãn thực nghiệm:** Cung cấp bộ dữ liệu sàng lọc GPS với các peptide 28 amino acid và chỉ số PSI mà đề tài sử dụng trực tiếp.
2. **Voutsinos và cộng sự (2026) · PAP — Mô hình dự đoán gần nhất:** Dùng mạng CNN dự đoán độ phong phú của peptide, rồi lấy hiệu giữa bản đột biến và bản gốc để ước lượng tác động biến thể.
3. **Zheng và cộng sự (2024) · MetaDegron — Bài toán lân cận:** Dự đoán *E3 ligase nào* nhận diện degron, chứ không trả lời một đột biến đơn làm dịch chuyển PSI bao nhiêu.
4. **Degformer (Alpine2048, 2026) — Kiến trúc gần nhất:** Một mô hình Transformer mã nguồn mở (chưa qua bình duyệt). Tuy nhiên khi kiểm tra kỹ, checkpoint công bố của nó đã chứa sẵn phần lớn dữ liệu kiểm thử trong tập huấn luyện — tức là bị rò rỉ dữ liệu.
5. **Bernett và cộng sự (2024) — Cảnh báo về đánh giá:** Chứng minh rằng trong học máy sinh học, nếu chia ngẫu nhiên khiến các chuỗi tương đồng rơi vào cả tập huấn luyện lẫn tập kiểm thử, kết quả sẽ bị thổi phồng ảo.

Nhìn sang hai khung bên phải, mạch vấn đề hiện ra rất rõ:

- **Khoảng trống còn bỏ ngỏ:** Mỗi công trình đo trên một đầu ra và tập dữ liệu khác nhau nên không đặt trên cùng mặt bằng so sánh; chưa có nghiên cứu nào so sánh ghép cặp công bằng giữa **tinh chỉnh mô hình ngôn ngữ protein (LoRA)** với **bản đóng băng (frozen)** trên đúng chỉ số ΔPSI này; và bài toán cần một quy trình đánh giá chống rò rỉ chặt chẽ.
- **Đóng góp của đề tài:** Em tập trung giải đúng 1 bài toán hồi quy ΔPSI, so sánh ghép cặp công bằng giữa LoRA và bản đóng băng trên cùng dữ liệu, cùng fold, cùng seed; chia fold theo nhóm protein; khóa chặt nguồn kiểm thử và báo cáo trung thực cả những vùng mô hình thất bại.

---

### Slide 6 — Đề xuất phương pháp: Trước và Sau `(1:00)`
*Proposal: a wider label range, an adapted encoder, a locked test*

Từ những khoảng trống vừa nêu, em tóm tắt đề xuất của mình theo dạng đối chiếu **Trước → Sau** giữa **công thức cơ sở ở giai đoạn đầu dự án** (bên trái) và **công thức đề xuất hiện tại** (bên phải) qua 4 khía cạnh:

- **Về nhãn huấn luyện:** Thay vì chỉ học trên vùng hẹp các peptide kém bền (`WT PSI ≤ 4`), em mở rộng ra **toàn bộ dải độ bền gốc WT PSI** gồm **235 peptide** và **122.412 ô đột biến**.
- **Về mô hình:** Thay vì chỉ dừng ở hồi quy tuyến tính **Ridge** trên 180 đặc trưng trình tự, em đề xuất dùng **ESM-2 35M kết hợp bộ thích nghi LoRA**, đồng thời vẫn giữ Ridge có ngữ cảnh ±5 vị trí làm mốc đối chứng cố định.
- **Về cách đánh giá:** Thay cho benchmark giới hạn 91 peptide, em chia **fold theo nhóm protein (MMseqs2)** trên tập phát triển **W**, kèm một nguồn giữ lại **T** chỉ chấm đúng một lần duy nhất.
- **Về đầu ra:** Không chỉ trả về con số ΔPSI thô mà bổ sung **xác suất 3 lớp đã hiệu chuẩn** (giảm mạnh, trung tính, tăng mạnh) để người dùng diễn giải an toàn hơn.

Toàn bộ đề xuất gói gọn trong **3 nguyên tắc cốt lõi** ở đáy slide: **(1) Phủ rộng dải nhãn**, **(2) Thích nghi encoder nhưng luôn có đối chứng ghép cặp**, và **(3) Khóa chặt quy trình kiểm tra**. Ba slide kết quả phía sau sẽ lần lượt kiểm chứng đúng ba nguyên tắc này.

---

## Phần 3 — Quy trình huấn luyện A–B–C *(Trọng tâm)*

### Slide 7 — Tổng quan quy trình huấn luyện `(0:40)`
*Methodology: the whole training pipeline in three parts*

> *Bước vào phần trọng tâm nhất của bài trình bày (~6 phút cho Slide 7–10).*

Để hiện thực hóa ba nguyên tắc vừa nêu, em thiết kế toàn bộ quy trình huấn luyện thành **một đường ray đọc từ trái sang phải gồm 7 chặng**, chia làm **3 giai đoạn lớn A, B, C** — mỗi giai đoạn sẽ được phân tích kỹ ở một slide ngay sau đây:

- **Giai đoạn A — Dữ liệu (chặng 1–4):** Từ dữ liệu GPS công khai, quy đổi số lượt đọc sang PSI, tính nhãn ΔPSI, gom nhóm protein bằng MMseqs2 rồi chia 5 fold ngoài.
- **Giai đoạn B — Phát triển lồng nhau trên W (chặng 5):** Huấn luyện và đánh giá chéo lồng nhau qua 3 seed × 5 fold, so sánh hai họ mô hình (Ridge trên đặc trưng đóng băng và ESM-2 35M đóng băng/LoRA) để tạo dự đoán ngoài fold (OOF) cho toàn bộ 122.412 ô của W.
- **Giai đoạn C — Huấn luyện cuối và khóa bài kiểm tra (chặng 6–7):** Khóa giao thức trước, huấn luyện lại trên toàn bộ W, hiệu chuẩn xác suất và đóng gói mô hình cuối.

Xin hội đồng đặc biệt chú ý **đường ray nét đứt màu cam ở bên dưới**: đây là **nguồn giữ lại T** (1.410 peptide). Tập T bị tách riêng và khóa hoàn toàn ngay từ chặng 4 — nó **không bao giờ** tham gia huấn luyện, chọn tham số hay hiệu chuẩn, và chỉ gặp lại đường ray chính **đúng 1 lần duy nhất ở cuối cùng** để chấm đánh giá.

Sau đây em xin đi chi tiết vào từng giai đoạn A, B và C.

---

### Slide 8 — Phần A: Thu thập và xử lý dữ liệu `(1:50)`
*A · Data collection and processing*

Câu hỏi của **Giai đoạn A** là: *làm sao chuyển dữ liệu thí nghiệm thô thành bộ nhãn chuẩn và chia tập hoàn toàn không rò rỉ?* Quy trình gồm 4 bước từ trái sang phải:

**Bước 1 — Dữ liệu thí nghiệm GPS (cột 1):**
Nhãn lấy từ bộ dữ liệu công khai của Zhang và cộng sự (2023) kết hợp trình tự chuẩn từ UniProt, tất cả đều ghim phiên bản và mã băm tệp. Trong thí nghiệm, mỗi peptide 28 amino acid được gắn vào protein phát sáng GFP (đi kèm DsRed làm mốc đối chiếu), đưa vào tế bào rồi máy phân loại xếp tế bào vào **6 ống (bin 1 đến 6)** theo độ sáng: bin 1 kém bền, bin 6 rất bền. Thí nghiệm chạy hai nửa lặp độc lập (`half a` và `half b`).

Nhìn biểu đồ nhỏ phía dưới cột 1 với ví dụ thực tế **`L5D`** (đổi vị trí 5 từ L sang D): số lượt đọc dồn hẳn sang các bin 4, 5, 6 — cho thấy đột biến này làm peptide bền hẳn lên.

**Bước 2 — Quy đổi số đọc sang PSI & kiểm soát chất lượng (cột 2):**
Chỉ số PSI được tính trực quan bằng trung bình có trọng số theo thứ tự bin: `PSI = Σ(bin × reads) / Σ(reads)`. Em áp dụng ngưỡng **QC** tối thiểu **10 lượt đọc cho mỗi ô** (thực tế trung vị đạt ~327 đọc/ô) và tối thiểu 10 ô đồng nghĩa hợp lệ mỗi nửa *(tức các biến thể đổi mã DNA nhưng giữ nguyên trình tự amino acid gốc)* để làm mốc WT tin cậy. Điểm quan trọng là **không loại bất kỳ peptide nào chỉ vì bản gốc của nó quá bền hay quá kém bền**.

**Bước 3 — Tính nhãn ΔPSI (cột 3):**
Với mỗi đột biến, lấy PSI bản đột biến trừ đi trung vị PSI các ô đồng nghĩa trong cùng nửa, rồi lấy trung bình hai nửa. Mỗi peptide tạo thành một **ma trận 28 × 19** (tối đa 532 ô). Trên bản đồ nhiệt thật của peptide ví dụ **`A6NMZ7`**, ô khoanh tròn **`L5D`** có **ΔPSI = +1,73** (màu cam ấm biểu thị làm bền mạnh, màu xanh dương là làm kém bền). Từ đây ta cũng định nghĩa các sự kiện mạnh để đánh giá phụ trợ: **ΔPSI ≥ +1** (ổn định hóa) và **≤ −1** (bất ổn hóa).

**Bước 4 — Gom nhóm protein & chia fold chống rò rỉ (cột 4):**
Nếu chia ngẫu nhiên theo từng ô, các peptide gần giống nhau sẽ lọt sang cả hai phía train và test. Do đó em dùng **MMseqs2** gom các protein tương đồng thành **221 nhóm protein**, rồi chia thành **5 fold ngoài cố định** (47 peptide/fold) sao cho *một nhóm protein chỉ nằm trọn ở train hoặc trọn ở test*.

Biểu đồ phân bố dưới cùng cho thấy 235 peptide trải qua 4 tầng độ bền gốc: **91** (`≤ 3`), **85** (`3–4`), **36** (`4–5`) và **23** (`> 5`). Vạch xanh tại mốc 4 chính là ranh giới phân biệt nhánh **arm B** (chỉ học `≤ 4`) và nhánh **arm D** (học toàn bộ).

**Đầu ra của Giai đoạn A** là hai làn tách biệt hoàn toàn về nhóm protein:

- **Tập phát triển W (làn trên):** **235 peptide**, **122.412 ô**, đo bão hòa đủ 19 cách đổi, **221 nhóm**.
- **Nguồn giữ lại T (làn nét đứt dưới):** **1.410 peptide**, **39.234 ô** (dữ liệu quét R/A/S, **730 nhóm**). Em ghi chú minh bạch là T từng được khảo sát sơ bộ ở bước trước nên đánh giá cuối cùng là **post-hoc transfer**, chưa phải kiểm định độc lập hoàn toàn.

---

### Slide 9 — Phần B: Phát triển lồng nhau trên tập W `(2:10)`
*B · Nested development on W*

Sau khi có tập phát triển W sạch và 5 fold cố định, **Giai đoạn B** là trái tim của quá trình huấn luyện và so sánh mô hình. Slide chia làm hai nửa rõ rệt: **nửa trên** là luồng xử lý bên trong mô hình LoRA-D, còn **nửa dưới** là quy trình đánh giá lồng nhau và các đối chứng công bằng.

**Nhìn vào nửa trên — Cách mô hình LoRA-D xử lý một đột biến:**

1. **Đầu vào thuần trình tự:** Chỉ gồm đúng hai chuỗi 28 ký tự — chuỗi gốc (`WT`) và chuỗi đột biến (`mut`, khác nhau duy nhất 1 vị trí, ví dụ `L5 → D`). Như biểu tượng vòng cấm góc phải trên: **tuyệt đối không đưa PSI đo được, số lượt đọc, mã nhóm hay mã fold vào đặc trưng** — mô hình phải học thuần túy từ trình tự.
2. **Bộ mã hóa ESM-2 35M kết hợp LoRA:** Cả hai chuỗi đi qua mô hình ngôn ngữ protein **ESM-2 35M** (12 lớp Transformer đã tiền huấn luyện trên hàng triệu chuỗi protein tự nhiên). Nếu huấn luyện lại cả ~33,8 triệu tham số trên 235 peptide thì vừa nặng vừa rất dễ học thuộc lòng (overfit). Vì vậy em **đóng băng toàn bộ 12 lớp gốc** và chỉ cấy thêm các bộ thích nghi **LoRA** rất nhỏ (*rank 8, α = 16*) vào ma trận *query* và *value*.
3. **Cô lập sai khác (Δ):** Encoder trả về hai ma trận đặc trưng `28 × 480`; em lấy **bản đột biến trừ đi bản gốc** để tách riêng đúng tác động của đột biến.
4. **Gom đặc trưng & mạng dự đoán (Head):** Ghép thành một vector **1.020 chiều** — gồm **480** giá trị ngay tại vị trí đột biến, **480** giá trị trung bình dọc cả chuỗi, cộng **60** đặc trưng cơ bản (one-hot amino acid gốc, amino acid mới và tỉ lệ thành phần 20 amino acid). Vector này đi qua mạng MLP gọn nhẹ (`1020 → 64 → 1`, ReLU, dropout 0,2) để xuất ra con số **ΔPSI**.
5. **Chi phí tham số (thanh xanh ở giữa):** Tổng số trọng số thực sự phải học chỉ là **249.729 tham số** (184.320 của LoRA + 65.409 của head) — chỉ bằng **0,74%** kích thước encoder gốc, rất gọn nhưng đủ để "uốn" biểu diễn protein về đúng bài toán degron.

**Nhìn xuống nửa dưới — Quy trình đánh giá lồng nhau & đối chứng:**

- **Chia tập lồng nhau (bên trái):** Em chạy **3 seed (17, 29, 43) × 5 fold ngoài = 15 lượt** *(lưu ý trung thực: cả 3 seed dùng chung một phân hoạch 5 fold ngoài nhằm đo độ ổn định huấn luyện)*. Trong mỗi lượt, 1 fold ngoài được cất làm `test` không đụng tới; 4 fold còn lại tiếp tục tách theo nhóm protein thành `inner train` và `val` (ví dụ lượt đầu: 79.050 ô train, 18.443 val, 24.919 test). Em so song song **arm B** (`WT PSI ≤ 4`, 60.364 ô) và **arm D** (toàn bộ W, 79.050 ô) trên đúng cùng tập `val` và `test`.
- **Hai hệ quy chiếu đối chứng (ở giữa):** Để chắc chắn cải thiện đến từ đâu, em đặt LoRA cạnh hai đối chứng:
  1. **9 mô hình ngôn ngữ protein đóng băng + hồi quy Ridge** (ESM-2 từ 8M đến 650M, ProtT5, Ankh… tổng cộng 540 lượt fit).
  2. **Đối chứng ghép cặp trực tiếp (frozen vs LoRA trên ESM-2 35M):** giống hệt dữ liệu, fold, seed, head và lịch học AdamW — chỉ khác duy nhất việc có gắn LoRA hay không.
- **Chọn epoch & gom OOF (biểu đồ góc dưới phải):** Dựa trên lỗi `val` MSE để chọn điểm dừng sớm (trung vị là **epoch 2** cho LoRA và **epoch 1** cho bản đóng băng), sau đó huấn luyện mới lại trên đủ 4 fold ngoài rồi dự đoán lên `test`. Ghép 5 fold và lấy trung bình 3 seed, ta thu được **dự đoán ngoài fold (OOF) cho đủ 122.412 ô của W** mà không ô nào từng rò vào tập train của chính nó.

---

### Slide 10 — Phần C: Huấn luyện cuối và bài kiểm tra bị khóa `(1:50)`
*C · Final training and the locked test*

Hết Giai đoạn B, ta đã có đầy đủ đánh giá ngoài fold trên W. Tuy nhiên, 5 mô hình tách theo 5 fold chưa phải một mô hình hoàn chỉnh để phục vụ ứng dụng hay đem chấm nguồn giữ lại T. Đó là lý do có **Giai đoạn C**, gồm 5 bước đóng gói trên làn W và bước thứ 6 mở khóa làn T:

1. **Khóa giao thức (Lock protocol):** Trước khi chạy bất kỳ dự đoán LoRA nào trên T, em chốt cứng toàn bộ kế hoạch phân tích — công thức mô hình, chỉ số đánh giá chính (MAE), đúng 2 phép so sánh đối chiếu và phương pháp bootstrap — rồi ghi nhận mã băm kế hoạch (`campaign aa4fc2b7`). Lý do chọn **arm D** được ghi rõ trước: để khớp với mốc Ridge toàn dải, không phải vì arm D có sai số thấp hơn arm B trên W.
2. **Huấn luyện lại trên toàn bộ W (Refit on W):** Lấy lại ESM-2 35M gốc, huấn luyện cả **LoRA-D** và đối chứng **frozen-D** trên **100% tập W** với 3 seed (17, 29, 43). Không tách validation nữa; cố định số epoch đúng bằng trung vị ở Giai đoạn B (**2 epoch/seed** với LoRA-D, mất khoảng 12,8 phút/epoch trên một GPU RTX 5060 Laptop).
3. **Gộp trung bình 3 seed (Seed mean):** Mỗi seed xuất ra một file checkpoint rất nhỏ (**~0,97 MB**, chỉ lưu trọng số LoRA và head). Khi suy luận, hệ thống lấy trung bình cộng điểm ΔPSI thô của cả 3 seed để giảm dao động.
4. **Hiệu chuẩn xác suất 3 lớp (Calibrate):** Fit một bộ hồi quy logistic đa thức để đổi ΔPSI thành xác suất rơi vào 3 nhóm: giảm mạnh (`≤ −1`, chiếm 1,3% trên W), trung tính (88,9%) và tăng mạnh (`≥ +1`, chiếm 9,8%). **Điểm chống rò rỉ sống còn:** bộ hiệu chuẩn này chỉ được fit trên **dự đoán ngoài fold (OOF) của W từ Giai đoạn B**, tuyệt đối không có ô nào của T lọt vào.
5. **Đóng gói mô hình cuối & kiểm khớp (Final model):** Gom 3 checkpoint và bộ hiệu chuẩn vào model card kèm mã băm. Em kiểm tra tính khớp suy luận (**parity: pass**), xác nhận mã chạy trên máy chủ web trùng khớp với mã nghiên cứu (sai lệch tối đa chỉ **3,0 × 10⁻⁶**). Từ mốc này, W đã nằm trong tập train nên chỉ dùng để chẩn đoán chứ không đánh giá lại.
6. **Mở khóa và chấm T đúng một lần (làn nét đứt cam):** Đến đây tập **T** (1.410 peptide, 39.234 ô, 730 nhóm) mới được chấm **đúng một lần duy nhất** cho 2 đối chiếu đã khóa trước: **LoRA-D vs frozen-D** và **LoRA-D vs Ridge W5-D**.

---

## Phần 4 — Kết quả thực nghiệm & Ứng dụng

### Slide 11 — Kết quả 1: Phủ dải nhãn và LoRA giảm sai số trên tập W `(1:15)`
*Result 1 · Full-range training and LoRA lower development error*

Hoàn tất quy trình A–B–C, bây giờ em xin báo cáo **3 kết quả chính** bám sát 3 nguyên tắc đề xuất.

**Kết quả 1** đánh giá dự đoán ngoài fold trên tập phát triển **W**. Chỉ số chính là **MAE vĩ mô theo peptide** — tính sai số tuyệt đối trung bình trong từng peptide rồi lấy trung bình trên các peptide (càng thấp càng tốt), kèm khoảng tin cậy bootstrap theo nhóm protein.

- **Mốc tham chiếu tối thiểu:** Vì phần lớn đột biến đơn không làm thay đổi mạnh độ bền, mốc kiểm chứng bắt buộc là luôn đoán "không có tác động" (`ΔPSI = 0`), cho MAE là **0,4369**.
- **Hiệu quả của độ phủ nhãn (Nguyên tắc 1):** Chỉ riêng việc mở rộng dữ liệu huấn luyện từ `≤ 4` sang toàn dải WT PSI đã giúp hồi quy Ridge giảm MAE từ **0,4336 xuống 0,4078**.
- **Hiệu quả của thích nghi LoRA (Nguyên tắc 2 — biểu đồ bên trái):** Hình (a) so sánh bản đóng băng (xám) và bản LoRA (xanh) ở cả hai nhánh B và D cùng từng seed riêng lẻ; hình (b) là hiệu sai số `LoRA − frozen` với khoảng tin cậy 98,75% đã hiệu chỉnh — cả hai đều nằm hẳn dưới 0. Cụ thể ở nhánh D, **LoRA-D đạt MAE 0,3650** (loại bỏ **16,5%** sai số so với mốc đoán 0), tốt hơn rõ rệt **frozen-D (0,3904**, loại bỏ 10,7%), và đạt **AUROC xếp hạng sự kiện dương 0,8536**. Trong báo cáo (RQ2, RQ3), việc đổi sang encoder đóng băng lớn hơn hay tiền huấn luyện khác điểm cuối đều thay đổi sai số ít hơn nhiều so với phủ dải nhãn và LoRA.
- **Nhìn thẳng vào giới hạn & đánh đổi:** LoRA-D không tốt hơn LoRA-B (+0,0013); ở tầng peptide bền nhất (`WT PSI > 5`), không mô hình nào thắng được mốc đoán 0; và về chi phí tính toán, LoRA mất **39,1 giây/tile trên CPU** so với chỉ **20,2 mili-giây** của Ridge hiệu chuẩn.

---

### Slide 12 — Kết quả 2: Nguồn giữ lại T — thắng cả hai đối chiếu, thua ở một tầng `(1:30)`
*Result 2 · Held-out source: both contrasts won, one stratum lost*

Đó là trên tập phát triển W. Vậy khi mang mô hình huấn luyện lại trên toàn bộ W sang chấm đúng một lần trên **nguồn giữ lại T** (1.410 peptide), lợi thế của LoRA có còn giữ được không? **Kết quả 2** trả lời qua ba ý tương ứng ba khung bên phải:

- **Thắng rõ rệt cả hai đối chiếu đã khóa (hình trên):** **LoRA-D đạt MAE 0,3470**, tốt hơn cả bản đối chứng đóng băng **frozen-D (0,3875**, giảm **0,0405**) lẫn mốc **Ridge W5-D (0,3991**, giảm **0,0522**), loại bỏ được **13,8%** sai số của mốc đoán 0 (**0,4024**). Cả hai khoảng tin cậy đều nằm hoàn toàn dưới 0.
- **Về xếp hạng và xác suất:** Xếp hạng sự kiện dương đạt **AUROC 0,9083**. Điểm Brier 3 lớp cải thiện từ **0,1291 xuống 0,1100**, nhưng sai số hiệu chuẩn riêng cho sự kiện dương (ECE) lại tăng từ **0,0384 lên 0,0523** — cho thấy không thể chỉ nhìn một điểm tổng hợp để kết luận xác suất đã hoàn hảo.
- **Vùng mô hình thất bại — kết quả âm giữ nguyên (hình dưới):** Khi tách tập T theo độ bền gốc WT PSI, lợi thế của LoRA-D thu hẹp dần và **đảo chiều ở tầng bền nhất (`WT PSI > 5`)**. Tại tầng này, đoán thẳng "không tác động" thắng LoRA-D **0,0152 PSI**, với khoảng tin cậy **[0,0051; 0,0260]** nằm hẳn trên 0 — tức là thất bại có ý nghĩa chứ không phải nhiễu ngẫu nhiên. Em đã chạy phép kiểm định đặt trước để xem liệu LoRA có thắng nhờ độ giống trình tự hay không, và kết quả đã loại trừ giả thuyết đó; cơ chế đảo chiều ở tầng `> 5` hiện vẫn chưa xác định được.

Cuối cùng, vì tập T từng được khảo sát trước nên kết quả này mang tính **post-hoc transfer**, chưa phải kiểm chứng độc lập hoàn toàn.

---

### Slide 13 — Kết quả 3: Cùng một ngân sách chọn mẫu, thu nhiều đột biến đúng hơn `(1:00)`
*Result 3 · One selection budget, more measured hits*

Sai số MAE giảm xuống nghe có vẻ trừu tượng — vậy trong thực tế phòng thí nghiệm, con số đó giúp ích gì khi nguồn lực thử nghiệm có hạn? **Kết quả 3** kiểm tra bằng mô phỏng chọn lọc cùng ngân sách (replay trên dự đoán OOF của W).

Giả sử phòng thí nghiệm chỉ đủ ngân sách thử **10 đột biến đứng đầu cho mỗi peptide** — tức tổng cộng **2.350 lượt chọn** trên 235 peptide. Nhìn đường cong ngân sách bên trái (trục ngang là số lượt chọn mỗi peptide theo thang log), đường của **LoRA-D** nằm cao hơn **Ridge W5-D** ở mọi mức ngân sách trung gian và cách rất xa chọn ngẫu nhiên.

Cụ thể tại mốc **2.350 lượt chọn** (thẻ xanh bên phải):

- **Chọn ngẫu nhiên:** Kỳ vọng chỉ trúng khoảng **230** đột biến ổn định hóa (**Precision@10 = 9,78%**).
- **Ridge W5-D:** Thu được **1.087** đột biến đúng (**46,26%**).
- **LoRA-D:** Thu được **1.260** đột biến đúng (**53,62%**) — tăng thêm **173 đột biến trúng đích** (+7,36 điểm phần trăm so với Ridge, khoảng tin cậy 97,5% `[3,36; 11,39]`).

Em nêu rõ giới hạn ngay thẻ cam phía dưới: đây là mô phỏng **hồi cứu** đếm trên số lượt chọn đột biến ở một tập đã khảo sát nhiều lần, chưa đo chi phí tiền bạc thực tế hay hiệu suất trong một thí nghiệm tiền cứu ngoài phòng lab.

---

### Slide 14 — Vì sao ứng dụng đăng ký hai mô hình mặc định? `(1:00)`
*Why two models are registered as defaults*

Qua ba kết quả, LoRA-D đều chính xác hơn rõ rệt. Vậy khi đưa vào phần mềm thực tế, câu hỏi kỹ thuật rất tự nhiên là: *tại sao em không bỏ hẳn mô hình Ridge cũ để chỉ dùng LoRA-D?*

Bảng trên slide giải thích bài toán đánh đổi này bằng chính số liệu đo thực tế:

- **Ridge hiệu chuẩn (`Calibrated ridge`, cột giữa — mô hình của benchmark giới hạn `m3-ext4.0-platt-v1`):** Được giữ làm **mặc định tích hợp và mặc định cho cấu hình công khai** vì cực nhanh (**20,2 ms/tile** ở phân vị 95, chạy mượt trên máy chủ nhỏ không GPU), khớp mã nghiên cứu tới **10⁻⁹**, có bộ hiệu chuẩn Platt đã kiểm chứng (giảm Brier từ **0,1272 xuống 0,0925**), và đặc biệt có **cổng kiểm soát miền (domain gate)** được xây và đánh giá riêng cho chính nó (**AUROC 0,9111**).
- **LoRA-D (cột phải):** Được đặt làm **mặc định trên bản cài đặt cục bộ (local)** vì có sai số thấp nhất ở cả W (`0,3650`) lẫn T (`0,3470`), đồng thời đáp ứng đủ 3 điều kiện kỹ thuật của một mô hình phục vụ (checkpoint xác định, nguồn gốc bộ hiệu chuẩn minh bạch, đạt 9/9 ca kiểm tra parity với sai lệch tối đa `3,0 × 10⁻⁶`).
- **Lý do chưa thăng LoRA-D lên mặc định công khai:** Trên CPU mỗi tile mất **39,1 giây** — chậm gấp **1.938 lần** Ridge và vượt mục tiêu phản hồi 300 ms hai bậc độ lớn, khiến việc quét cả một protein dài trở nên bất khả thi trên máy chủ nhỏ. Ngoài ra, cổng miền cũ của baseline không thể mặc nhiên coi là đúng cho một mô hình học toàn dải PSI mới.

Như câu chốt ở đáy slide: đây là **lựa chọn cấu hình phần mềm dựa trên bằng chứng kỹ thuật**, không xếp hạng hai mô hình và không làm thay đổi bất kỳ kết luận khoa học nào.

---

### Slide 15 — Tổng quan ứng dụng web *Degron Footprint* `(1:00 + ~3:00 demo)`
*Application overview · the Degron Footprint tool*

Từ cấu hình hai mô hình cùng yêu cầu minh bạch bằng chứng đó, em xây dựng ứng dụng web **Degron Footprint** xoay quanh **4 nhóm chức năng chính** ở cột bên trái:

1. **Dự đoán và xếp hạng:** Cho phép dán một chuỗi 28 amino acid hoặc chọn một tile từ protein UniProt để nhận ma trận 28 × 19, cột footprint theo từng vị trí, cấu trúc 3D AlphaFold và bảng xếp hạng đột biến; protein nguyên chiếc được chạy bằng job nền bền bỉ.
2. **Bằng chứng đứng trước con số:** Điểm em chú trọng nhất về thiết kế khoa học là **cổng miền hai tầng và cảnh báo luôn đứng trước điểm số** — đi kèm lớp phủ dữ liệu đo thực nghiệm, chú giải ClinVar, đặc điểm UniProt, chức năng nhập dữ liệu đo để đối chiếu và thẻ mô hình chuẩn DOME.
3. **Không gian làm việc:** Hỗ trợ quản lý Dự án, lịch sử chạy, lưu bản chụp (snapshot) bất biến giữ nguyên phiên bản mô hình và chú giải của ngày lưu, so sánh trực tiếp hai mô hình và xuất CSV / báo cáo HTML in PDF kèm xuất xứ.
4. **Hai mô hình, hai chế độ vận hành:** Cho phép chọn và so sánh trực tiếp giữa Ridge hiệu chuẩn và LoRA-D; hỗ trợ chế độ tài khoản (đăng nhập, phân quyền, hạn mức, bảng quản trị) lẫn chế độ một người dùng. *(Lưu ý: cấu hình công khai mới kiểm thử trên máy local, chưa triển khai lên máy chủ ngoài.)*

Bên phải là kiến trúc đóng gói bằng **Docker Compose** trên một máy: giao diện **React** đứng sau nginx, dịch vụ **FastAPI** phục vụ suy luận cả hai mô hình, **worker độc lập** lấy việc từ hàng đợi **PostgreSQL 16** (nên job không bị mất khi khởi động lại), và một tiến trình **ETL** nạp dữ liệu tham chiếu kèm kiểm tra mã băm. Đây là công cụ phần mềm đã qua kiểm thử nghiệm thu trên máy local, không phải kiểm chứng sinh học.

> **→ Chuyển sang màn hình ứng dụng:** Thực hiện kịch bản **[Demo ứng dụng trực tiếp](#demo-ứng-dụng-trực-tiếp)** (~3 phút) ở cuối tài liệu, sau đó quay lại **Slide 16**.

---

## Phần 5 — Kết luận, Tài liệu tham khảo & Dự phòng

### Slide 16 — Kết luận `(1:00)`
*Conclusions: what the evidence supports and where it stops*

> *Giữ slide này trên màn hình trong suốt phần hỏi đáp.*

Vừa rồi là phần demo trực tiếp ứng dụng. Để khép lại bài báo cáo, em xin tổng kết trung thực toàn bộ luận văn qua **3 cột**:

**1. Những gì bằng chứng ủng hộ (cột trái):**

- Phủ rộng dải nhãn WT PSI mang lại tác động lớn hơn việc chỉ tăng số cụm protein.
- Thích nghi encoder bằng LoRA giảm sai số rõ rệt so với đối chứng đóng băng ghép cặp, cả trên tập phát triển W lẫn trên nguồn giữ lại T.
- Dưới cùng một ngân sách chọn mẫu, xếp hạng của LoRA-D thu hồi được nhiều đột biến đúng hơn đáng kể so với Ridge và chọn ngẫu nhiên.
- Ứng dụng web hoàn chỉnh đã vượt qua bộ kiểm thử nghiệm thu trên máy local.

**2. Những gì đề tài chưa chứng minh được (cột giữa):**

- Chưa phải kiểm chứng độc lập hoàn toàn vì tập T từng được khảo sát trước đó.
- Không có lợi ích đồng đều ở mọi tầng — tại vùng ổn định nhất (`WT PSI > 5`), đoán "không thay đổi" vẫn thắng mô hình.
- Ba seed huấn luyện dùng chung một phân hoạch fold ngoài nên không phải ba tập kiểm tra độc lập.
- Chưa có thí nghiệm wet-lab mới, chưa khẳng định trên protein nguyên chiếc hay lâm sàng; và cấu hình công khai chưa triển khai thực tế.

**3. Hướng phát triển tiếp theo (cột phải):**

- Đánh giá trên một bộ nhãn mới hoàn toàn không tham gia vào bất kỳ quyết định thiết kế nào.
- Kiểm chứng tiền cứu giá trị của danh sách đột biến ứng viên.
- Triển khai cấu hình công khai để đo đạc hiệu năng vận hành thực tế.

---

### Slide 17 & 18 — Tài liệu tham khảo `(0:05)`
*References (1/2) & References (2/2)*

Đây là danh sách 17 tài liệu tham khảo chính được trích dẫn trên slide, đánh số theo đúng thứ tự xuất hiện để quý thầy cô tiện tra cứu trong phần hỏi đáp ạ. *(Lướt sang Slide 19)*

---

### Slide 19 — Cảm ơn `(0:10)`
*Thank you*

Phần trình bày của em đến đây là kết thúc. Em xin chân thành cảm ơn quý thầy cô trong hội đồng và TS. Hồ Quang Thái đã dành thời gian lắng nghe. Em rất mong nhận được các câu hỏi và góp ý từ hội đồng ạ.

> *Lùi lại **Slide 16** để giữ bản tóm tắt kết luận trên màn hình trong lúc Q&A.*

---

### Slide 20 — Dự phòng: Biểu diễn & các mô hình công bố *(RQ2)*
*Backup · Representation (RQ2): bigger frozen encoders and published predictors do not win*

> *Chỉ mở khi hội đồng hỏi: **"Tại sao chỉ dùng ESM-2 35M mà không dùng bản 650M lớn hơn?"** hoặc **"Mô hình của em so với PAP hay Degformer thì sao?"***

Dạ em xin phép mở slide dự phòng số 20 để trả lời câu hỏi này bằng số liệu thực nghiệm trong báo cáo:

- **Về kích thước pLM đóng băng (biểu đồ trái & thẻ trên phải):** Em đã thử nghiệm cả **9 mô hình ngôn ngữ protein đóng băng** kết hợp hồi quy Ridge trên toàn dải W (ESM-2 8M/35M/150M/650M, ESM-1b, ESM-1v, ESM C, ProtT5 và Ankh). Trục dọc của đồ thị chỉ trải trong khoảng hẹp **0,400 đến 0,407 PSI** — cả 9 mô hình chỉ chênh nhau từ **0,3995** (ESM-2 8M) đến **0,4056** (ESM-2 650M / ProtT5). Trong họ ESM-2, encoder đóng băng lớn hơn không hề giảm sai số; thêm ngữ cảnh W5 chỉ cải thiện nhẹ ở 3/9 mô hình và không có ý nghĩa thống kê. Ngay cả chọn lồng nhau trong 36 ứng viên cũng chỉ đạt **0,3945** — kém xa mức **0,3650** của LoRA-D. *(Em lưu ý thêm: đây là thí nghiệm trên đặc trưng đóng băng; việc gắn LoRA cho pLM lớn hơn em chưa thử trong giới hạn phần cứng hiện tại.)*
- **Về so sánh với các mô hình đã công bố (thẻ dưới phải — benchmark 91 peptide, chỉ số AUROC):**
  - **Ridge** của em đạt **0,8082**, vượt trội **ΔPAP đóng băng** của Voutsinos 2026 (**0,7693**, cao hơn +0,0389 với khoảng tin cậy `[+0,0216; +0,0571]`).
  - Với **Degformer**, checkpoint công bố đạt **0,9248**, nhưng khi kiểm tra thì tới **88,12%** số ô đột biến (và đủ 91/91 chuỗi gốc) đã nằm sẵn trong tệp huấn luyện của nó. Khi em huấn luyện lại sạch đúng kiến trúc Degformer trên cùng phân hoạch fold của luận văn, AUROC chỉ còn **0,7500** — thấp hơn Ridge tới **0,0582**.

---

## Demo ứng dụng trực tiếp
*Thời lượng mục tiêu: ~3:00 (5 chặng, không chờ suy luận lạnh trên sân khấu)*

> **Vì sao chọn chuỗi kịch bản này?** Chuỗi 5 chặng dưới đây kết nối trực tiếp với **Slide 8** (`A6NMZ7` `L5D = +1,73`), **Slide 14** (`LoRA-D` vs `Ridge`) và **Slide 15** (worker bền bỉ + minh bạch nguồn gốc), giúp trình diễn trọn vẹn 5 tính năng thuyết phục nhất của ứng dụng:
>
> 1. **Bản đồ 98 tile có cổng miền trực quan** (phân biệt bằng ký hiệu hình học + chữ, không phụ thuộc màu).
> 2. **UX "Bằng chứng trước điểm số" + Ma trận 28 × 19 + Lớp phủ & Độ phân tán 3 seed** (đối chiếu ngay `L5D` và 3 biến thể ClinVar).
> 3. **Cấu trúc 3D AlphaFold cục bộ** tô đồng bộ theo Footprint, xoay trực tiếp và đối chiếu độ tin cậy `pLDDT`.
> 4. **Bản chụp bất biến & So sánh trực tiếp 2 mô hình** (`LoRA-D` vs `Ridge` chạy tức thì).
> 5. **Job nền bền bỉ trên cả protein dài `PTEN`** (cổng miền tự động từ chối 2/17 cửa sổ ngoài miền) + **Thẻ mô hình chuẩn DOME**.

### Nhịp độ nhanh trên sân khấu

| Mốc | Chặng | Điểm nhấn |
| --- | --- | --- |
| `0:00 – 0:10` | Mở rào ranh giới | Khẳng định giới hạn công cụ ngay câu đầu |
| `0:10 – 0:45` | 1. Chọn `A6NMZ7` → tile 28 | Bản đồ 98 tile phân miền rõ; mở kết quả LoRA-D tức thì nhờ cache |
| `0:45 – 1:45` | 2. Ma trận, Lớp phủ, Seed SD & 3D | Cảnh báo trước điểm số; `L5D` nối Slide 8; xoay khối 3D tô Footprint / pLDDT |
| `1:45 – 2:25` | 3. Lưu bản chụp & So sánh 2 mô hình | Snapshot bất biến; đối chiếu trực tiếp LoRA-D vs Ridge (nối Slide 14) |
| `2:25 – 2:55` | 4. Mở job cả protein `PTEN` | Worker độc lập + Footprint 2 làn + cổng miền từ chối 2/17 cửa sổ ngoài miền |
| `2:55 – 3:10` | 5. Chốt nhanh Thẻ mô hình *(nếu còn giờ)* | Thẻ DOME, SHA-256 trọng số, xuất báo cáo → quay về Slide 16 |

---

### Mở rào `(0:00 – 0:10)`

**Thao tác:** Đứng sẵn ở trang chủ `http://127.0.0.1:8080` (đã đăng nhập, giao diện sáng, tiếng Việt).

**Lời nói:**
Trước khi thao tác, em xin nhắc lại đúng ranh giới của hệ thống: *Degron Footprint* là công cụ phần mềm trên benchmark phát triển dùng để tra cứu và hỗ trợ ưu tiên nghiên cứu — không phải kiểm chứng sinh học hay công cụ chẩn đoán.

---

### Chặng 1 — Tìm protein `A6NMZ7` & Bản đồ tile có cổng miền `(0:10 – 0:45)`

**Thao tác:**
1. Bấm **Phân tích mới** → chọn tab **Chọn một protein**.
2. Gõ **`A6NMZ7`** → chọn **COL6A6 (`A6NMZ7`)** để mở bản đồ 98 tile.
3. Lướt chuột qua vài ô xanh đậm / gạch chéo / viền chấm → bấm **tile 28** (`residue 622–649`).
4. Bấm **Dự đoán tile này** → hộp thoại *"Mô hình này chậm"* hiện ra → bấm **Vẫn chạy** *(mở ngay nhờ cache đã làm nóng sẵn)*.

**Lời nói:**
Em chọn thử protein **`A6NMZ7` (COL6A6)** — dài 2.263 residue, chia thành 98 cửa sổ 28 amino acid. Trên bản đồ tile, mỗi trạng thái miền đều được mã hóa bằng cả **ký hiệu hình học và chữ** chứ không chỉ tô màu: ô xanh đậm là *trong miền*, gạch chéo là *ngoài miền*, viền chấm là *phép đo không tin cậy* hoặc *chưa biết*.

Em bấm vào đúng **tile 28** (residue 622–649, PSI đo được 1,88) — đây chính là peptide ví dụ ở Slide 8. Bản cài local đang dùng mặc định **LoRA-D**; vì suy luận trên CPU chậm nên ứng dụng chủ động hiện cảnh báo trước khi chạy. Em bấm **Vẫn chạy**, và kết quả mở lên ngay lập tức vì đã được làm nóng cache trước buổi bảo vệ.

---

### Chặng 2 — Bằng chứng trước điểm số, Ma trận 28 × 19 & 3D AlphaFold `(0:45 – 1:45)`

**Thao tác:**
1. Chỉ từ trên xuống trên dải đầu trang: **Miền** → **Cảnh báo** → **Bằng chứng**.
2. Bật hai lớp phủ: **`ΔPSI đo được`** và **`Biến thể ClinVar`**.
3. Cuộn nhẹ xuống ma trận → bấm đúng ô **`L5D`** (hàng **`5 L`**, cột **`D`**) để mở thẻ chi tiết bên phải.
4. Đổi nhanh mục **Cách xem**: **`Xác suất P(ΔPSI ≥ 1)`** → **`Độ phân tán giữa các seed`** → quay lại **`Xác suất P(ΔPSI ≥ 1)`**.
5. Cuộn xuống mục **Cấu trúc dự đoán** → bấm **Hiện cấu trúc dự đoán** → kéo xoay khối 3D một vòng → bấm **`Tô theo pLDDT`**.

**Lời nói:**
Trên trang kết quả, mọi thông tin đều theo thứ tự **"bằng chứng đứng trước điểm số"**: đầu tiên là trạng thái miền, ngay sau đó là hộp **Cảnh báo** ghi rõ *tile này thuộc tập huấn luyện nên điểm số không phải ước lượng ngoài mẫu*, rồi mới tới nhãn bằng chứng và ma trận 28 × 19.

Cạnh ma trận là **cột Footprint** lấy trung bình 19 phép thay thế ở mỗi vị trí để nhận diện nhanh những điểm nhạy cảm. Khi em bật hai lớp phủ **`ΔPSI đo được`** và **`Biến thể ClinVar`** (tile này có 3 biến thể VUS — hệ thống ghi rõ số đo chỉ là tham chiếu huấn luyện, còn ClinVar không phải chẩn đoán) rồi bấm đúng ô **`L5D`**, bảng chi tiết bên phải hiện đầy đủ xác suất, điểm thô, thứ hạng và khớp ngay với con số đo **+1,73** ở Slide 8.

Ngoài xác suất và điểm thô, người dùng có thể chuyển sang **Độ phân tán giữa các seed** để quan sát mức chênh giữa 3 seed của ensemble LoRA-D — kèm chú thích rõ đây không phải khoảng tin cậy.

Cuộn xuống ngay dưới ma trận là **trình xem 3D AlphaFold cục bộ** (`AF-A6NMZ7-F1`, đọc trực tiếp từ đĩa máy này mà không gửi dữ liệu ra ngoài). Khung 3D tự phóng to vào đúng 28 residue của tile 28 và tô màu **đồng bộ theo đúng thang Footprint** của ma trận; xoay nhẹ ta quan sát được hình học vùng degron. Chuyển sang **Tô theo pLDDT**, ứng dụng nhắc rõ vùng dưới 70 là không tin cậy để người dùng không diễn giải quá mức.

---

### Chặng 3 — Bản chụp bất biến & So sánh 2 mô hình `(1:45 – 2:25)`

**Thao tác:**
1. Cuộn lên đầu trang → bấm **Lưu vào dự án** → chọn **`Demo bảo vệ 15/12`** → bấm **Lưu**.
2. Trên trang **Phân tích đã lưu**, chỉ banner xanh *"Bản chụp đã lưu"* và 5 tab phân tích.
3. Bấm tab **`Mô hình khác`** → bấm **So sánh với mô hình khác** *(đối chiếu với `m3-ext4.0-platt-v1`, chạy gần như tức thì; hoặc mở bản so sánh đã lưu sẵn)*.
4. Cuộn nhanh qua chỉ số **Spearman ρ / Jaccard top 10%**, **biểu đồ phân tán**, **bản đồ nhiệt chênh lệch (`B − A`)** và bảng **Các bất đồng lớn nhất**.

**Lời nói:**
Các lượt dự đoán nhanh không tự lưu vào cơ sở dữ liệu. Chỉ khi người dùng chủ động bấm **Lưu vào dự án**, hệ thống mới tạo một **bản chụp bất biến (snapshot)** — giữ nguyên phiên bản mô hình, cổng miền và chú giải của đúng ngày hôm đó, mở lại sau này sẽ không bao giờ tính lại làm lệch số liệu.

Trên bản phân tích đã lưu, ngoài các tab đối chiếu với dữ liệu thực nghiệm CSV/TSV hay xem danh sách ứng viên, em minh họa trực tiếp ý ở Slide 14 bằng tab **Mô hình khác**: so sánh ngay **LoRA-D** với **Ridge hiệu chuẩn (`m3-ext4.0-platt-v1`)**. Vì Ridge chỉ mất khoảng 20 mili-giây nên màn hình so sánh mở ra ngay: có biểu đồ phân tán, bản đồ nhiệt chênh lệch giữa hai mô hình, hệ số đồng thuận Spearman và bảng các đột biến bất đồng lớn nhất — đi kèm banner nhắc rõ đây là **so sánh mô tả**, chỉ ra chỗ giống và khác chứ không khẳng định mô hình nào đúng.

---

### Chặng 4 — Quét cả protein dài bằng Job bền bỉ: `PTEN` `(2:25 – 2:55)`

**Thao tác:**
1. Trên thanh đường dẫn (breadcrumb) bấm **`Demo bảo vệ 15/12`**.
2. Bấm tab **`Job`** → mở job **`PTEN` (`P60484`)** đã chạy sẵn bằng Ridge hiệu chuẩn.
3. Chỉ thanh **Độ phủ protein** rồi cuộn xuống biểu đồ **Footprint dọc theo protein**.

**Lời nói:**
Đó là phân tích trên một tile 28 amino acid; còn với cả một protein dài hàng trăm residue thì sao? Hệ thống tách sang **job nền bền bỉ** chạy trên một worker độc lập đọc hàng đợi PostgreSQL — dù tắt trình duyệt hay khởi động lại container, tiến độ vẫn giữ nguyên.

Đây là job quét toàn bộ protein **`PTEN`** (403 residue, tách thành 17 cửa sổ 28 residue bước trượt 23; đoạn cuối 397–403 không đủ một cửa sổ đầy đủ), chạy bằng Ridge hiệu chuẩn hết khoảng 4 giây. Điểm đáng chú ý về thiết kế an toàn là trạng thái **Một phần**: **15 cửa sổ** trong miền được chấm thành công, còn **2 cửa sổ ngoài miền bị cổng miền tự động từ chối** và hiển thị bằng **ô nét đứt màu xám** trên biểu đồ Footprint hai làn xen kẽ. Năm residue chồng lấn giữa các cửa sổ kế tiếp được giữ tách biệt ở hai làn chứ không lấy trung bình, và bấm vào từng cửa sổ đều mở được ma trận 28 × 19 chi tiết của nó.

---

### Chặng 5 — Chốt nhanh tính minh bạch *(2:55 – 3:10, nếu còn giờ)*

**Thao tác:**
1. Bấm **Mô hình & bằng chứng** trên thanh điều hướng → lướt nhanh khung **SHA-256 của trọng số** và bảng **Tóm tắt DOME**.
2. Chuyển lại cửa sổ slide → **Slide 16 — Kết luận**.

**Lời nói:**
Cuối cùng, mọi con số trên ứng dụng đều truy vết đầy đủ tại trang **Mô hình & bằng chứng** với thẻ mô hình chuẩn **DOME**, mã băm trọng số **SHA-256**, quần thể hiệu chuẩn và các giới hạn đã biết; kết quả cũng xuất được ra CSV hoặc báo cáo HTML in PDF kèm xuất xứ, hỗ trợ song ngữ Việt – Anh và giao diện sáng/tối.

Em xin quay về **Slide 16** để tổng kết bài trình bày ạ.

---

### Checklist chuẩn bị trước buổi bảo vệ

1. **Khởi động stack Docker local:** `make -C system/app docker-up`, kiểm 4 container healthy (`docker ps`), giao diện tại `http://127.0.0.1:8080`.
2. **Nạp dữ liệu demo & làm nóng cache** *(chạy lại sau mỗi lần container `api` khởi động lại)*:
   ```bash
   cd system/demo-video && DEMO_EMAIL=<email> DEMO_PASSWORD=<password> node live-check.mjs prepare
   ```
3. **Kiểm nhanh 2 điểm nhấn trước giờ G:**
   - Mở thử `A6NMZ7` tile 28 → bấm **Hiện cấu trúc dự đoán** để chắc chắn WebGL/3Dmol dựng mượt trên máy chiếu.
   - Bấm thử **So sánh với mô hình khác** (`m3-ext4.0-platt-v1`) một lần trong bản phân tích đã lưu để có sẵn liên kết mở tức thì nếu cần.
4. **Cửa sổ trình duyệt trình chiếu:** ~1440 × 900, giao diện **Sáng**, ngôn ngữ **VI**, đã đăng nhập, không tab thừa, đã bấm **Bỏ qua hướng dẫn** một lần để không hiện thẻ "Bắt đầu · bước 1/4".
5. **Quy tắc sống còn trên sân khấu:** **Không** chấm tile mới chưa có cache và **không** chạy job cả protein bằng LoRA-D (~52 s/tile khi lạnh). Nếu mất cache, bỏ bước *Dự đoán* ở Chặng 1 và mở thẳng phân tích `A6NMZ7` tile 28 đã lưu trong dự án **`Demo bảo vệ 15/12`**.

### Trả lời nhanh câu hỏi từ màn hình demo

- **Màn hình ghi "khoảng 53,8 s/tile", còn slide ghi 39,1 s?** Số trên màn hình là thời gian đo trực tiếp trên chính máy đang chạy dịch vụ; 39,1 s là phép đo benchmark trong báo cáo. Cả hai đều cho thấy LoRA-D chậm hơn Ridge hai bậc độ lớn, nên job protein dài dùng Ridge.
- **"Cửa sổ không chấm được: không có" nhưng sao PTEN có 2 cửa sổ bị từ chối?** Dòng "Cửa sổ không chấm được" chỉ đếm cửa sổ chứa ký tự amino acid không chuẩn. Hai cửa sổ bị từ chối là do **cổng miền** chặn vì nằm ngoài miền huấn luyện, hiện thành ô nét đứt trên biểu đồ Footprint.
- **Tại sao tile nằm trong tập huấn luyện lại có cảnh báo?** Để người dùng không hiểu nhầm điểm tốt trên tile đó là năng lực tổng quát ngoài mẫu; nguyên tắc thiết kế của hệ thống là luôn hiển thị giới hạn bằng chứng trước điểm số.
- **Ứng dụng đã triển khai lên mạng chưa?** Chưa — hiện chạy trên stack Docker cục bộ; cấu hình công khai (tài khoản, phân quyền, hạn mức, quản trị) đã cài đặt và kiểm thử cục bộ nhưng chưa triển khai lên máy chủ ngoài.
