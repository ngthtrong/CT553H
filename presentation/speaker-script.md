
> **3 lưu ý nhỏ trước khi đọc kịch bản:**
>
> 1. **Slide 3:** Trong dàn ý bạn có gõ *"đột biến đơn tế bào"* — khi nói trước hội đồng cần đổi thành **"đột biến đơn (thay thế đúng 1 amino acid)"** để chuẩn xác về sinh học.
> 2. **Slide 4:** Hai ý về *Sinh học tổng hợp* và *PROTAC/TPD* đã được rút gọn ngắn gọn, nhưng nên đặt ở vai trò **"bối cảnh ứng dụng rộng hơn giải thích vì sao dữ liệu $\Delta\text{PSI}$ có giá trị"**, rồi dẫn ngay sang bài toán số lượng tổ hợp và giữ đúng ranh giới của luận văn (chỉ dự đoán $\Delta\text{PSI}$ trên thử nghiệm GPS, không khẳng định thiết kế thuốc hay kết luận lâm sàng trực tiếp).
> 3. **Phân bổ thời gian (~19–20 phút, gồm 3 phút demo):** Slide 1–4 (~2:15) · Slide 5–6 (~2:15) · **Slide 7–10 Phương pháp A/B/C (~6:00 — trọng tâm)** · Slide 11–14 Kết quả & 2 model (~4:45) · Slide 15 Ứng dụng + Demo (~4:00) · Slide 16–19 Kết luận & cảm ơn (~1:15). Slide 20 chỉ mở khi hỏi đáp.

---

### Slide 1 — Trang bìa `[0:20]`

*Tiêu đề slide: Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application*

> Em xin kính chào quý thầy cô trong hội đồng. Em tên là **Nguyễn Thanh Trọng**, sinh viên ngành Kỹ thuật phần mềm, thực hiện luận văn tốt nghiệp dưới sự hướng dẫn của **TS. Hồ Quang Thái**.
>
> Hôm nay em xin trình bày đề tài: **"Dự đoán tác động của đột biến amino acid đơn lên chỉ số PSI trong thử nghiệm báo cáo degron và xây dựng ứng dụng web"**. Nói ngắn gọn, đề tài của em gồm hai phần gắn liền nhau: một là xây dựng và đánh giá nghiêm ngặt mô hình dự đoán tác động của đột biến đơn lên tín hiệu phân hủy protein, và hai là xây dựng một ứng dụng web hoàn chỉnh để người dùng có thể tra cứu, phân tích các dự đoán đó.

---

### Slide 2 — Tổng quan bài trình bày `[0:20]`

*Tiêu đề slide: Presentation overview*

> Bài trình bày của em hôm nay gồm **4 phần chính**:
>
> 1. **Mở đầu và lý do nghiên cứu (Slide 3–4):** Bài toán sinh học đang giải quyết là gì và vì sao chúng ta cần dự đoán bằng máy học.
> 2. **Công trình trước và đề xuất của đề tài (Slide 5–6):** Các nghiên cứu hiện có đã làm tới đâu, còn thiếu gì, và công thức huấn luyện mà em đề xuất.
> 3. **Phần trọng tâm nhất — Quy trình huấn luyện từ tổng quan đến chi tiết (Slide 7–10):** Em sẽ dành thời gian nhiều nhất ở đây để đi kỹ qua 3 giai đoạn **A, B, C** từ dữ liệu thô đến mô hình cuối cùng.
> 4. **Kết quả huấn luyện, tổng quan ứng dụng và demo trực tiếp (Slide 11–16):** Trình bày các kết quả thực nghiệm, giải thích vì sao hệ thống có hai mô hình mặc định, giới thiệu ứng dụng web, chạy demo trực tiếp khoảng 3 phút, và kết luận.

---

### Slide 3 — Bài toán sinh học & phạm vi `[0:55]`

*Tiêu đề slide: One amino-acid change can alter a degradation signal*

> Để hội đồng dễ hình dung, em xin đi từ bức tranh sinh học cơ bản nhất.
> Cơ thể chúng ta được cấu tạo từ hàng nghìn tỷ tế bào. Bên trong tế bào liên tục sản sinh ra rất nhiều loại **protein**, mỗi loại đảm nhận một công việc khác nhau như xúc tác phản ứng hóa học, vận chuyển chất, truyền tín hiệu hay tạo cấu trúc cho tế bào.
>
> Tuy nhiên, protein không tồn tại mãi mãi. Khi hoàn thành nhiệm vụ hoặc bị hư hỏng, chúng cần được dọn dẹp, phân hủy đúng lúc để giữ cân bằng cho tế bào. Và **degron** chính là một đoạn trình tự ngắn nằm trên protein, đóng vai trò như chiếc **"nhãn hết hạn"** — nó báo cho hệ thống xử lý của tế bào (hệ ubiquitin–proteasome như sơ đồ phía trên bên phải) biết khi nào cần đưa protein này đi phân hủy.
>
> Trong tế bào, chuỗi protein có thể chịu nhiều loại đột biến khác nhau. Đề tài này tập trung vào **đột biến đơn** — tức là chỉ thay đổi **đúng 1 amino acid** trong một đoạn peptide dài 28 amino acid. Chỉ một thay đổi nhỏ như vậy cũng có thể làm chiếc "nhãn hết hạn" này yếu đi, mạnh lên hoặc biến mất, và ta không thể chỉ nhìn tên amino acid mà đoán được kết quả.
>
> Để đo lường mức độ hoạt động của degron, người ta dùng **thí nghiệm GPS** (Global Protein Stability): gắn đoạn peptide vào một "đèn báo" phát huỳnh quang trong tế bào rồi đo độ sáng để quy ra **chỉ số PSI** từ **1** (phân hủy nhanh, kém bền) đến **6** (bền).
>
> Như sơ đồ dưới bên phải, bài toán của em là bài toán hồi quy liên tục: cho chuỗi gốc và 1 vị trí thay thế, hãy dự đoán **$\Delta\text{PSI} = \text{PSI}(\text{đột biến}) - \text{PSI}(\text{gốc})$**. Em cũng xin nói rõ ranh giới ngay từ đầu: mô hình chỉ dự đoán con số $\Delta\text{PSI}$ của thử nghiệm GPS này; **không** dự đoán enzyme E3 cụ thể nào gây phân hủy, **không** suy ra thời gian sống của protein nguyên chiếc trong cơ thể thật, và **không** kết luận bệnh lý lâm sàng.

---

### Slide 4 — Vì sao bài toán này cần thiết? `[0:45]`

*Tiêu đề slide: Why this is necessary: substitutions outnumber what any assay can measure*

> Vậy tại sao việc hiểu và dự đoán $\Delta\text{PSI}$ lại quan trọng? Ở bức tranh ứng dụng rộng hơn, dữ liệu về mức độ thay đổi độ bền của degron phục vụ cho hai hướng rất lớn trong sinh học hiện đại:
>
> - **Thứ nhất, trong sinh học tổng hợp:** giúp thiết kế các "công tắc sinh học" (degron nhân tạo) với tốc độ phân hủy tinh chỉnh chính xác để chủ động kiểm soát nồng độ protein mục tiêu trong tế bào.
> - **Thứ hai, trong thiết kế thuốc phân hủy protein mục tiêu (TPD)** như PROTAC hay molecular glues: giúp gợi ý vùng bề mặt tương tác hiệu quả với E3 ligase và cảnh báo sớm các vị trí dễ phát sinh đột biến kháng thuốc.
>   *(Tất nhiên, như em đã giới hạn ở slide trước, luận văn này không trực tiếp thiết kế thuốc mà giải bài toán nền tảng phía trước là dự đoán $\Delta\text{PSI}$.)*
>
> Lý do cốt lõi khiến chúng ta bắt buộc phải dùng mô hình tính toán nằm ở **bài toán số lượng tổ hợp** trên hình:
>
> - Hãy nhìn phía bên trái: chỉ riêng **1 đoạn peptide dài 28 amino acid**, mỗi vị trí có **19 cách thay thế** sang amino acid khác, nghĩa là chỉ 1 đoạn ngắn đã có **$28 \times 19 = 532$ trường hợp đột biến đơn**. Nhân con số này với hàng nghìn protein trong tế bào thì không gian đột biến là cực kỳ khổng lồ.
> - Nhìn sang khung nhỏ bên phải: ngay cả bộ dữ liệu thực nghiệm lớn và tốt nhất hiện có cho bài toán này (của Zhang và cộng sự, 2023) cũng chỉ đo gần kín được **235 peptide** bão hòa, thêm **1.410 peptide** quét (mỗi vị trí chỉ thử đúng 1 trên 19 cách đổi), còn tuyệt đại đa số các peptide khác đều **chưa được đo trường hợp nào**.
>
> Khoảng trống không nằm ở việc đo chưa kỹ một peptide, mà ở việc thí nghiệm không thể nào chạy kịp quy mô tổ hợp. Vì vậy, câu hỏi đặt ra là: *với một peptide chưa từng được đo, đột biến nào đáng để phòng thí nghiệm ưu tiên thử trước?*

---

### Slide 5 — Công trình trước: đã có gì, còn thiếu gì, đề tài làm gì? `[1:15]`

*Tiêu đề slide: Prior work: what exists, what is missing, what this thesis adds*

> Trước khi thiết kế giải pháp, em khảo sát các công trình liên quan và chọn lọc **5 đại diện tiêu biểu** trên slide, mỗi công trình giữ một vai trò rõ ràng:
>
> 1. **Zhang và cộng sự (2023):** Đây là **nguồn nhãn thực nghiệm** chính mà đề tài sử dụng — cung cấp các đoạn peptide 28 amino acid và chỉ số PSI từ sàng lọc GPS.
> 2. **Voutsinos và cộng sự (2026) — mô hình PAP:** Là **mô hình dự đoán gần nhất** với bài toán của em, dùng mạng CNN dự đoán độ phong phú peptide rồi lấy hiệu giữa bản đột biến và bản gốc.
> 3. **Zheng và cộng sự (2024) — MetaDegron:** Là một **bài toán lân cận** — họ dự đoán xem *E3 ligase nào* nhận diện degron, chứ không dự đoán một đột biến đơn làm dịch chuyển PSI bao nhiêu.
> 4. **Degformer (Alpine2048, 2026):** Là **kiến trúc gần nhất** (một mô hình Transformer mã nguồn mở, chưa qua bình duyệt). Tuy nhiên, khi em kiểm tra thì checkpoint công bố của nó đã chứa sẵn phần lớn dữ liệu kiểm thử trong tập huấn luyện — tức là bị rò rỉ dữ liệu.
> 5. **Bernett và cộng sự (2024):** Đây là công trình cảnh báo về **rủi ro đánh giá trong học máy sinh học** — nếu chia dữ liệu ngẫu nhiên khiến các chuỗi protein tương đồng nằm ở cả hai bên train và test, điểm số sẽ bị thổi phồng ảo.
>
> Từ 5 mốc đó, **khoảng trống hiện tại** rất rõ: các công trình đo trên những đầu ra khác nhau nên không so sánh trực tiếp được; chưa có nghiên cứu nào so sánh có kiểm soát giữa việc **tinh chỉnh mô hình ngôn ngữ protein (LoRA)** với **bản đóng băng (frozen)** trên đúng bài toán $\Delta\text{PSI}$ này; và cần một thiết kế đánh giá chặt chẽ chống rò rỉ.
>
> Do đó, **đề tài của em** tập trung giải đúng 1 bài toán hồi quy $\Delta\text{PSI}$, so sánh ghép cặp công bằng giữa LoRA và bản đóng băng trên cùng dữ liệu, cùng fold, cùng seed, chia fold theo nhóm protein, khóa chặt tập kiểm tra và báo cáo trung thực cả những trường hợp mô hình thất bại.

---

### Slide 6 — Đề xuất phương pháp: Trước và Sau `[1:00]`

*Tiêu đề slide: Proposal: a wider label range, an adapted encoder, a locked test*

> Trên slide này, em tóm tắt đề xuất của mình theo cách đối chiếu **Trước → Sau** giữa công thức cơ sở ở giai đoạn đầu nghiên cứu và công thức đề xuất hiện tại qua 4 khía cạnh:
>
> - **Về nhãn huấn luyện:** Trước đây chỉ học trên vùng hẹp những peptide kém bền ($\text{WT PSI} \le 4$); nay mở rộng ra **toàn bộ dải WT PSI** với **235 peptide** và **122.412 ô đột biến**.
> - **Về mô hình:** Trước đây dùng hồi quy tuyến tính **Ridge** trên 180 đặc trưng trình tự; nay đề xuất dùng mô hình ngôn ngữ protein **ESM-2 35M kết hợp bộ thích nghi LoRA**, đồng thời vẫn giữ Ridge có ngữ cảnh $\pm 5$ vị trí làm mốc tham chiếu cố định để đối chứng.
> - **Về cách đánh giá:** Trước đây chỉ đánh giá trên benchmark giới hạn 91 peptide; nay chia **fold theo nhóm protein (MMseqs2)** trên tập phát triển **W**, và có thêm nguồn giữ lại **T** chỉ chấm đúng một lần.
> - **Về đầu ra:** Không chỉ trả về con số $\Delta\text{PSI}$ thô mà bổ sung thêm **xác suất 3 lớp đã được hiệu chuẩn** (giảm mạnh, trung tính, tăng mạnh).
>
> Tất cả gói gọn trong **3 nguyên tắc cốt lõi** ở phía dưới slide: **(1) Phủ rộng dải nhãn**, **(2) Thích nghi mô hình nhưng luôn có đối chứng ghép cặp**, và **(3) Khóa chặt quy trình kiểm tra**.

---

### Slide 7 — Tổng quan quy trình huấn luyện (Mở đầu phần trọng tâm A–B–C) `[0:40]`

*Tiêu đề slide: Methodology: the whole training pipeline in three parts*

> Bây giờ em xin đi vào **phần quan trọng nhất của bài báo cáo**: quy trình huấn luyện từ đầu đến cuối.
>
> Toàn bộ quy trình được thiết kế như một **đường ray chạy từ trái sang phải gồm 7 chặng**, chia thành **3 giai đoạn lớn (a, b, c)** tương ứng với 3 slide chi tiết tiếp theo:
>
> - **Phần a — Dữ liệu (chặng 1 đến 4):** Từ thí nghiệm GPS công khai, đổi số đếm đọc thành PSI, tính nhãn $\Delta\text{PSI}$, gom nhóm protein bằng MMseqs2 và chia 5 fold ngoài.
> - **Phần b — Phát triển lồng nhau trên tập W (chặng 5):** Huấn luyện và đánh giá chéo lồng nhau qua 3 seed × 5 fold, so sánh hai họ mô hình (Ridge trên đặc trưng đóng băng và ESM-2 35M đóng băng/LoRA) để tạo ra dự đoán ngoài fold cho toàn bộ 122.412 ô của W.
> - **Phần c — Huấn luyện cuối và khóa bài kiểm tra (chặng 6 và 7):** Khóa giao thức trước, huấn luyện lại trên toàn bộ tập W, hiệu chuẩn xác suất và đóng gói mô hình cuối cùng.
>
> Quý thầy cô xin đặc biệt chú ý **đường ray nét đứt màu cam ở bên dưới**: đây là **nguồn giữ lại T** (1.410 peptide). Tập T tách ra ngay từ chặng 4 và bị khóa hoàn toàn — nó **không bao giờ** đi vào quá trình huấn luyện, chọn tham số hay hiệu chuẩn; nó chỉ quay lại gặp đường ray chính **đúng 1 lần duy nhất ở cuối cùng** để chấm điểm đánh giá. Sau đây em xin đi sâu vào từng phần A, B và C.

---

### Slide 8 — Phần A: Thu thập và xử lý dữ liệu `[1:50]`

*Tiêu đề slide: A · Data collection and processing*

> Ở **Phần A**, câu hỏi là làm sao biến dữ liệu phòng thí nghiệm thô thành bộ nhãn chuẩn và chia tập không bị rò rỉ? Quy trình gồm 4 bước từ trái sang phải:
>
> - **Bước 1 — Thí nghiệm GPS (cột 1):** Dữ liệu lấy từ công bố công khai của Zhang và cộng sự (2023) kèm trình tự chuẩn từ UniProt (mọi phiên bản và mã băm tệp đều được ghi nhận). Trong thí nghiệm, mỗi đoạn peptide 28 amino acid được gắn vào protein phát sáng GFP (đi kèm DsRed làm mốc tham chiếu), đưa vào tế bào. Tế bào sau đó đi qua máy phân loại để chia vào **6 ống (bin 1 đến 6)** dựa trên tỉ lệ sáng GFP/DsRed: bin 1 là kém bền (phân hủy nhanh), bin 6 là rất bền. Thí nghiệm chạy hai nửa lặp độc lập (`half a` và `half b`). Ngay phía dưới cột 1, quý thầy cô thấy dữ liệu thật của một ô đột biến ví dụ là **`L5D`** (đổi vị trí số 5 từ L sang D): số lượt đọc của nó dồn hẳn sang các bin 4, 5, 6 — chứng tỏ đột biến này làm peptide bền lên.
> - **Bước 2 — Từ số đọc sang PSI và lọc chất lượng (cột 2):** Máy giải trình tự đếm số lượt đọc trong từng bin. Chỉ số **PSI** được tính rất trực quan là **trung bình có trọng số theo số thứ tự bin**: $\text{PSI} = \frac{\sum \text{bin} \times \text{reads}}{\sum \text{reads}}$. Ở biểu đồ phân bố bên dưới, em đặt ngưỡng kiểm soát chất lượng (**QC**) tối thiểu **10 lượt đọc cho mỗi ô** (thực tế trung vị đạt khoảng 327 đọc/ô) và ít nhất 10 ô đồng nghĩa hợp lệ mỗi nửa để tính mốc gốc. Điểm quan trọng ở đây là em **không loại bỏ bất kỳ peptide nào chỉ vì bản gốc của nó quá bền hay kém bền**.
> - **Bước 3 — Tính nhãn $\Delta\text{PSI}$ (cột 3):** Với mỗi đột biến, lấy PSI của bản đột biến trừ đi PSI của bản gốc (tính từ trung vị các ô đồng nghĩa trong cùng nửa thí nghiệm), rồi lấy trung bình hai nửa. Kết quả cho mỗi peptide là một **ma trận hiệu ứng $28 \times 19$** (tối đa 532 ô). Nhìn trên bản đồ nhiệt thật của peptide ví dụ `A6NMZ7`: ô khoanh tròn **`L5D`** có $\Delta\text{PSI} = +1,73$ (màu cam ấm biểu thị làm ổn định mạnh, màu xanh dương là làm kém bền). Từ đây ta cũng định nghĩa các sự kiện mạnh để đánh giá phụ trợ: $\Delta\text{PSI} \ge +1$ là sự kiện ổn định hóa (dương), $\le -1$ là bất ổn hóa (âm).
> - **Bước 4 — Gom nhóm protein và chia fold (cột 4):** Nếu chia ngẫu nhiên từng ô đột biến, mô hình sẽ "học thuộc lòng" các peptide gần giống nhau ở cả tập train và test. Vì vậy em dùng **MMseqs2** để gom các protein tương đồng trình tự lại thành **221 nhóm protein**, rồi chia thành **5 fold ngoài cố định** (mỗi fold 47 peptide) — bảo đảm nguyên tắc: *một nhóm protein chỉ được nằm trọn bên tập huấn luyện hoặc bên tập kiểm tra*.
>   Biểu đồ histogram dưới cùng cho thấy phân bố độ bền gốc ($\text{WT PSI}$) của 235 peptide theo 4 tầng: **91** ($\le 3$), **85** (3–4), **36** (4–5) và **23** ($> 5$). Đường vạch xanh tại mốc 4 chính là ranh giới giữa nhánh **arm B** (chỉ học $\le 4$) và nhánh **arm D** (học toàn bộ).
> - **Kết quả đầu ra của Phần A (hai làn phía đáy slide):** Ta tách bạch hai tập không chồng lấn nhóm protein:
>
>   - Làn trên là tập phát triển **W**: **235 peptide**, **122.412 ô**, đo bão hòa đủ 19 cách đổi, **221 nhóm**.
>   - Làn nét đứt dưới là nguồn giữ lại **T**: **1.410 peptide**, **39.234 ô** (dữ liệu quét R/A/S, **730 nhóm**). Em cũng ghi chú minh bạch ngay trên hình là tập T đã từng được khảo sát sơ bộ ở bước trước nên đánh giá cuối cùng là **post-hoc transfer**, không phải tập độc lập hoàn toàn.

---

### Slide 9 — Phần B: Phát triển lồng nhau trên tập W `[2:10]`

*Tiêu đề slide: B · Nested development on W*

> Sang **Phần B**, đây là trái tim của quá trình huấn luyện và so sánh mô hình trên tập phát triển **W**. Em chia slide làm hai nửa: **nửa trên là kiến trúc bên trong mô hình LoRA-D**, và **nửa dưới là quy trình chia tập lồng nhau cùng các đối chứng công bằng**.
>
> **Nhìn vào nửa trên — Luồng xử lý (forward pass) của LoRA-D:**
>
> 1. **Đầu vào:** Chỉ gồm đúng hai chuỗi 28 ký tự — chuỗi gốc (`WT`) và chuỗi đột biến (`mut`, khác nhau duy nhất 1 vị trí, ví dụ `L5 → D`). Nhìn vào biểu tượng vòng cấm ở góc phải trên: **tuyệt đối không bao giờ đưa PSI đo được, số lượt đọc, mã nhóm hay mã fold vào làm đặc trưng đầu vào** — mô hình phải dự đoán thuần túy từ trình tự.
> 2. **Bộ mã hóa ESM-2 35M + LoRA:** Cả hai chuỗi đi qua mô hình ngôn ngữ protein **ESM-2 35M** (12 lớp Transformer đã được tiền huấn luyện trên hàng triệu chuỗi protein tự nhiên). Nếu huấn luyện lại toàn bộ ~33,8 triệu tham số trên 235 peptide thì rất dễ bị học vẹt (overfit) và quá nặng. Do đó em **đóng băng toàn bộ 12 lớp gốc**, và chỉ cấy thêm các bộ thích nghi **LoRA** rất nhỏ (*rank 8, $\alpha = 16$*) vào ma trận *query* và *value* của các lớp chú ý (attention).
> 3. **Tính sai khác ($\Delta$):** Đầu ra của bộ mã hóa là hai bảng đặc trưng $28 \times 480$ cho bản gốc và bản đột biến. Em lấy **bản đột biến trừ đi bản gốc** để cô lập chính xác sự thay đổi mà đột biến gây ra.
> 4. **Gom đặc trưng & Head dự đoán:** Từ sai khác đó, em ghép thành một vector **1.020 giá trị**: gồm **480** giá trị ngay tại vị trí bị đột biến, **480** giá trị trung bình dọc cả chuỗi, cộng thêm **60** đặc trưng trình tự cơ bản (one-hot của amino acid gốc, amino acid mới và tỉ lệ thành phần 20 amino acid). Cuối cùng, vector 1.020 chiều này đi qua một mạng MLP nhỏ (`1020 → 64 → 1`, dùng ReLU và dropout 0,2) để xuất ra con số **$\Delta\text{PSI}$**.
> 5. Nhìn thanh tỉ lệ màu xanh ở giữa slide: tổng số trọng số thực sự phải học chỉ là **249.729 tham số** (184.320 của LoRA + 65.409 của head), chỉ tương đương **0,74%** kích thước của encoder gốc — rất gọn nhưng đủ để "uốn" biểu diễn protein theo đúng bài toán degron.
>
> **Bây giờ nhìn xuống nửa dưới — Quy trình đánh giá lồng nhau và đối chứng:**
>
> - **Khối bên trái (Chia tập lồng nhau):** Em lặp qua **3 seed (17, 29, 43) × 5 fold ngoài = 15 lượt chạy** (lưu ý trung thực: cả 3 seed dùng chung cùng một phân hoạch 5 fold ngoài để đánh giá độ ổn định của việc huấn luyện). Trong mỗi lượt, 1 fold ngoài được cất đi làm tập `test` hoàn toàn không đụng tới; 4 fold còn lại lại được chia tiếp theo nhóm protein thành `inner train` và `val` (ví dụ ở lượt đầu tiên: 79.050 ô train, 18.443 ô validation, 24.919 ô test).
> - Ở đây em so sánh song song hai điều kiện tập train: **arm B** chỉ được học các peptide có $\text{WT PSI} \le 4$ (60.364 ô) và **arm D** được học toàn bộ W (79.050 ô), nhưng tập `val` và `test` giữ hoàn toàn giống nhau để so sánh công bằng.
> - **Khối giữa và khối phải (Đối chứng ghép cặp & chọn epoch):** Để biết hiệu quả thực sự đến từ đâu, em không chỉ chạy một mình LoRA. Em đặt nó cạnh hai hệ quy chiếu:
>   1. **9 mô hình ngôn ngữ protein đóng băng + hồi quy Ridge** (từ ESM-2 8M đến 650M, ProtT5, Ankh... tổng cộng 540 lượt fit).
>   2. **Đối chứng ghép cặp trực tiếp (frozen vs LoRA trên ESM-2 35M):** dùng chung y hệt dữ liệu, fold, seed, cùng mạng head và lịch học AdamW; chỉ khác duy nhất việc có gắn LoRA hay không.
> - Biểu đồ góc dưới bên phải minh họa đường lỗi validation MSE của một lượt chạy thật: mô hình dùng tập `val` để chọn epoch dừng sớm tốt nhất (chấm tròn lớn — thường ở epoch 2 với LoRA và epoch 1 với bản đóng băng), sau đó huấn luyện mới lại trên toàn bộ 4 fold ngoài rồi mới dự đoán lên tập `test`. Ghép 5 fold và lấy trung bình 3 seed, ta thu được **dự đoán ngoài fold (OOF) cho đủ cả 122.412 ô của W** mà không ô nào từng bị rò vào tập huấn luyện của chính nó.

---

### Slide 10 — Phần C: Huấn luyện cuối và bài kiểm tra bị khóa `[1:50]`

*Tiêu đề slide: C · Final training and the locked test*

> Sau khi hoàn thành Phần B, ta đã có đầy đủ kết quả đánh giá trên W. Nhưng 5 mô hình theo 5 fold chưa phải là một mô hình hoàn chỉnh để triển khai và đánh giá trên nguồn giữ lại T. Đó là lý do có **Phần C — Huấn luyện cuối và khóa bài kiểm tra**, gồm 5 bước trên làn W và bước thứ 6 trên làn T:
>
> - **Bước 1 — Khóa giao thức (Lock protocol):** Trước khi chạy bất kỳ dự đoán LoRA nào trên tập T, em viết sẵn toàn bộ kế hoạch phân tích — chốt cứng công thức mô hình, chỉ số đánh giá chính (MAE), đúng 2 phép so sánh đối chiếu và phương pháp tính khoảng tin cậy bootstrap — rồi đóng dấu mã băm kế hoạch (`campaign aa4fc2b7`). Lý do chọn nhánh **arm D** ở đây cũng được ghi rõ: chọn để khớp với mốc tham chiếu Ridge toàn dải, chứ không phải vì arm D có sai số thấp hơn arm B trên W.
> - **Bước 2 — Huấn luyện lại trên toàn bộ W (Refit on W):** Lấy lại ESM-2 35M gốc, huấn luyện cả **LoRA-D** và đối chứng **frozen-D** trên **100% tập W** với 3 seed (17, 29, 43). Không còn tách tập validation nữa; số epoch được cố định đúng bằng trung vị số epoch tối ưu đã tìm ra ở Phần B (với LoRA-D là đúng **2 epoch** cho mỗi seed, mỗi epoch mất khoảng 12,8 phút trên một GPU RTX 5060 Laptop).
> - **Bước 3 — Gộp trung bình 3 seed (Seed mean):** Mỗi seed xuất ra một file checkpoint rất nhỏ (chỉ khoảng **0,97 MB** chứa trọng số LoRA và head). Khi suy luận, ta lấy trung bình cộng điểm $\Delta\text{PSI}$ thô của cả 3 seed để giảm dao động.
> - **Bước 4 — Hiệu chuẩn xác suất 3 lớp (Calibrate):** Để phục vụ người dùng thực tế, em gắn thêm một bộ hiệu chuẩn hồi quy logistic đa thức để đổi điểm $\Delta\text{PSI}$ thành xác suất rơi vào 3 nhóm: giảm mạnh ($\le -1$, chiếm 1,3% trên W), trung tính (88,9%) và tăng mạnh ($\ge +1$, chiếm 9,8%). Điểm sống còn về mặt chống rò rỉ: **bộ hiệu chuẩn này chỉ được fit trên các dự đoán ngoài fold (OOF) của W từ Phần B, tuyệt đối không có một ô nào của T lọt vào đây**.
> - **Bước 5 — Đóng gói mô hình cuối & kiểm khớp (Final model):** Gom 3 checkpoint và bộ hiệu chuẩn vào model card kèm đầy đủ mã băm. Em thực hiện kiểm tra tính khớp (**parity: pass**), xác nhận kết quả suy luận trong mã nguồn web trùng khớp với mã nghiên cứu (sai lệch tối đa $3,0 \times 10^{-6}$). Lưu ý rằng sau bước này, tập W đã nằm trong tập train nên chỉ dùng để chẩn đoán chứ không đánh giá lại.
> - **Bước 6 — Mở khóa và chấm T đúng một lần (làn nét đứt cam bên dưới):** Đến lúc này, tập **T** (1.410 peptide, 39.234 ô, 730 nhóm protein) mới được chấm **đúng một lần duy nhất** để chạy 2 phép so sánh đã chốt trước: **LoRA-D vs frozen-D** và **LoRA-D vs Ridge W5-D**.

---

### Slide 11 — Kết quả 1: Phủ dải nhãn và LoRA giúp giảm sai số trên tập phát triển W `[1:15]`

*Tiêu đề slide: Result 1 · Full-range training and LoRA lower development error*

> Sau khi xong quy trình huấn luyện, em xin báo cáo **3 kết quả chính** bám sát 3 nguyên tắc đề xuất.
>
> **Kết quả 1** là đánh giá ngoài fold trên tập phát triển **W**, với chỉ số chính là **MAE vĩ mô theo peptide** (tính sai số tuyệt đối trung bình trong từng peptide rồi lấy trung bình trên các peptide — càng thấp càng tốt), kèm khoảng tin cậy bootstrap theo nhóm protein.
>
> - **Mốc tham chiếu tối thiểu:** Nếu một mô hình ngây thơ luôn đoán $\Delta\text{PSI} = 0$ ("không có tác động"), MAE sẽ là **0,4369**.
> - **Tác động của độ phủ nhãn:** Chỉ cần mở rộng dữ liệu huấn luyện từ vùng hẹp $\le 4$ sang toàn dải WT PSI, riêng hồi quy Ridge đã giảm MAE từ **0,4336 xuống 0,4078**.
> - **Tác động của thích nghi LoRA (biểu đồ bên trái):** Hình (a) cho thấy MAE của bản đóng băng (xám) và bản LoRA (xanh) ở cả hai nhánh B và D, cùng từng seed riêng lẻ; hình (b) là hiệu sai số `LoRA − frozen` với khoảng tin cậy 98,75% đã hiệu chỉnh — cả hai đều nằm hẳn dưới 0. Cụ thể ở nhánh D, **LoRA-D đạt MAE 0,3650** (loại bỏ **16,5%** sai số so với đoán 0), tốt hơn rõ rệt so với **frozen-D (0,3904**, chỉ loại bỏ 10,7%), và đạt AUROC xếp hạng sự kiện dương là **0,8536**. Ngoài ra trong báo cáo (RQ2, RQ3), việc dùng encoder đóng băng lớn hơn hay tiền huấn luyện khác điểm cuối đều thay đổi sai số ít hơn nhiều so với phủ dải nhãn và LoRA.
> - **Tuy nhiên, kết quả không đồng đều và có cái giá rõ ràng:** LoRA-D không tốt hơn LoRA-B (+0,0013); ở tầng peptide bền nhất ($\text{WT PSI} > 5$), không mô hình nào thắng được mốc đoán 0; và về tốc độ, LoRA mất **39,1 giây/tile trên CPU** so với chỉ **20,2 mili-giây** của Ridge hiệu chuẩn.

---

### Slide 12 — Kết quả 2: Nguồn giữ lại T — thắng cả hai đối chiếu, nhưng thua ở một tầng `[1:30]`

*Tiêu đề slide: Result 2 · Held-out source: both contrasts won, one stratum lost*

> **Kết quả 2** kiểm tra xem lợi thế của LoRA có còn giữ được khi chuyển sang **nguồn giữ lại T** (1.410 peptide, chấm đúng 1 lần sau refit trên toàn bộ W) hay không.
>
> - **Nhìn hình phía trên (`fig-transfer-contrasts`):** **LoRA-D đạt MAE 0,3470**, tốt hơn cả bản đối chứng đóng băng **frozen-D (0,3875)** lẫn mốc **Ridge W5-D (0,3991)**, và loại bỏ được **13,8%** sai số so với đoán 0 (0,4024). Cả hai đối chiếu đã khóa trước đều nghiêng rõ rệt về LoRA-D: giảm **0,0405** so với frozen-D và giảm **0,0522** so với Ridge, với khoảng tin cậy hoàn toàn dưới 0. Xếp hạng sự kiện dương đạt AUROC **0,9083**.
> - **Về xác suất:** Điểm Brier 3 lớp giảm từ **0,1291 xuống 0,1100**, nhưng sai số hiệu chuẩn riêng cho sự kiện dương (ECE) lại tăng từ **0,0384 lên 0,0523** — cho thấy không thể chỉ nhìn một chỉ số tổng hợp để kết luận xác suất đã hoàn hảo.
> - **Và đặc biệt, em giữ nguyên một kết quả âm rất đáng chú ý ở hình phía dưới (`fig-transfer-strata`):** Khi tách tập T theo độ bền gốc WT PSI, lợi thế của LoRA-D giảm dần và **đảo chiều ở tầng bền nhất ($\text{WT PSI} > 5$)**. Tại tầng này, việc đoán thẳng "không có tác động" lại thắng LoRA-D **0,0152 PSI**, với khoảng tin cậy **[0,0051; 0,0260]** nằm hoàn toàn trên 0 — tức là thất bại có ý nghĩa chứ không phải nhiễu ngẫu nhiên. Em đã chạy một phép kiểm định đặt trước để xem có phải LoRA thắng chung nhờ độ giống trình tự hay không, và kết quả loại trừ giả thuyết đó; cơ chế của sự đảo chiều ở tầng $> 5$ hiện vẫn chưa xác định được.
> - Cuối cùng, em nhắc lại giới hạn: vì T từng được khảo sát trước nên đây là bằng chứng **post-hoc transfer**, chưa phải kiểm chứng độc lập hoàn toàn.

---

### Slide 13 — Kết quả 3: Cùng một ngân sách chọn mẫu, thu được nhiều đột biến đúng hơn `[1:00]`

*Tiêu đề slide: Result 3 · One selection budget, more measured hits*

> Vậy việc giảm sai số MAE đó có ý nghĩa thực tế gì khi nhà sinh học cần chọn đột biến để thử nghiệm? **Kết quả 3** trả lời câu hỏi này bằng một mô phỏng chọn lọc cùng ngân sách (replay trên dự đoán OOF của tập W).
>
> Giả sử phòng thí nghiệm chỉ đủ nguồn lực chọn **10 đột biến đứng đầu cho mỗi peptide** — tức tổng ngân sách là **2.350 lượt chọn** trên 235 peptide. Nhìn vào đường cong ngân sách bên trái (trục ngang là số lượt chọn/peptide theo thang log): đường của **LoRA-D** luôn nằm cao hơn **Ridge W5-D** và cách rất xa chọn ngẫu nhiên ở mọi mức ngân sách trung gian.
>
> Cụ thể tại mốc 2.350 lượt chọn (thẻ xanh bên phải):
>
> - Nếu **chọn ngẫu nhiên**, kỳ vọng chỉ trúng khoảng **230** đột biến ổn định hóa (**Precision@10 = 9,78%**).
> - Dùng **Ridge W5-D**, thu được **1.087** đột biến đúng (**46,26%**).
> - Dùng **LoRA-D**, thu được **1.260** đột biến đúng (**53,62%**) — tức tăng thêm **173 đột biến trúng đích** (+7,36 điểm phần trăm so với Ridge, khoảng tin cậy 97,5% từ 3,36 đến 11,39).
>
> Tuy nhiên em nêu rõ giới hạn ngay thẻ cam phía dưới: đây là mô phỏng **hồi cứu** đếm trên số lượt chọn đột biến, chứ chưa đo chi phí tiền bạc thực tế hay hiệu suất trong một thí nghiệm tiền cứu ngoài phòng lab.

---

### Slide 14 — Vì sao ứng dụng đăng ký tới hai mô hình mặc định? `[1:00]`

*Tiêu đề slide: Why two models are registered as defaults*

> Trước khi vào phần ứng dụng, có một câu hỏi thực tế rất dễ gặp: *LoRA-D chính xác hơn rõ rệt, vậy tại sao không thay thế hoàn toàn mô hình Ridge cũ?*
>
> Slide này giải thích bài toán đánh đổi kỹ thuật đó dựa trên số liệu đo thực tế:
>
> - **Mô hình Ridge hiệu chuẩn (`Calibrated ridge` — cột giữa)** được giữ làm **mặc định tích hợp và mặc định cho cấu hình công khai** vì 3 lý do: cực nhanh (**20,2 ms/tile** ở phân vị 95, chạy mượt trên máy chủ nhỏ không GPU), có bộ hiệu chuẩn Platt đã kiểm chứng (giảm Brier từ 0,1272 xuống 0,0925 trên benchmark giới hạn), và đặc biệt là có **cổng kiểm soát miền (domain gate)** được xây và đánh giá riêng cho chính nó (đạt AUROC **0,9111**).
> - **Mô hình LoRA-D (cột phải)** là **mặc định trên bản cài đặt cục bộ (local)** của em: sai số thấp nhất ở cả W (0,3650) lẫn T (0,3470), và đã đáp ứng đủ 3 điều kiện kỹ thuật của mô hình phục vụ (checkpoint xác định, nguồn gốc bộ hiệu chuẩn rõ ràng, và đạt 9/9 ca kiểm tra khớp suy luận với sai lệch tối đa $3,0 \times 10^{-6}$).
> - **Lý do chưa đưa LoRA-D lên mặc định công khai:** Trên CPU, mỗi tile mất tới **39,1 giây** — chậm gấp **1.938 lần** Ridge và vượt mục tiêu phản hồi 300 ms tới hai bậc độ lớn, khiến việc chấm cả một protein dài trở nên không khả thi trên máy chủ nhỏ. Hơn nữa, cổng miền cũ của baseline không thể mặc nhiên áp dụng cho một mô hình học toàn dải PSI mới.
>
> Em nhấn mạnh câu chốt cuối slide: đây là **lựa chọn cấu hình phần mềm dựa trên bằng chứng kỹ thuật**, không xếp hạng hai mô hình và không thay đổi bất kỳ kết luận khoa học nào.

---

### Slide 15 — Tổng quan ứng dụng web *Degron Footprint* & Demo trực tiếp `[1:00 + 3:00 demo]`

*Tiêu đề slide: Application overview · the Degron Footprint tool*

> Để đưa các mô hình và bằng chứng trên vào sử dụng thực tế, em xây dựng ứng dụng web **Degron Footprint** với 4 nhóm chức năng chính bên trái:
>
> 1. **Dự đoán và xếp hạng:** Cho phép nhập một đoạn 28 amino acid hoặc chọn một tile từ protein UniProt để nhận ma trận hiệu ứng $28 \times 19$, bản đồ dấu ấn (footprint) theo từng vị trí và bảng xếp hạng đột biến; protein nguyên chiếc chạy bằng job nền bền bỉ.
> 2. **Bằng chứng đứng trước con số:** Điểm em chú trọng nhất về UX khoa học là **cổng miền hai tầng và cảnh báo luôn hiển thị trước điểm số** — đi kèm chú giải biến thể ClinVar, cho phép nhập dữ liệu đo thực nghiệm để so sánh và truy vết nguồn gốc mô hình.
> 3. **Không gian làm việc:** Hỗ trợ quản lý Project, lịch sử chạy, lưu snapshot kết quả bất biến (giữ nguyên phiên bản mô hình và chú giải tại thời điểm lưu) và xuất báo cáo kèm xuất xứ.
> 4. **Hai mô hình, hai chế độ vận hành:** Cho phép chọn và so sánh trực tiếp giữa Ridge hiệu chuẩn và LoRA-D; hỗ trợ chạy chế độ tài khoản có đăng nhập/phân quyền/hạn mức hoặc chế độ một người dùng; lưu ý cấu hình công khai mới kiểm thử trên máy local, chưa triển khai lên máy chủ ngoài.
>
> Bên phải là kiến trúc hệ thống đóng gói bằng **Docker Compose** trên một máy: giao diện React sau nginx, dịch vụ FastAPI tích hợp suy luận cả hai mô hình, worker độc lập lấy việc từ hàng đợi **PostgreSQL 16** (nên job không mất khi khởi động lại), và một tiến trình ETL nạp dữ liệu tham chiếu kèm kiểm tra mã băm. Em cũng nhắc rõ: đây là công cụ phần mềm đã qua kiểm thử nghiệm thu trên máy local, không phải kiểm chứng sinh học.
>
> **Sau đây em xin phép chuyển sang màn hình ứng dụng để demo trực tiếp khoảng 3 phút.**

*(Gợi ý mạch nói nhanh cho 3 phút Demo ngay sau Slide 15, bám [outline.md §5](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/outline.md#L63-L81)):*

- **`0:00 – 0:15` Mở đầu:** Nhắc lại một câu: *"Đây là công cụ phần mềm trên benchmark phát triển, không phải kiểm chứng sinh học."*
- **`0:15 – 0:50` Mở protein `A6NMZ7`, chọn tile 28:** Chỉ cho hội đồng thấy bản đồ tile có gắn nhãn miền rõ ràng (đã đo / dự đoán / ranh giới), không chỉ tô màu cảm tính.
- **`0:50 – 1:40` Màn hình kết quả:** Đọc từ trên xuống dưới: **banner cổng miền → cảnh báo → nhãn bằng chứng → ma trận $28 \times 19$ → cột footprint**. Nhấn mạnh: *"Cảnh báo luôn đứng trước điểm số; tile này có mặt trong tập huấn luyện nên hệ thống ghi rõ đây không phải ước lượng ngoài mẫu."*
- **`1:40 – 2:20` Lưu vào Project (`Save to project`):** Mở lại bản phân tích vừa lưu để chỉ rõ đây là snapshot bất biến (lưu kèm model, cổng miền và chú giải của ngày hôm đó).
- **`2:20 – 3:00` Mở History → job protein `PTEN` đã chạy sẵn (bằng Ridge hiệu chuẩn):** Cho thấy job chạy bền qua hàng đợi DB, xử lý được cả protein dài (có tile ngoài miền bị cổng miền từ chối đúng thiết kế); nếu còn vài giây thì mở nhanh mục *Model & evidence*. Sau đó quay lại **Slide 16**.

---

### Slide 16 — Kết luận `[1:00]` *(Giữ trên màn hình khi hỏi đáp)*

*Tiêu đề slide: Conclusions: what the evidence supports and where it stops*

> Để khép lại bài báo cáo, em xin tóm tắt trung thực qua 3 cột: **những gì bằng chứng ủng hộ**, **những gì đề tài chưa chứng minh**, và **bước tiếp theo**.
>
> - **Bằng chứng ủng hộ (cột trái):**
>
>   1. Phủ rộng dải nhãn WT PSI quan trọng hơn việc chỉ tăng số lượng cụm protein.
>   2. Thích nghi encoder bằng LoRA giảm sai số rõ rệt so với đối chứng đóng băng ghép cặp, cả trên tập phát triển W lẫn trên nguồn giữ lại T.
>   3. Dưới cùng một ngân sách chọn mẫu, xếp hạng của LoRA-D thu hồi được nhiều đột biến đúng hơn đáng kể so với Ridge và chọn ngẫu nhiên.
>   4. Ứng dụng web hoàn chỉnh đã vượt qua bộ kiểm thử nghiệm thu trên máy local.
> - **Những gì chưa chứng minh được (cột giữa):**
>
>   1. Chưa phải kiểm chứng độc lập hoàn toàn vì tập T từng được khảo sát trước đó.
>   2. Không có lợi ích tổng quát trên mọi vùng dữ liệu — ở tầng ổn định nhất ($\text{WT PSI} > 5$), dự đoán "không hiệu ứng" vẫn thắng mô hình.
>   3. Ba seed huấn luyện dùng chung một phân hoạch fold ngoài nên không phải ba tập kiểm tra độc lập.
>   4. Chưa có kiểm chứng thực nghiệm wet-lab mới, chưa khẳng định trên protein nguyên chiếc hay lâm sàng; và cấu hình công khai chưa triển khai thực tế.
> - **Hướng phát triển tiếp theo (cột phải):** Đánh giá trên một bộ nhãn mới hoàn toàn không tham gia vào bất kỳ quyết định thiết kế nào; thử nghiệm tiền cứu danh sách ứng viên; và triển khai cấu hình công khai để đo đạc vận hành thực tế.

---

### Slide 17 & Slide 18 — Tài liệu tham khảo *(Lướt nhanh, không cần đọc)* `[0:05]`

*Tiêu đề slide: References (1/2) & References (2/2)*

> Đây là danh sách 17 tài liệu tham khảo chính được trích dẫn trên slide, đánh số theo đúng thứ tự xuất hiện để quý thầy cô tiện đối chiếu trong phần hỏi đáp ạ. *(Lướt sang Slide 19)*

---

### Slide 19 — Cảm ơn `[0:10]`

*Tiêu đề slide: Thank you*

> Phần trình bày của em đến đây là kết thúc. Em xin chân thành cảm ơn quý thầy cô trong hội đồng và TS. Hồ Quang Thái đã dành thời gian lắng nghe. Em xin sẵn sàng tiếp nhận các góp ý và câu hỏi từ hội đồng ạ. *(Sau đó có thể lùi về **Slide 16** để giữ bản tóm tắt kết luận trên màn hình trong lúc Q&A).*

---

### Slide 20 — Slide dự phòng: RQ2 — Biểu diễn và các mô hình công bố *(CHỈ mở khi hội đồng hỏi)*

*Tiêu đề slide: Backup · Representation (RQ2): bigger frozen encoders and published predictors do not win*

*(Dùng khi hội đồng hỏi: **"Tại sao em chỉ dùng ESM-2 35M mà không dùng bản 650M lớn hơn?"** hoặc **"Mô hình của em so với PAP hay Degformer thì sao?"**)*

> Dạ em xin phép mở slide dự phòng số 20 để trả lời câu hỏi này bằng số liệu thực nghiệm trong báo cáo:
>
> - **Về kích thước pLM (biểu đồ bên trái và thẻ trên bên phải):** Em đã thử nghiệm cả **9 mô hình ngôn ngữ protein đóng băng** kết hợp hồi quy Ridge trên toàn dải W (từ ESM-2 8M, 35M, 150M, 650M cho đến ESM-1b, ESM-1v, ESM C, ProtT5 và Ankh). Trục dọc của hình chỉ trải từ **0,400 đến 0,407 PSI**, tức là cả 9 mô hình chỉ chênh nhau rất nhỏ — từ **0,3995** (ESM-2 8M) đến **0,4056** (ESM-2 650M/ProtT5). Trong họ ESM-2, mô hình đóng băng càng lớn lại không hề giảm sai số; thêm ngữ cảnh W5 chỉ cải thiện nhẹ ở 3/9 mô hình và không có ý nghĩa thống kê. Ngay cả khi chọn lồng nhau trong 36 ứng viên cũng chỉ đạt MAE **0,3945** — thua rất xa mức **0,3650** của LoRA-D. Em cũng xin lưu ý rõ: đây là thí nghiệm trên đặc trưng đóng băng, còn LoRA trên các pLM lớn hơn em chưa thử nghiệm trong khuôn khổ phần cứng hiện tại.
> - **Về so sánh với các bộ dự đoán đã công bố (thẻ dưới bên phải):** Trên benchmark giới hạn **91 peptide** (đánh giá bằng AUROC):
>   - Hồi quy **Ridge** của em đạt **0,8082**, vượt trội hơn **$\Delta\text{PAP}$ đóng băng** của Voutsinos 2026 (**0,7693**, hơn +0,0389 với khoảng tin cậy [+0,0216; +0,0571]).
>   - Với **Degformer**, checkpoint công bố đạt AUROC rất cao là **0,9248**, nhưng khi em kiểm tra thì có tới **88,12%** số ô đột biến (và toàn bộ 91 chuỗi gốc) đã nằm sẵn trong tệp huấn luyện của nó. Khi em huấn luyện lại sạch đúng kiến trúc Degformer trên cùng phân hoạch fold của luận văn, AUROC chỉ còn **0,7500** — thấp hơn Ridge tới 0,0582.

---

Nếu bạn muốn, mình có thể giúp tiếp một trong hai việc:

1. Rút gọn bản này thành một **bảng "phao nhắc ý" (cue card) ngắn 1 trang** để bạn cầm tay/nhìn lướt khi luyện nói.
2. Cập nhật lại file [presentation/speaker-script.md](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/speaker-script.md) theo đúng kịch bản mới này (chỉ sửa khi bạn xác nhận).

Analyzed CLAUDE.md:L1-130
Ran list presentation and report files
Ran list presentation and report structure
Analyzed speaker-script.md:L1-72
Analyzed outline.md:L1-476
Analyzed build_deck.py:L1-800
Analyzed build_deck.py:L655-1079
Analyzed outline.md:L1-476
Analyzed figure-moved-text.md:L1-57
Analyzed build_deck.py:L1020-1079
Analyzed build_training_overview_rail.py:L1-187
Analyzed build_training_lanes.py:L1-659
Analyzed conclusion.tex:L1-157
Analyzed introduction.tex:L1-242
Analyzed campaign-methods.tex:L1-106
Analyzed transfer-refit.tex:L1-191
Ran list macro files in report/assets/ch4
Analyzed numbers.tex:L1-202
Analyzed campaign-numbers.tex:L1-34
Analyzed transfer-numbers.tex:L1-61
Analyzed priority-numbers.tex:L1-21
Analyzed app-numbers.tex:L1-102
Analyzed prose-numbers.tex:L1-117
Analyzed tab-campaign-family.tex:L1-20
Analyzed tab-campaign-core.tex:L1-16
Analyzed training-figure-data.json:L1

Mình đã đọc toàn bộ 20 slide trong [build_deck.py](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/build_deck.py), bộ sơ đồ phương pháp trong [build_training_overview_rail.py](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/build_training_overview_rail.py), [build_training_lanes.py](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/build_training_lanes.py), dàn ý [outline.md](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/outline.md), cùng số liệu và giới hạn khoa học trong [report/](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/report/chapters/conclusion.tex).

Dưới đây là kịch bản trình bày hoàn chỉnh bằng tiếng Việt cho **cả 20 slide** (đã tích hợp, rút gọn và trau chuốt ý của bạn ở 4 slide đầu, đồng thời viết chi tiết, trực quan và dành thời lượng lớn nhất cho **Phần Phương pháp A–B–C ở Slide 7–10**).

> **3 lưu ý nhỏ trước khi đọc kịch bản:**
>
> 1. **Slide 3:** Trong dàn ý bạn có gõ *"đột biến đơn tế bào"* — khi nói trước hội đồng cần đổi thành **"đột biến đơn (thay thế đúng 1 amino acid)"** để chuẩn xác về sinh học.
> 2. **Slide 4:** Hai ý về *Sinh học tổng hợp* và *PROTAC/TPD* đã được rút gọn ngắn gọn, nhưng nên đặt ở vai trò **"bối cảnh ứng dụng rộng hơn giải thích vì sao dữ liệu $\Delta\text{PSI}$ có giá trị"**, rồi dẫn ngay sang bài toán số lượng tổ hợp và giữ đúng ranh giới của luận văn (chỉ dự đoán $\Delta\text{PSI}$ trên thử nghiệm GPS, không khẳng định thiết kế thuốc hay kết luận lâm sàng trực tiếp).
> 3. **Phân bổ thời gian (~19–20 phút, gồm 3 phút demo):** Slide 1–4 (~2:15) · Slide 5–6 (~2:15) · **Slide 7–10 Phương pháp A/B/C (~6:00 — trọng tâm)** · Slide 11–14 Kết quả & 2 model (~4:45) · Slide 15 Ứng dụng + Demo (~4:00) · Slide 16–19 Kết luận & cảm ơn (~1:15). Slide 20 chỉ mở khi hỏi đáp.

---

### Slide 1 — Trang bìa `[0:20]`

*Tiêu đề slide: Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application*

> Em xin kính chào quý thầy cô trong hội đồng. Em tên là **Nguyễn Thanh Trọng**, sinh viên ngành Kỹ thuật phần mềm, thực hiện luận văn tốt nghiệp dưới sự hướng dẫn của **TS. Hồ Quang Thái**.
>
> Hôm nay em xin trình bày đề tài: **"Dự đoán tác động của đột biến amino acid đơn lên chỉ số PSI trong thử nghiệm báo cáo degron và xây dựng ứng dụng web"**. Nói ngắn gọn, đề tài của em gồm hai phần gắn liền nhau: một là xây dựng và đánh giá nghiêm ngặt mô hình dự đoán tác động của đột biến đơn lên tín hiệu phân hủy protein, và hai là xây dựng một ứng dụng web hoàn chỉnh để người dùng có thể tra cứu, phân tích các dự đoán đó.

---

### Slide 2 — Tổng quan bài trình bày `[0:20]`

*Tiêu đề slide: Presentation overview*

> Bài trình bày của em hôm nay gồm **4 phần chính**:
>
> 1. **Mở đầu và lý do nghiên cứu (Slide 3–4):** Bài toán sinh học đang giải quyết là gì và vì sao chúng ta cần dự đoán bằng máy học.
> 2. **Công trình trước và đề xuất của đề tài (Slide 5–6):** Các nghiên cứu hiện có đã làm tới đâu, còn thiếu gì, và công thức huấn luyện mà em đề xuất.
> 3. **Phần trọng tâm nhất — Quy trình huấn luyện từ tổng quan đến chi tiết (Slide 7–10):** Em sẽ dành thời gian nhiều nhất ở đây để đi kỹ qua 3 giai đoạn **A, B, C** từ dữ liệu thô đến mô hình cuối cùng.
> 4. **Kết quả huấn luyện, tổng quan ứng dụng và demo trực tiếp (Slide 11–16):** Trình bày các kết quả thực nghiệm, giải thích vì sao hệ thống có hai mô hình mặc định, giới thiệu ứng dụng web, chạy demo trực tiếp khoảng 3 phút, và kết luận.

---

### Slide 3 — Bài toán sinh học & phạm vi `[0:55]`

*Tiêu đề slide: One amino-acid change can alter a degradation signal*

> Để hội đồng dễ hình dung, em xin đi từ bức tranh sinh học cơ bản nhất.
> Cơ thể chúng ta được cấu tạo từ hàng nghìn tỷ tế bào. Bên trong tế bào liên tục sản sinh ra rất nhiều loại **protein**, mỗi loại đảm nhận một công việc khác nhau như xúc tác phản ứng hóa học, vận chuyển chất, truyền tín hiệu hay tạo cấu trúc cho tế bào.
>
> Tuy nhiên, protein không tồn tại mãi mãi. Khi hoàn thành nhiệm vụ hoặc bị hư hỏng, chúng cần được dọn dẹp, phân hủy đúng lúc để giữ cân bằng cho tế bào. Và **degron** chính là một đoạn trình tự ngắn nằm trên protein, đóng vai trò như chiếc **"nhãn hết hạn"** — nó báo cho hệ thống xử lý của tế bào (hệ ubiquitin–proteasome như sơ đồ phía trên bên phải) biết khi nào cần đưa protein này đi phân hủy.
>
> Trong tế bào, chuỗi protein có thể chịu nhiều loại đột biến khác nhau. Đề tài này tập trung vào **đột biến đơn** — tức là chỉ thay đổi **đúng 1 amino acid** trong một đoạn peptide dài 28 amino acid. Chỉ một thay đổi nhỏ như vậy cũng có thể làm chiếc "nhãn hết hạn" này yếu đi, mạnh lên hoặc biến mất, và ta không thể chỉ nhìn tên amino acid mà đoán được kết quả.
>
> Để đo lường mức độ hoạt động của degron, người ta dùng **thí nghiệm GPS** (Global Protein Stability): gắn đoạn peptide vào một "đèn báo" phát huỳnh quang trong tế bào rồi đo độ sáng để quy ra **chỉ số PSI** từ **1** (phân hủy nhanh, kém bền) đến **6** (bền).
>
> Như sơ đồ dưới bên phải, bài toán của em là bài toán hồi quy liên tục: cho chuỗi gốc và 1 vị trí thay thế, hãy dự đoán **$\Delta\text{PSI} = \text{PSI}(\text{đột biến}) - \text{PSI}(\text{gốc})$**. Em cũng xin nói rõ ranh giới ngay từ đầu: mô hình chỉ dự đoán con số $\Delta\text{PSI}$ của thử nghiệm GPS này; **không** dự đoán enzyme E3 cụ thể nào gây phân hủy, **không** suy ra thời gian sống của protein nguyên chiếc trong cơ thể thật, và **không** kết luận bệnh lý lâm sàng.

---

### Slide 4 — Vì sao bài toán này cần thiết? `[0:45]`

*Tiêu đề slide: Why this is necessary: substitutions outnumber what any assay can measure*

> Vậy tại sao việc hiểu và dự đoán $\Delta\text{PSI}$ lại quan trọng? Ở bức tranh ứng dụng rộng hơn, dữ liệu về mức độ thay đổi độ bền của degron phục vụ cho hai hướng rất lớn trong sinh học hiện đại:
>
> - **Thứ nhất, trong sinh học tổng hợp:** giúp thiết kế các "công tắc sinh học" (degron nhân tạo) với tốc độ phân hủy tinh chỉnh chính xác để chủ động kiểm soát nồng độ protein mục tiêu trong tế bào.
> - **Thứ hai, trong thiết kế thuốc phân hủy protein mục tiêu (TPD)** như PROTAC hay molecular glues: giúp gợi ý vùng bề mặt tương tác hiệu quả với E3 ligase và cảnh báo sớm các vị trí dễ phát sinh đột biến kháng thuốc.
>   *(Tất nhiên, như em đã giới hạn ở slide trước, luận văn này không trực tiếp thiết kế thuốc mà giải bài toán nền tảng phía trước là dự đoán $\Delta\text{PSI}$.)*
>
> Lý do cốt lõi khiến chúng ta bắt buộc phải dùng mô hình tính toán nằm ở **bài toán số lượng tổ hợp** trên hình:
>
> - Hãy nhìn phía bên trái: chỉ riêng **1 đoạn peptide dài 28 amino acid**, mỗi vị trí có **19 cách thay thế** sang amino acid khác, nghĩa là chỉ 1 đoạn ngắn đã có **$28 \times 19 = 532$ trường hợp đột biến đơn**. Nhân con số này với hàng nghìn protein trong tế bào thì không gian đột biến là cực kỳ khổng lồ.
> - Nhìn sang khung nhỏ bên phải: ngay cả bộ dữ liệu thực nghiệm lớn và tốt nhất hiện có cho bài toán này (của Zhang và cộng sự, 2023) cũng chỉ đo gần kín được **235 peptide** bão hòa, thêm **1.410 peptide** quét (mỗi vị trí chỉ thử đúng 1 trên 19 cách đổi), còn tuyệt đại đa số các peptide khác đều **chưa được đo trường hợp nào**.
>
> Khoảng trống không nằm ở việc đo chưa kỹ một peptide, mà ở việc thí nghiệm không thể nào chạy kịp quy mô tổ hợp. Vì vậy, câu hỏi đặt ra là: *với một peptide chưa từng được đo, đột biến nào đáng để phòng thí nghiệm ưu tiên thử trước?*

---

### Slide 5 — Công trình trước: đã có gì, còn thiếu gì, đề tài làm gì? `[1:15]`

*Tiêu đề slide: Prior work: what exists, what is missing, what this thesis adds*

> Trước khi thiết kế giải pháp, em khảo sát các công trình liên quan và chọn lọc **5 đại diện tiêu biểu** trên slide, mỗi công trình giữ một vai trò rõ ràng:
>
> 1. **Zhang và cộng sự (2023):** Đây là **nguồn nhãn thực nghiệm** chính mà đề tài sử dụng — cung cấp các đoạn peptide 28 amino acid và chỉ số PSI từ sàng lọc GPS.
> 2. **Voutsinos và cộng sự (2026) — mô hình PAP:** Là **mô hình dự đoán gần nhất** với bài toán của em, dùng mạng CNN dự đoán độ phong phú peptide rồi lấy hiệu giữa bản đột biến và bản gốc.
> 3. **Zheng và cộng sự (2024) — MetaDegron:** Là một **bài toán lân cận** — họ dự đoán xem *E3 ligase nào* nhận diện degron, chứ không dự đoán một đột biến đơn làm dịch chuyển PSI bao nhiêu.
> 4. **Degformer (Alpine2048, 2026):** Là **kiến trúc gần nhất** (một mô hình Transformer mã nguồn mở, chưa qua bình duyệt). Tuy nhiên, khi em kiểm tra thì checkpoint công bố của nó đã chứa sẵn phần lớn dữ liệu kiểm thử trong tập huấn luyện — tức là bị rò rỉ dữ liệu.
> 5. **Bernett và cộng sự (2024):** Đây là công trình cảnh báo về **rủi ro đánh giá trong học máy sinh học** — nếu chia dữ liệu ngẫu nhiên khiến các chuỗi protein tương đồng nằm ở cả hai bên train và test, điểm số sẽ bị thổi phồng ảo.
>
> Từ 5 mốc đó, **khoảng trống hiện tại** rất rõ: các công trình đo trên những đầu ra khác nhau nên không so sánh trực tiếp được; chưa có nghiên cứu nào so sánh có kiểm soát giữa việc **tinh chỉnh mô hình ngôn ngữ protein (LoRA)** với **bản đóng băng (frozen)** trên đúng bài toán $\Delta\text{PSI}$ này; và cần một thiết kế đánh giá chặt chẽ chống rò rỉ.
>
> Do đó, **đề tài của em** tập trung giải đúng 1 bài toán hồi quy $\Delta\text{PSI}$, so sánh ghép cặp công bằng giữa LoRA và bản đóng băng trên cùng dữ liệu, cùng fold, cùng seed, chia fold theo nhóm protein, khóa chặt tập kiểm tra và báo cáo trung thực cả những trường hợp mô hình thất bại.

---

### Slide 6 — Đề xuất phương pháp: Trước và Sau `[1:00]`

*Tiêu đề slide: Proposal: a wider label range, an adapted encoder, a locked test*

> Trên slide này, em tóm tắt đề xuất của mình theo cách đối chiếu **Trước → Sau** giữa công thức cơ sở ở giai đoạn đầu nghiên cứu và công thức đề xuất hiện tại qua 4 khía cạnh:
>
> - **Về nhãn huấn luyện:** Trước đây chỉ học trên vùng hẹp những peptide kém bền ($\text{WT PSI} \le 4$); nay mở rộng ra **toàn bộ dải WT PSI** với **235 peptide** và **122.412 ô đột biến**.
> - **Về mô hình:** Trước đây dùng hồi quy tuyến tính **Ridge** trên 180 đặc trưng trình tự; nay đề xuất dùng mô hình ngôn ngữ protein **ESM-2 35M kết hợp bộ thích nghi LoRA**, đồng thời vẫn giữ Ridge có ngữ cảnh $\pm 5$ vị trí làm mốc tham chiếu cố định để đối chứng.
> - **Về cách đánh giá:** Trước đây chỉ đánh giá trên benchmark giới hạn 91 peptide; nay chia **fold theo nhóm protein (MMseqs2)** trên tập phát triển **W**, và có thêm nguồn giữ lại **T** chỉ chấm đúng một lần.
> - **Về đầu ra:** Không chỉ trả về con số $\Delta\text{PSI}$ thô mà bổ sung thêm **xác suất 3 lớp đã được hiệu chuẩn** (giảm mạnh, trung tính, tăng mạnh).
>
> Tất cả gói gọn trong **3 nguyên tắc cốt lõi** ở phía dưới slide: **(1) Phủ rộng dải nhãn**, **(2) Thích nghi mô hình nhưng luôn có đối chứng ghép cặp**, và **(3) Khóa chặt quy trình kiểm tra**.

---

### Slide 7 — Tổng quan quy trình huấn luyện (Mở đầu phần trọng tâm A–B–C) `[0:40]`

*Tiêu đề slide: Methodology: the whole training pipeline in three parts*

> Bây giờ em xin đi vào **phần quan trọng nhất của bài báo cáo**: quy trình huấn luyện từ đầu đến cuối.
>
> Toàn bộ quy trình được thiết kế như một **đường ray chạy từ trái sang phải gồm 7 chặng**, chia thành **3 giai đoạn lớn (a, b, c)** tương ứng với 3 slide chi tiết tiếp theo:
>
> - **Phần a — Dữ liệu (chặng 1 đến 4):** Từ thí nghiệm GPS công khai, đổi số đếm đọc thành PSI, tính nhãn $\Delta\text{PSI}$, gom nhóm protein bằng MMseqs2 và chia 5 fold ngoài.
> - **Phần b — Phát triển lồng nhau trên tập W (chặng 5):** Huấn luyện và đánh giá chéo lồng nhau qua 3 seed × 5 fold, so sánh hai họ mô hình (Ridge trên đặc trưng đóng băng và ESM-2 35M đóng băng/LoRA) để tạo ra dự đoán ngoài fold cho toàn bộ 122.412 ô của W.
> - **Phần c — Huấn luyện cuối và khóa bài kiểm tra (chặng 6 và 7):** Khóa giao thức trước, huấn luyện lại trên toàn bộ tập W, hiệu chuẩn xác suất và đóng gói mô hình cuối cùng.
>
> Quý thầy cô xin đặc biệt chú ý **đường ray nét đứt màu cam ở bên dưới**: đây là **nguồn giữ lại T** (1.410 peptide). Tập T tách ra ngay từ chặng 4 và bị khóa hoàn toàn — nó **không bao giờ** đi vào quá trình huấn luyện, chọn tham số hay hiệu chuẩn; nó chỉ quay lại gặp đường ray chính **đúng 1 lần duy nhất ở cuối cùng** để chấm điểm đánh giá. Sau đây em xin đi sâu vào từng phần A, B và C.

---

### Slide 8 — Phần A: Thu thập và xử lý dữ liệu `[1:50]`

*Tiêu đề slide: A · Data collection and processing*

> Ở **Phần A**, câu hỏi là làm sao biến dữ liệu phòng thí nghiệm thô thành bộ nhãn chuẩn và chia tập không bị rò rỉ? Quy trình gồm 4 bước từ trái sang phải:
>
> - **Bước 1 — Thí nghiệm GPS (cột 1):** Dữ liệu lấy từ công bố công khai của Zhang và cộng sự (2023) kèm trình tự chuẩn từ UniProt (mọi phiên bản và mã băm tệp đều được ghi nhận). Trong thí nghiệm, mỗi đoạn peptide 28 amino acid được gắn vào protein phát sáng GFP (đi kèm DsRed làm mốc tham chiếu), đưa vào tế bào. Tế bào sau đó đi qua máy phân loại để chia vào **6 ống (bin 1 đến 6)** dựa trên tỉ lệ sáng GFP/DsRed: bin 1 là kém bền (phân hủy nhanh), bin 6 là rất bền. Thí nghiệm chạy hai nửa lặp độc lập (`half a` và `half b`). Ngay phía dưới cột 1, quý thầy cô thấy dữ liệu thật của một ô đột biến ví dụ là **`L5D`** (đổi vị trí số 5 từ L sang D): số lượt đọc của nó dồn hẳn sang các bin 4, 5, 6 — chứng tỏ đột biến này làm peptide bền lên.
> - **Bước 2 — Từ số đọc sang PSI và lọc chất lượng (cột 2):** Máy giải trình tự đếm số lượt đọc trong từng bin. Chỉ số **PSI** được tính rất trực quan là **trung bình có trọng số theo số thứ tự bin**: $\text{PSI} = \frac{\sum \text{bin} \times \text{reads}}{\sum \text{reads}}$. Ở biểu đồ phân bố bên dưới, em đặt ngưỡng kiểm soát chất lượng (**QC**) tối thiểu **10 lượt đọc cho mỗi ô** (thực tế trung vị đạt khoảng 327 đọc/ô) và ít nhất 10 ô đồng nghĩa hợp lệ mỗi nửa để tính mốc gốc. Điểm quan trọng ở đây là em **không loại bỏ bất kỳ peptide nào chỉ vì bản gốc của nó quá bền hay kém bền**.
> - **Bước 3 — Tính nhãn $\Delta\text{PSI}$ (cột 3):** Với mỗi đột biến, lấy PSI của bản đột biến trừ đi PSI của bản gốc (tính từ trung vị các ô đồng nghĩa trong cùng nửa thí nghiệm), rồi lấy trung bình hai nửa. Kết quả cho mỗi peptide là một **ma trận hiệu ứng $28 \times 19$** (tối đa 532 ô). Nhìn trên bản đồ nhiệt thật của peptide ví dụ `A6NMZ7`: ô khoanh tròn **`L5D`** có $\Delta\text{PSI} = +1,73$ (màu cam ấm biểu thị làm ổn định mạnh, màu xanh dương là làm kém bền). Từ đây ta cũng định nghĩa các sự kiện mạnh để đánh giá phụ trợ: $\Delta\text{PSI} \ge +1$ là sự kiện ổn định hóa (dương), $\le -1$ là bất ổn hóa (âm).
> - **Bước 4 — Gom nhóm protein và chia fold (cột 4):** Nếu chia ngẫu nhiên từng ô đột biến, mô hình sẽ "học thuộc lòng" các peptide gần giống nhau ở cả tập train và test. Vì vậy em dùng **MMseqs2** để gom các protein tương đồng trình tự lại thành **221 nhóm protein**, rồi chia thành **5 fold ngoài cố định** (mỗi fold 47 peptide) — bảo đảm nguyên tắc: *một nhóm protein chỉ được nằm trọn bên tập huấn luyện hoặc bên tập kiểm tra*.
>   Biểu đồ histogram dưới cùng cho thấy phân bố độ bền gốc ($\text{WT PSI}$) của 235 peptide theo 4 tầng: **91** ($\le 3$), **85** (3–4), **36** (4–5) và **23** ($> 5$). Đường vạch xanh tại mốc 4 chính là ranh giới giữa nhánh **arm B** (chỉ học $\le 4$) và nhánh **arm D** (học toàn bộ).
> - **Kết quả đầu ra của Phần A (hai làn phía đáy slide):** Ta tách bạch hai tập không chồng lấn nhóm protein:
>
>   - Làn trên là tập phát triển **W**: **235 peptide**, **122.412 ô**, đo bão hòa đủ 19 cách đổi, **221 nhóm**.
>   - Làn nét đứt dưới là nguồn giữ lại **T**: **1.410 peptide**, **39.234 ô** (dữ liệu quét R/A/S, **730 nhóm**). Em cũng ghi chú minh bạch ngay trên hình là tập T đã từng được khảo sát sơ bộ ở bước trước nên đánh giá cuối cùng là **post-hoc transfer**, không phải tập độc lập hoàn toàn.

---

### Slide 9 — Phần B: Phát triển lồng nhau trên tập W `[2:10]`

*Tiêu đề slide: B · Nested development on W*

> Sang **Phần B**, đây là trái tim của quá trình huấn luyện và so sánh mô hình trên tập phát triển **W**. Em chia slide làm hai nửa: **nửa trên là kiến trúc bên trong mô hình LoRA-D**, và **nửa dưới là quy trình chia tập lồng nhau cùng các đối chứng công bằng**.
>
> **Nhìn vào nửa trên — Luồng xử lý (forward pass) của LoRA-D:**
>
> 1. **Đầu vào:** Chỉ gồm đúng hai chuỗi 28 ký tự — chuỗi gốc (`WT`) và chuỗi đột biến (`mut`, khác nhau duy nhất 1 vị trí, ví dụ `L5 → D`). Nhìn vào biểu tượng vòng cấm ở góc phải trên: **tuyệt đối không bao giờ đưa PSI đo được, số lượt đọc, mã nhóm hay mã fold vào làm đặc trưng đầu vào** — mô hình phải dự đoán thuần túy từ trình tự.
> 2. **Bộ mã hóa ESM-2 35M + LoRA:** Cả hai chuỗi đi qua mô hình ngôn ngữ protein **ESM-2 35M** (12 lớp Transformer đã được tiền huấn luyện trên hàng triệu chuỗi protein tự nhiên). Nếu huấn luyện lại toàn bộ ~33,8 triệu tham số trên 235 peptide thì rất dễ bị học vẹt (overfit) và quá nặng. Do đó em **đóng băng toàn bộ 12 lớp gốc**, và chỉ cấy thêm các bộ thích nghi **LoRA** rất nhỏ (*rank 8, $\alpha = 16$*) vào ma trận *query* và *value* của các lớp chú ý (attention).
> 3. **Tính sai khác ($\Delta$):** Đầu ra của bộ mã hóa là hai bảng đặc trưng $28 \times 480$ cho bản gốc và bản đột biến. Em lấy **bản đột biến trừ đi bản gốc** để cô lập chính xác sự thay đổi mà đột biến gây ra.
> 4. **Gom đặc trưng & Head dự đoán:** Từ sai khác đó, em ghép thành một vector **1.020 giá trị**: gồm **480** giá trị ngay tại vị trí bị đột biến, **480** giá trị trung bình dọc cả chuỗi, cộng thêm **60** đặc trưng trình tự cơ bản (one-hot của amino acid gốc, amino acid mới và tỉ lệ thành phần 20 amino acid). Cuối cùng, vector 1.020 chiều này đi qua một mạng MLP nhỏ (`1020 → 64 → 1`, dùng ReLU và dropout 0,2) để xuất ra con số **$\Delta\text{PSI}$**.
> 5. Nhìn thanh tỉ lệ màu xanh ở giữa slide: tổng số trọng số thực sự phải học chỉ là **249.729 tham số** (184.320 của LoRA + 65.409 của head), chỉ tương đương **0,74%** kích thước của encoder gốc — rất gọn nhưng đủ để "uốn" biểu diễn protein theo đúng bài toán degron.
>
> **Bây giờ nhìn xuống nửa dưới — Quy trình đánh giá lồng nhau và đối chứng:**
>
> - **Khối bên trái (Chia tập lồng nhau):** Em lặp qua **3 seed (17, 29, 43) × 5 fold ngoài = 15 lượt chạy** (lưu ý trung thực: cả 3 seed dùng chung cùng một phân hoạch 5 fold ngoài để đánh giá độ ổn định của việc huấn luyện). Trong mỗi lượt, 1 fold ngoài được cất đi làm tập `test` hoàn toàn không đụng tới; 4 fold còn lại lại được chia tiếp theo nhóm protein thành `inner train` và `val` (ví dụ ở lượt đầu tiên: 79.050 ô train, 18.443 ô validation, 24.919 ô test).
> - Ở đây em so sánh song song hai điều kiện tập train: **arm B** chỉ được học các peptide có $\text{WT PSI} \le 4$ (60.364 ô) và **arm D** được học toàn bộ W (79.050 ô), nhưng tập `val` và `test` giữ hoàn toàn giống nhau để so sánh công bằng.
> - **Khối giữa và khối phải (Đối chứng ghép cặp & chọn epoch):** Để biết hiệu quả thực sự đến từ đâu, em không chỉ chạy một mình LoRA. Em đặt nó cạnh hai hệ quy chiếu:
>   1. **9 mô hình ngôn ngữ protein đóng băng + hồi quy Ridge** (từ ESM-2 8M đến 650M, ProtT5, Ankh... tổng cộng 540 lượt fit).
>   2. **Đối chứng ghép cặp trực tiếp (frozen vs LoRA trên ESM-2 35M):** dùng chung y hệt dữ liệu, fold, seed, cùng mạng head và lịch học AdamW; chỉ khác duy nhất việc có gắn LoRA hay không.
> - Biểu đồ góc dưới bên phải minh họa đường lỗi validation MSE của một lượt chạy thật: mô hình dùng tập `val` để chọn epoch dừng sớm tốt nhất (chấm tròn lớn — thường ở epoch 2 với LoRA và epoch 1 với bản đóng băng), sau đó huấn luyện mới lại trên toàn bộ 4 fold ngoài rồi mới dự đoán lên tập `test`. Ghép 5 fold và lấy trung bình 3 seed, ta thu được **dự đoán ngoài fold (OOF) cho đủ cả 122.412 ô của W** mà không ô nào từng bị rò vào tập huấn luyện của chính nó.

---

### Slide 10 — Phần C: Huấn luyện cuối và bài kiểm tra bị khóa `[1:50]`

*Tiêu đề slide: C · Final training and the locked test*

> Sau khi hoàn thành Phần B, ta đã có đầy đủ kết quả đánh giá trên W. Nhưng 5 mô hình theo 5 fold chưa phải là một mô hình hoàn chỉnh để triển khai và đánh giá trên nguồn giữ lại T. Đó là lý do có **Phần C — Huấn luyện cuối và khóa bài kiểm tra**, gồm 5 bước trên làn W và bước thứ 6 trên làn T:
>
> - **Bước 1 — Khóa giao thức (Lock protocol):** Trước khi chạy bất kỳ dự đoán LoRA nào trên tập T, em viết sẵn toàn bộ kế hoạch phân tích — chốt cứng công thức mô hình, chỉ số đánh giá chính (MAE), đúng 2 phép so sánh đối chiếu và phương pháp tính khoảng tin cậy bootstrap — rồi đóng dấu mã băm kế hoạch (`campaign aa4fc2b7`). Lý do chọn nhánh **arm D** ở đây cũng được ghi rõ: chọn để khớp với mốc tham chiếu Ridge toàn dải, chứ không phải vì arm D có sai số thấp hơn arm B trên W.
> - **Bước 2 — Huấn luyện lại trên toàn bộ W (Refit on W):** Lấy lại ESM-2 35M gốc, huấn luyện cả **LoRA-D** và đối chứng **frozen-D** trên **100% tập W** với 3 seed (17, 29, 43). Không còn tách tập validation nữa; số epoch được cố định đúng bằng trung vị số epoch tối ưu đã tìm ra ở Phần B (với LoRA-D là đúng **2 epoch** cho mỗi seed, mỗi epoch mất khoảng 12,8 phút trên một GPU RTX 5060 Laptop).
> - **Bước 3 — Gộp trung bình 3 seed (Seed mean):** Mỗi seed xuất ra một file checkpoint rất nhỏ (chỉ khoảng **0,97 MB** chứa trọng số LoRA và head). Khi suy luận, ta lấy trung bình cộng điểm $\Delta\text{PSI}$ thô của cả 3 seed để giảm dao động.
> - **Bước 4 — Hiệu chuẩn xác suất 3 lớp (Calibrate):** Để phục vụ người dùng thực tế, em gắn thêm một bộ hiệu chuẩn hồi quy logistic đa thức để đổi điểm $\Delta\text{PSI}$ thành xác suất rơi vào 3 nhóm: giảm mạnh ($\le -1$, chiếm 1,3% trên W), trung tính (88,9%) và tăng mạnh ($\ge +1$, chiếm 9,8%). Điểm sống còn về mặt chống rò rỉ: **bộ hiệu chuẩn này chỉ được fit trên các dự đoán ngoài fold (OOF) của W từ Phần B, tuyệt đối không có một ô nào của T lọt vào đây**.
> - **Bước 5 — Đóng gói mô hình cuối & kiểm khớp (Final model):** Gom 3 checkpoint và bộ hiệu chuẩn vào model card kèm đầy đủ mã băm. Em thực hiện kiểm tra tính khớp (**parity: pass**), xác nhận kết quả suy luận trong mã nguồn web trùng khớp với mã nghiên cứu (sai lệch tối đa $3,0 \times 10^{-6}$). Lưu ý rằng sau bước này, tập W đã nằm trong tập train nên chỉ dùng để chẩn đoán chứ không đánh giá lại.
> - **Bước 6 — Mở khóa và chấm T đúng một lần (làn nét đứt cam bên dưới):** Đến lúc này, tập **T** (1.410 peptide, 39.234 ô, 730 nhóm protein) mới được chấm **đúng một lần duy nhất** để chạy 2 phép so sánh đã chốt trước: **LoRA-D vs frozen-D** và **LoRA-D vs Ridge W5-D**.

---

### Slide 11 — Kết quả 1: Phủ dải nhãn và LoRA giúp giảm sai số trên tập phát triển W `[1:15]`

*Tiêu đề slide: Result 1 · Full-range training and LoRA lower development error*

> Sau khi xong quy trình huấn luyện, em xin báo cáo **3 kết quả chính** bám sát 3 nguyên tắc đề xuất.
>
> **Kết quả 1** là đánh giá ngoài fold trên tập phát triển **W**, với chỉ số chính là **MAE vĩ mô theo peptide** (tính sai số tuyệt đối trung bình trong từng peptide rồi lấy trung bình trên các peptide — càng thấp càng tốt), kèm khoảng tin cậy bootstrap theo nhóm protein.
>
> - **Mốc tham chiếu tối thiểu:** Nếu một mô hình ngây thơ luôn đoán $\Delta\text{PSI} = 0$ ("không có tác động"), MAE sẽ là **0,4369**.
> - **Tác động của độ phủ nhãn:** Chỉ cần mở rộng dữ liệu huấn luyện từ vùng hẹp $\le 4$ sang toàn dải WT PSI, riêng hồi quy Ridge đã giảm MAE từ **0,4336 xuống 0,4078**.
> - **Tác động của thích nghi LoRA (biểu đồ bên trái):** Hình (a) cho thấy MAE của bản đóng băng (xám) và bản LoRA (xanh) ở cả hai nhánh B và D, cùng từng seed riêng lẻ; hình (b) là hiệu sai số `LoRA − frozen` với khoảng tin cậy 98,75% đã hiệu chỉnh — cả hai đều nằm hẳn dưới 0. Cụ thể ở nhánh D, **LoRA-D đạt MAE 0,3650** (loại bỏ **16,5%** sai số so với đoán 0), tốt hơn rõ rệt so với **frozen-D (0,3904**, chỉ loại bỏ 10,7%), và đạt AUROC xếp hạng sự kiện dương là **0,8536**. Ngoài ra trong báo cáo (RQ2, RQ3), việc dùng encoder đóng băng lớn hơn hay tiền huấn luyện khác điểm cuối đều thay đổi sai số ít hơn nhiều so với phủ dải nhãn và LoRA.
> - **Tuy nhiên, kết quả không đồng đều và có cái giá rõ ràng:** LoRA-D không tốt hơn LoRA-B (+0,0013); ở tầng peptide bền nhất ($\text{WT PSI} > 5$), không mô hình nào thắng được mốc đoán 0; và về tốc độ, LoRA mất **39,1 giây/tile trên CPU** so với chỉ **20,2 mili-giây** của Ridge hiệu chuẩn.

---

### Slide 12 — Kết quả 2: Nguồn giữ lại T — thắng cả hai đối chiếu, nhưng thua ở một tầng `[1:30]`

*Tiêu đề slide: Result 2 · Held-out source: both contrasts won, one stratum lost*

> **Kết quả 2** kiểm tra xem lợi thế của LoRA có còn giữ được khi chuyển sang **nguồn giữ lại T** (1.410 peptide, chấm đúng 1 lần sau refit trên toàn bộ W) hay không.
>
> - **Nhìn hình phía trên (`fig-transfer-contrasts`):** **LoRA-D đạt MAE 0,3470**, tốt hơn cả bản đối chứng đóng băng **frozen-D (0,3875)** lẫn mốc **Ridge W5-D (0,3991)**, và loại bỏ được **13,8%** sai số so với đoán 0 (0,4024). Cả hai đối chiếu đã khóa trước đều nghiêng rõ rệt về LoRA-D: giảm **0,0405** so với frozen-D và giảm **0,0522** so với Ridge, với khoảng tin cậy hoàn toàn dưới 0. Xếp hạng sự kiện dương đạt AUROC **0,9083**.
> - **Về xác suất:** Điểm Brier 3 lớp giảm từ **0,1291 xuống 0,1100**, nhưng sai số hiệu chuẩn riêng cho sự kiện dương (ECE) lại tăng từ **0,0384 lên 0,0523** — cho thấy không thể chỉ nhìn một chỉ số tổng hợp để kết luận xác suất đã hoàn hảo.
> - **Và đặc biệt, em giữ nguyên một kết quả âm rất đáng chú ý ở hình phía dưới (`fig-transfer-strata`):** Khi tách tập T theo độ bền gốc WT PSI, lợi thế của LoRA-D giảm dần và **đảo chiều ở tầng bền nhất ($\text{WT PSI} > 5$)**. Tại tầng này, việc đoán thẳng "không có tác động" lại thắng LoRA-D **0,0152 PSI**, với khoảng tin cậy **[0,0051; 0,0260]** nằm hoàn toàn trên 0 — tức là thất bại có ý nghĩa chứ không phải nhiễu ngẫu nhiên. Em đã chạy một phép kiểm định đặt trước để xem có phải LoRA thắng chung nhờ độ giống trình tự hay không, và kết quả loại trừ giả thuyết đó; cơ chế của sự đảo chiều ở tầng $> 5$ hiện vẫn chưa xác định được.
> - Cuối cùng, em nhắc lại giới hạn: vì T từng được khảo sát trước nên đây là bằng chứng **post-hoc transfer**, chưa phải kiểm chứng độc lập hoàn toàn.

---

### Slide 13 — Kết quả 3: Cùng một ngân sách chọn mẫu, thu được nhiều đột biến đúng hơn `[1:00]`

*Tiêu đề slide: Result 3 · One selection budget, more measured hits*

> Vậy việc giảm sai số MAE đó có ý nghĩa thực tế gì khi nhà sinh học cần chọn đột biến để thử nghiệm? **Kết quả 3** trả lời câu hỏi này bằng một mô phỏng chọn lọc cùng ngân sách (replay trên dự đoán OOF của tập W).
>
> Giả sử phòng thí nghiệm chỉ đủ nguồn lực chọn **10 đột biến đứng đầu cho mỗi peptide** — tức tổng ngân sách là **2.350 lượt chọn** trên 235 peptide. Nhìn vào đường cong ngân sách bên trái (trục ngang là số lượt chọn/peptide theo thang log): đường của **LoRA-D** luôn nằm cao hơn **Ridge W5-D** và cách rất xa chọn ngẫu nhiên ở mọi mức ngân sách trung gian.
>
> Cụ thể tại mốc 2.350 lượt chọn (thẻ xanh bên phải):
>
> - Nếu **chọn ngẫu nhiên**, kỳ vọng chỉ trúng khoảng **230** đột biến ổn định hóa (**Precision@10 = 9,78%**).
> - Dùng **Ridge W5-D**, thu được **1.087** đột biến đúng (**46,26%**).
> - Dùng **LoRA-D**, thu được **1.260** đột biến đúng (**53,62%**) — tức tăng thêm **173 đột biến trúng đích** (+7,36 điểm phần trăm so với Ridge, khoảng tin cậy 97,5% từ 3,36 đến 11,39).
>
> Tuy nhiên em nêu rõ giới hạn ngay thẻ cam phía dưới: đây là mô phỏng **hồi cứu** đếm trên số lượt chọn đột biến, chứ chưa đo chi phí tiền bạc thực tế hay hiệu suất trong một thí nghiệm tiền cứu ngoài phòng lab.

---

### Slide 14 — Vì sao ứng dụng đăng ký tới hai mô hình mặc định? `[1:00]`

*Tiêu đề slide: Why two models are registered as defaults*

> Trước khi vào phần ứng dụng, có một câu hỏi thực tế rất dễ gặp: *LoRA-D chính xác hơn rõ rệt, vậy tại sao không thay thế hoàn toàn mô hình Ridge cũ?*
>
> Slide này giải thích bài toán đánh đổi kỹ thuật đó dựa trên số liệu đo thực tế:
>
> - **Mô hình Ridge hiệu chuẩn (`Calibrated ridge` — cột giữa)** được giữ làm **mặc định tích hợp và mặc định cho cấu hình công khai** vì 3 lý do: cực nhanh (**20,2 ms/tile** ở phân vị 95, chạy mượt trên máy chủ nhỏ không GPU), có bộ hiệu chuẩn Platt đã kiểm chứng (giảm Brier từ 0,1272 xuống 0,0925 trên benchmark giới hạn), và đặc biệt là có **cổng kiểm soát miền (domain gate)** được xây và đánh giá riêng cho chính nó (đạt AUROC **0,9111**).
> - **Mô hình LoRA-D (cột phải)** là **mặc định trên bản cài đặt cục bộ (local)** của em: sai số thấp nhất ở cả W (0,3650) lẫn T (0,3470), và đã đáp ứng đủ 3 điều kiện kỹ thuật của mô hình phục vụ (checkpoint xác định, nguồn gốc bộ hiệu chuẩn rõ ràng, và đạt 9/9 ca kiểm tra khớp suy luận với sai lệch tối đa $3,0 \times 10^{-6}$).
> - **Lý do chưa đưa LoRA-D lên mặc định công khai:** Trên CPU, mỗi tile mất tới **39,1 giây** — chậm gấp **1.938 lần** Ridge và vượt mục tiêu phản hồi 300 ms tới hai bậc độ lớn, khiến việc chấm cả một protein dài trở nên không khả thi trên máy chủ nhỏ. Hơn nữa, cổng miền cũ của baseline không thể mặc nhiên áp dụng cho một mô hình học toàn dải PSI mới.
>
> Em nhấn mạnh câu chốt cuối slide: đây là **lựa chọn cấu hình phần mềm dựa trên bằng chứng kỹ thuật**, không xếp hạng hai mô hình và không thay đổi bất kỳ kết luận khoa học nào.

---

### Slide 15 — Tổng quan ứng dụng web *Degron Footprint* & Demo trực tiếp `[1:00 + 3:00 demo]`

*Tiêu đề slide: Application overview · the Degron Footprint tool*

> Để đưa các mô hình và bằng chứng trên vào sử dụng thực tế, em xây dựng ứng dụng web **Degron Footprint** với 4 nhóm chức năng chính bên trái:
>
> 1. **Dự đoán và xếp hạng:** Cho phép nhập một đoạn 28 amino acid hoặc chọn một tile từ protein UniProt để nhận ma trận hiệu ứng $28 \times 19$, bản đồ dấu ấn (footprint) theo từng vị trí và bảng xếp hạng đột biến; protein nguyên chiếc chạy bằng job nền bền bỉ.
> 2. **Bằng chứng đứng trước con số:** Điểm em chú trọng nhất về UX khoa học là **cổng miền hai tầng và cảnh báo luôn hiển thị trước điểm số** — đi kèm chú giải biến thể ClinVar, cho phép nhập dữ liệu đo thực nghiệm để so sánh và truy vết nguồn gốc mô hình.
> 3. **Không gian làm việc:** Hỗ trợ quản lý Project, lịch sử chạy, lưu snapshot kết quả bất biến (giữ nguyên phiên bản mô hình và chú giải tại thời điểm lưu) và xuất báo cáo kèm xuất xứ.
> 4. **Hai mô hình, hai chế độ vận hành:** Cho phép chọn và so sánh trực tiếp giữa Ridge hiệu chuẩn và LoRA-D; hỗ trợ chạy chế độ tài khoản có đăng nhập/phân quyền/hạn mức hoặc chế độ một người dùng; lưu ý cấu hình công khai mới kiểm thử trên máy local, chưa triển khai lên máy chủ ngoài.
>
> Bên phải là kiến trúc hệ thống đóng gói bằng **Docker Compose** trên một máy: giao diện React sau nginx, dịch vụ FastAPI tích hợp suy luận cả hai mô hình, worker độc lập lấy việc từ hàng đợi **PostgreSQL 16** (nên job không mất khi khởi động lại), và một tiến trình ETL nạp dữ liệu tham chiếu kèm kiểm tra mã băm. Em cũng nhắc rõ: đây là công cụ phần mềm đã qua kiểm thử nghiệm thu trên máy local, không phải kiểm chứng sinh học.
>
> **Sau đây em xin phép chuyển sang màn hình ứng dụng để demo trực tiếp khoảng 3 phút.**

*(Gợi ý mạch nói nhanh cho 3 phút Demo ngay sau Slide 15, bám [outline.md §5](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/outline.md#L63-L81)):*

- **`0:00 – 0:15` Mở đầu:** Nhắc lại một câu: *"Đây là công cụ phần mềm trên benchmark phát triển, không phải kiểm chứng sinh học."*
- **`0:15 – 0:50` Mở protein `A6NMZ7`, chọn tile 28:** Chỉ cho hội đồng thấy bản đồ tile có gắn nhãn miền rõ ràng (đã đo / dự đoán / ranh giới), không chỉ tô màu cảm tính.
- **`0:50 – 1:40` Màn hình kết quả:** Đọc từ trên xuống dưới: **banner cổng miền → cảnh báo → nhãn bằng chứng → ma trận $28 \times 19$ → cột footprint**. Nhấn mạnh: *"Cảnh báo luôn đứng trước điểm số; tile này có mặt trong tập huấn luyện nên hệ thống ghi rõ đây không phải ước lượng ngoài mẫu."*
- **`1:40 – 2:20` Lưu vào Project (`Save to project`):** Mở lại bản phân tích vừa lưu để chỉ rõ đây là snapshot bất biến (lưu kèm model, cổng miền và chú giải của ngày hôm đó).
- **`2:20 – 3:00` Mở History → job protein `PTEN` đã chạy sẵn (bằng Ridge hiệu chuẩn):** Cho thấy job chạy bền qua hàng đợi DB, xử lý được cả protein dài (có tile ngoài miền bị cổng miền từ chối đúng thiết kế); nếu còn vài giây thì mở nhanh mục *Model & evidence*. Sau đó quay lại **Slide 16**.

---

### Slide 16 — Kết luận `[1:00]` *(Giữ trên màn hình khi hỏi đáp)*

*Tiêu đề slide: Conclusions: what the evidence supports and where it stops*

> Để khép lại bài báo cáo, em xin tóm tắt trung thực qua 3 cột: **những gì bằng chứng ủng hộ**, **những gì đề tài chưa chứng minh**, và **bước tiếp theo**.
>
> - **Bằng chứng ủng hộ (cột trái):**
>
>   1. Phủ rộng dải nhãn WT PSI quan trọng hơn việc chỉ tăng số lượng cụm protein.
>   2. Thích nghi encoder bằng LoRA giảm sai số rõ rệt so với đối chứng đóng băng ghép cặp, cả trên tập phát triển W lẫn trên nguồn giữ lại T.
>   3. Dưới cùng một ngân sách chọn mẫu, xếp hạng của LoRA-D thu hồi được nhiều đột biến đúng hơn đáng kể so với Ridge và chọn ngẫu nhiên.
>   4. Ứng dụng web hoàn chỉnh đã vượt qua bộ kiểm thử nghiệm thu trên máy local.
> - **Những gì chưa chứng minh được (cột giữa):**
>
>   1. Chưa phải kiểm chứng độc lập hoàn toàn vì tập T từng được khảo sát trước đó.
>   2. Không có lợi ích tổng quát trên mọi vùng dữ liệu — ở tầng ổn định nhất ($\text{WT PSI} > 5$), dự đoán "không hiệu ứng" vẫn thắng mô hình.
>   3. Ba seed huấn luyện dùng chung một phân hoạch fold ngoài nên không phải ba tập kiểm tra độc lập.
>   4. Chưa có kiểm chứng thực nghiệm wet-lab mới, chưa khẳng định trên protein nguyên chiếc hay lâm sàng; và cấu hình công khai chưa triển khai thực tế.
> - **Hướng phát triển tiếp theo (cột phải):** Đánh giá trên một bộ nhãn mới hoàn toàn không tham gia vào bất kỳ quyết định thiết kế nào; thử nghiệm tiền cứu danh sách ứng viên; và triển khai cấu hình công khai để đo đạc vận hành thực tế.

---

### Slide 17 & Slide 18 — Tài liệu tham khảo *(Lướt nhanh, không cần đọc)* `[0:05]`

*Tiêu đề slide: References (1/2) & References (2/2)*

> Đây là danh sách 17 tài liệu tham khảo chính được trích dẫn trên slide, đánh số theo đúng thứ tự xuất hiện để quý thầy cô tiện đối chiếu trong phần hỏi đáp ạ. *(Lướt sang Slide 19)*

---

### Slide 19 — Cảm ơn `[0:10]`

*Tiêu đề slide: Thank you*

> Phần trình bày của em đến đây là kết thúc. Em xin chân thành cảm ơn quý thầy cô trong hội đồng và TS. Hồ Quang Thái đã dành thời gian lắng nghe. Em xin sẵn sàng tiếp nhận các góp ý và câu hỏi từ hội đồng ạ. *(Sau đó có thể lùi về **Slide 16** để giữ bản tóm tắt kết luận trên màn hình trong lúc Q&A).*

---

### Slide 20 — Slide dự phòng: RQ2 — Biểu diễn và các mô hình công bố *(CHỈ mở khi hội đồng hỏi)*

*Tiêu đề slide: Backup · Representation (RQ2): bigger frozen encoders and published predictors do not win*

*(Dùng khi hội đồng hỏi: **"Tại sao em chỉ dùng ESM-2 35M mà không dùng bản 650M lớn hơn?"** hoặc **"Mô hình của em so với PAP hay Degformer thì sao?"**)*

> Dạ em xin phép mở slide dự phòng số 20 để trả lời câu hỏi này bằng số liệu thực nghiệm trong báo cáo:
>
> - **Về kích thước pLM (biểu đồ bên trái và thẻ trên bên phải):** Em đã thử nghiệm cả **9 mô hình ngôn ngữ protein đóng băng** kết hợp hồi quy Ridge trên toàn dải W (từ ESM-2 8M, 35M, 150M, 650M cho đến ESM-1b, ESM-1v, ESM C, ProtT5 và Ankh). Trục dọc của hình chỉ trải từ **0,400 đến 0,407 PSI**, tức là cả 9 mô hình chỉ chênh nhau rất nhỏ — từ **0,3995** (ESM-2 8M) đến **0,4056** (ESM-2 650M/ProtT5). Trong họ ESM-2, mô hình đóng băng càng lớn lại không hề giảm sai số; thêm ngữ cảnh W5 chỉ cải thiện nhẹ ở 3/9 mô hình và không có ý nghĩa thống kê. Ngay cả khi chọn lồng nhau trong 36 ứng viên cũng chỉ đạt MAE **0,3945** — thua rất xa mức **0,3650** của LoRA-D. Em cũng xin lưu ý rõ: đây là thí nghiệm trên đặc trưng đóng băng, còn LoRA trên các pLM lớn hơn em chưa thử nghiệm trong khuôn khổ phần cứng hiện tại.
> - **Về so sánh với các bộ dự đoán đã công bố (thẻ dưới bên phải):** Trên benchmark giới hạn **91 peptide** (đánh giá bằng AUROC):
>   - Hồi quy **Ridge** của em đạt **0,8082**, vượt trội hơn **$\Delta\text{PAP}$ đóng băng** của Voutsinos 2026 (**0,7693**, hơn +0,0389 với khoảng tin cậy [+0,0216; +0,0571]).
>   - Với **Degformer**, checkpoint công bố đạt AUROC rất cao là **0,9248**, nhưng khi em kiểm tra thì có tới **88,12%** số ô đột biến (và toàn bộ 91 chuỗi gốc) đã nằm sẵn trong tệp huấn luyện của nó. Khi em huấn luyện lại sạch đúng kiến trúc Degformer trên cùng phân hoạch fold của luận văn, AUROC chỉ còn **0,7500** — thấp hơn Ridge tới 0,0582.

---

Nếu bạn muốn, mình có thể giúp tiếp một trong hai việc:

1. Rút gọn bản này thành một **bảng "phao nhắc ý" (cue card) ngắn 1 trang** để bạn cầm tay/nhìn lướt khi luyện nói.
2. Cập nhật lại file [presentation/speaker-script.md](file:///wsl.localhost/Ubuntu/home/ngthtrong/CT553H/presentation/speaker-script.md) theo đúng kịch bản mới này (chỉ sửa khi bạn xác nhận).
