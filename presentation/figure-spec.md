# Đặc tả nội dung bốn hình quy trình huấn luyện

Viết ngày 08/12/2026 để Trọng vẽ lại bằng công cụ khác và thử bố cục / phong
cách trình bày khác. **Tài liệu này chỉ mô tả nội dung bắt buộc phải có**, không
quy định bố cục, màu sắc, phông hay kiểu minh hoạ — những thứ đó để người vẽ tự
quyết.

Bản đang dùng trong deck: `presentation/assets/slides/training-overview-visual.png`
và `training-{a,b,c}-illustrated.png` (slide 7–10). Xem `outline.md` §16.

---

## 0. Bối cảnh

Bốn hình mô tả **toàn bộ quy trình huấn luyện** của đề tài degron-footprint:
từ dữ liệu công khai đến model cuối và bài kiểm tra bị khoá.

- **Hình tổng thể** (slide 7): cả ba phần a, b, c trong một hình, mức khái quát.
- **Hình A** (slide 8): phần a, dữ liệu.
- **Hình B** (slide 9): phần b, phát triển lồng nhau trên W.
- **Hình C** (slide 10): phần c, huấn luyện cuối và chấm T.

Hình A, B, C là bản phóng to của ba cột trong hình tổng thể. Người xem đã thấy
hình tổng thể ở slide trước, nên A/B/C không cần lặp lại ngữ cảnh.

Chữ trong hình bằng **tiếng Anh** (luận văn viết tiếng Anh). Thuật ngữ bám theo
`report/thesis-terms.md`.

---

## 1. Ràng buộc chung — bắt buộc với cả bốn hình

### 1.1 Cỡ chữ

Hình đặt trên slide 13,33 × 7,5 in, vùng nội dung rộng 11,5 in và cao 5,8 in.
**Không dòng chữ nào được nhỏ hơn ~11 pt khi chiếu.**

Cách tính: ảnh được co theo tỉ lệ, cạnh nào chạm giới hạn trước thì cạnh đó
quyết định. Với khung rộng `W` px, cao `H` px:

```
bề rộng hiển thị (in) = min(11,5 ; 5,8 × W / H)
pt mỗi px             = bề rộng hiển thị × 72 / W
```

Ví dụ: khung 1240 × 608 → hiển thị 11,5 in → 0,668 pt/px → chữ 16,5 px ≈ 11 pt.
**Khung càng to thì chữ tính theo px phải càng to.** Bản cũ sai ở chỗ này: chữ
10–12 px trên khung 1088–1296 px chỉ còn 7,6–9 pt khi chiếu.

### 1.2 Giới hạn khoa học không được phá

Hình **không được** ngụ ý điều gì mạnh hơn những gì đã chứng minh:

1. **T không bao giờ tham gia fit, chọn cấu hình hay hiệu chuẩn.** T chỉ được
   chấm **một lần**, sau khi huấn luyện xong.
2. **T đã được khảo sát ở công việc trước** → đây là *post-hoc transfer*, không
   phải một tập kiểm tra độc lập. Phải nói rõ trên hình.
3. **Arm B chỉ hạn chế ô huấn luyện** (WT PSI ≤ 4). Tập validation trong và
   tập test ngoài luôn giữ nguyên toàn dải ở cả hai arm.
4. **Ba seed dùng chung một phân hoạch fold ngoài** → không phải ba mẫu độc lập.
5. Dự đoán trên W sau khi refit toàn bộ W là **trong mẫu**, chỉ để chẩn đoán.
6. Không gọi kết quả là "đã nghiệm thu", "đã triển khai" hay "đóng G2/G3".

### 1.3 Nguồn số liệu

Mọi con số trên hình phải truy được về một trong ba nguồn, **không gõ tay**:

| Nguồn | Nội dung |
| --- | --- |
| Macro luận văn `report/assets/ch4/*.tex` | số peptide, số ô, số nhóm, rank/alpha, số checkpoint |
| `presentation/assets/slides/training-figure-data.json` | mảng số cho mọi biểu đồ nhỏ (xem §6) |
| `research/lora-refit-transfer-2026-11-16/model-card.json` | campaign, revision nền, hash checkpoint, parity |

---

## 2. Hình tổng thể

**Mục đích:** người xem nắm được toàn bộ đường đi trong khoảng 30 giây, và thấy
rõ T tách khỏi mọi thứ cho tới bước cuối.

**Chia ba phần có nhãn a, b, c**, đọc từ trái sang phải (hoặc trên xuống).

### Phần a — dữ liệu (4 bước + 2 tập)

| Khối | Nội dung bắt buộc |
| --- | --- |
| 1 | GPS assay, Zhang và cộng sự 2023 |
| 2 | Số đọc → PSI; QC: ≥ 10 đọc mỗi ô |
| 3 | Nhãn ΔPSI = PSI(đột biến) − PSI(WT) |
| 4 | Gom nhóm protein: 221 nhóm, 5 fold ngoài |
| T | Tập giữ lại: 1.410 peptide, 39.234 ô |
| W | Tập phát triển: 235 peptide, 122.412 ô |

Bước 4 **chẻ** thành T và W. Hai tập phải phân biệt được bằng mắt (T là tập bị
khoá, W là tập làm việc).

### Phần b — phát triển lồng nhau trên W

| Khối | Nội dung bắt buộc |
| --- | --- |
| Đầu vào | Một ô đột biến: chuỗi → ΔPSI |
| Khung lặp | Lặp cho 3 seed × 5 fold ngoài |
| Chia fold | 4 phần train + 1 phần test; bên trong train lại chia inner train / validation |
| Hai arm | Arm B: WT PSI ≤ 4 · Arm D: toàn dải W |
| Hai họ công thức | Ridge trên 9 pLM đóng băng **song song với** ESM-2 35M (đóng băng so với LoRA) |
| Chọn cấu hình | theo MSE của tập validation **bên trong** tập huấn luyện |
| Refit | Huấn luyện lại rồi chấm fold chưa đụng tới |
| Đầu ra | 122.412 dự đoán ngoài fold, trung bình 3 seed |

**Khung lặp phải nhìn ra là vòng lặp** (nét đứt, nhãn "repeat", hoặc tương
đương). Hai họ công thức phải song song, không nối tiếp.

### Phần c — huấn luyện cuối (6 bước, theo đúng thứ tự)

1. Khoá giao thức — trước mọi điểm số trên T
2. Refit trên toàn bộ W — LoRA-D, 3 seed
3. Gộp seed — trung bình điểm ΔPSI thô
4. Hiệu chuẩn 3 lớp — chỉ fit trên dự đoán ngoài fold của W
5. Model cuối — ΔPSI + xác suất lớp
6. Chấm T một lần — chỉ để đánh giá

### Liên kết bắt buộc giữa ba phần

- W (phần a) → đầu vào của phần b
- cấu hình đã chọn (phần b) → bước refit (phần c, bước 2)
- dự đoán ngoài fold của W (phần b) → bộ hiệu chuẩn (phần c, bước 4)
- T (phần a) → bước chấm T (phần c, bước 6), **vẽ khác hẳn các mũi tên kia**
  (nét đứt, hoặc đi vòng dưới) để thấy T bỏ qua toàn bộ phần b và các bước 1–5

Chú giải phân biệt: dữ liệu · phát triển · trọng số đã huấn luyện · quyết định
đã khoá và đầu ra cuối · nguồn giữ lại T.

---

## 3. Hình A — thu thập và xử lý dữ liệu

**Mục đích:** nhãn đến từ đâu, được lọc thế nào, và vì sao W tách được khỏi T.

Bốn bước nối tiếp, rồi chẻ sang T và W.

### Bước 1 — GPS assay

- Nguồn: Zhang và cộng sự 2023
- Thư viện saturation → W; thư viện scanning → T
- Sáu bin phân loại theo tỉ số GFP/DsRed, bin 1 = kém bền, bin 6 = bền

**Hình minh hoạ:** số đọc của một ô ví dụ trải trên sáu bin, hai nửa nhân bản
a và b vẽ cạnh nhau. Dữ liệu: `example.cell.bins.sat_a` và `sat_b` =
`[0, 0, 12,4, 32,1, 59,9, 29,5]` và `[0, 0, 10,5, 32,2, 51,9, 19,2]`.

### Bước 2 — số đọc thành PSI

- PSI = trung bình chỉ số bin 1–6, **có trọng số theo số đọc**
- QC: ≥ 10 đọc mỗi ô; ≥ 10 ô đồng nghĩa hợp lệ mỗi nửa
- **Không có ngưỡng PSI**, không loại peptide nào theo độ bền của WT

**Hình minh hoạ:** phân bố số đọc mỗi ô (trục log), kèm vạch ngưỡng QC ở 10.
Dữ liệu: `reads_hist` (19 bin, trục log10 từ 1,0 đến 3,85), trung vị 327 đọc.
Vạch ngưỡng phải nổi bật — đó là chỗ dữ liệu bị loại.

### Bước 3 — nhãn ΔPSI

- ΔPSI = PSI(đột biến) − PSI(WT)
- PSI(WT) = trung vị của các ô đồng nghĩa trong cùng nửa
- Nhãn saturation = trung bình của hai nửa a và b
- Tối đa 28 × 19 = 532 ô mỗi peptide
- Sự kiện: ΔPSI ≥ +1 là dương, ≤ −1 là âm

**Hình minh hoạ:** heat map ΔPSI của một peptide, 28 vị trí × 20 acid amin.
Dữ liệu: `example.matrix` (peptide `A6NMZ7_COL6A6_28`, chuỗi
`DIMFLVDSSGSIGPENFSKMKTFMKNLV`, 532 ô). Thang màu **phân kỳ đối xứng quanh 0**,
giới hạn ±2, kèm thanh màu có nhãn −2 / 0 / +2. Ô WT không có giá trị → tô màu
riêng (xám), không để trắng như giá trị 0.

Đánh dấu một ô ví dụ: **L5D, ΔPSI = +1,73** (vị trí 5, D). Đây là ô được dùng
xuyên suốt cả bốn hình, nên cách đánh dấu nên thống nhất.

### Bước 4 — nhóm protein và chia fold

- Nhóm bằng MMseqs2, cụm cov80 trên UniProt, cộng thêm hit cov50 và hợp các
  trình tự trùng khít → 221 nhóm
- 5 fold ngoài chia **theo nhóm**, dùng chung cho mọi công thức
- Mỗi nhóm nằm trọn trong một fold
- Chia nhóm bên trong riêng cho từng seed 17, 29, 43

**Hình minh hoạ:** phân bố PSI(WT) của 235 peptide, có vạch ở 4 để thấy ranh
giới arm B. Dữ liệu: `psi_wt_hist`, bốn tầng `le3` 91 · `gt3_le4` 85 ·
`gt4_le5` 36 · `gt5` 23 peptide. Kèm 5 fold, mỗi fold 47 peptide
(`folds`: 44–45 nhóm, 23.802–24.919 ô mỗi fold).

### Hai tập ở cuối

| | T · giữ lại | W · phát triển |
| --- | --- | --- |
| Nguồn | scanning rep1 (`scan_T`) | saturation, toàn dải PSI |
| Thay thế | R/A/S | tất cả 19 acid amin |
| Peptide | 1.410 | 235 |
| Ô | 39.234 | 122.412 |
| Nhóm | 730 | 221 |
| Ghi chú | đã khảo sát ở công việc trước | không chia sẻ nhóm nào với T |

---

## 4. Hình B — phát triển lồng nhau trên W

**Mục đích:** cho thấy việc chọn cấu hình diễn ra **bên trong** tập huấn luyện,
và hai nhánh frozen / LoRA được so khớp công bằng.

Hình chia ba vùng. Vùng 2 là phần nặng nhất.

### Vùng 1 — chia lồng nhau và đầu ra

- Lặp cho mỗi seed ∈ {17, 29, 43} × mỗi fold ngoài k ∈ {1…5} → 15 lượt mỗi
  công thức mỗi arm
- Một lượt ví dụ (seed 17, fold 1), **chia theo nhóm protein chứ không theo ô**:

  | | ô | nhóm |
  | --- | --- | --- |
  | inner train | 79.050 | 142 |
  | inner validation | 18.443 | 35 |
  | outer test | 24.919 | 44 |

- Ô huấn luyện theo arm: **D 79.050** (toàn dải) so với **B 60.364** (WT PSI ≤ 4)
- Ghi rõ: validation và test giữ nguyên toàn dải ở cả hai arm
- Refit cấu hình đã chọn trên toàn bộ nhóm huấn luyện ngoài, rồi chấm fold k
- Đầu ra: dự đoán ngoài fold cho **cả 122.412 ô của W**, trung bình 3 seed;
  chỉ số peptide-macro MAE và AUROC, bootstrap theo nhóm protein

**Hình minh hoạ:** lưới 3 seed × 5 fold (đánh dấu lượt đang nói tới); thanh
chia tỉ lệ ba phần train/val/test; hai thanh so sánh số ô arm D và arm B.

### Vùng 2 — đầu vào và lượt truyền xuôi (LoRA-D)

- Đầu vào: tile WT 28 acid amin và tile đột biến, chỉ khác nhau ở một vị trí
  (ví dụ L5 → D). Dùng chuỗi `DIMFLVDSSGSIGPENFSKMKTFMKNLV`.
- **Phải nói rõ: PSI đo được, số đọc, ID nhóm và ID fold không bao giờ là đầu
  vào của mô hình.** Chúng chỉ là nhãn, điều kiện huấn luyện và phân tầng.
- Encoder ESM-2 35M: 12 lớp, hidden 480, 20 head, **đóng băng**
- Adapter LoRA đặt trên **query và value** của mọi lớp, rank 8, alpha 16
- Hai tile đi qua cùng một encoder → hai tensor 28 × 480 → lấy hiệu (mut − WT)
- Gộp thành 1020 giá trị: 480 tại vị trí đột biến + 480 trung bình + 60 đặc
  trưng trình tự
- Head: Linear 1020 → 64, ReLU, dropout 0,2, Linear 64 → 1
- Số tham số học được: **249.729** = 184.320 (LoRA) + 65.409 (head),
  bằng **0,74%** của 33.763.171 trọng số encoder

**Hình minh hoạ:** chồng 12 lớp với chấm đánh dấu vị trí adapter; hai tensor và
phép trừ; dải 1020 giá trị chia ba đoạn; thanh tỉ lệ 0,74%.

### Vùng 3 — các công thức và cách chúng huấn luyện

- **9 pLM đóng băng + ridge:** ESM-2 8M / 35M / 150M / 650M, ESM-1b 650M,
  ESM-1v 650M, ESM C 300M, ProtT5 encoder, Ankh base
- Đặc trưng: Δ tại vị trí + Δ trung bình embedding, PCA-64 + 60 đầu vào trình
  tự, cộng ngữ cảnh có thứ tự quanh vị trí đột biến
- Ridge chọn λ ∈ {0,1 … 1000} theo MSE của tập validation trong
- **9 × 2 × 2 arm = 36 công thức** mỗi seed mỗi fold → **540 fit**.
  Thừa số 2 ở giữa là bề rộng ngữ cảnh: luận văn (Ch.2, dòng 242) ghi "W3 and W5
  denote the two widths used". Nếu hình muốn ghi rõ thì **kiểm lại trong
  `research/kaggle-roadmap-2026-10-31/EXECUTION-PROTOCOL.md` trước khi in**, vì
  bản hình cũ chỉ ghi "± W5 context" nên không phân giải được thừa số này.
- **Cặp ghép:** frozen và LoRA dùng chung dữ liệu, fold, seed và cùng một head
- Huấn luyện: AdamW 1e-4, weight decay 0,01, batch 8, FP32, clip 1,
  tối đa 20 epoch, patience 4 trên validation trong

**Hình minh hoạ:** đường MSE validation theo epoch của một lượt (seed 17,
fold 1), hai đường frozen-D và LoRA-D, đánh dấu epoch được chọn.
Dữ liệu `logs.lora_D_17_0.epochs` = [0,2448 · 0,2392 · 0,2449 · 0,2470 ·
0,2480 · 0,2507] (tốt nhất epoch 2) và `logs.frozen_D_17_0.epochs` =
[0,2637 · 0,2691 · 0,2704 · 0,2762 · 0,2757] (tốt nhất epoch 1).

**Ghi chú trung thực bắt buộc:** đây là **một** trong 15 lượt của công thức đó,
không phải đường trung bình.

---

## 5. Hình C — huấn luyện cuối và bài kiểm tra bị khoá

**Mục đích:** cho thấy giao thức được khoá **trước**, và T chỉ bị chạm vào ở
bước cuối cùng.

Sáu bước, thứ tự 1 → 6 phải đọc được rõ ràng.

### 1. Khoá giao thức

- Công thức, điểm cuối, **hai đối chiếu** và cách tính khoảng tin cậy được ghi
  lại **trước mọi dự đoán LoRA trên T**
- Bản kế hoạch được ghi kèm định danh riêng: campaign `aa4fc2b7`
- Arm D được chọn sau khi biết kết quả phát triển trên W, **nhưng trước mọi kết
  quả chuyển giao**; chọn để khớp với ridge toàn dải, không phải vì sai số thấp hơn

### 2. Refit trên toàn bộ W

- Cả LoRA-D và frozen-D, seed 17, 29, 43
- Khởi động lại từ ESM-2 35M đã ghim: `facebook/esm2_t12_35M_UR50D`,
  revision `6fbf070e65b0`
- LoRA rank 8, alpha 16
- Số epoch = trung vị trên các fold phát triển: **LoRA 2/2/2, frozen 1/2/2**
- **Không early stopping, không có tập validation** ở bước này
- Khoảng 12,8 phút mỗi epoch trên một GPU RTX 5060 Laptop

**Hình minh hoạ:** vệt loss theo lô của ba seed. Dữ liệu
`logs.refit_lora_D_{17,29,43}.trace`. **Ghi chú:** log chỉ ghi loss khoảng mỗi
370 lô nên vệt rất nhiễu — không được làm mượt để trông đẹp hơn.

### 3. Gộp seed

- Trung bình **3 điểm ΔPSI thô**
- Mỗi seed một checkpoint 1.016.583 byte (≈ 0,97 MiB), gồm adapter + head
- Hash đầu: seed 17 `3a0027`, seed 29 `403602`, seed 43 `86ed1a`
- Điểm trung bình mới đi vào bộ hiệu chuẩn

### 4. Hiệu chuẩn ba lớp

- Hồi quy logistic đa thức, **chỉ fit trên dự đoán ngoài fold của W** (3 seed)
- Ba lớp: ΔPSI ≤ −1 · (−1, 1) · ≥ +1
- Tỉ lệ nhãn thật trên 122.412 ô của W: **1.577 · 108.782 · 12.053**
  (1,3% · 88,9% · 9,8%) — hình phải cho thấy lớp giữa áp đảo
- Áp dụng đúng một lần lên điểm đã gộp
- Quần thể fit được ghi lại; mỗi lần fit đều khẳng định **không có ô nào của T**

### 5. Model cuối

- Đầu ra: ước lượng ΔPSI + xác suất ba lớp
- 3 checkpoint LoRA-D + bộ hiệu chuẩn (hash `4a982bb2`)
- Model card ghi ID, hash, revision nền
- Kiểm nạp lại checkpoint: 32 hàng mỗi seed, lệch tối đa **0,0**, dung sai 1e-5
- Kiểm giữa các runtime: lệch tối đa 3,0e-06

### 6. Chấm T một lần

- **Chỉ để đánh giá.** T không bao giờ fit hay tinh chỉnh bất cứ thứ gì.
- T: 1.410 peptide, 39.234 ô, 730 nhóm
- Hai đối chiếu đã ghi trước ở bước 1: **LoRA-D so với frozen-D cùng điều kiện**
  và **LoRA-D so với ridge W5-D đã khoá**
- **T đã được khảo sát ở công việc trước → post-hoc transfer.** Câu này bắt buộc
  phải có trên hình, không được bỏ xuống ghi chú.

Mũi tên từ bước 5 sang bước 6 nên vẽ khác các mũi tên khác, để thấy đây không
phải một bước huấn luyện mà là một lần đo.

---

## 6. Dữ liệu sẵn có cho các biểu đồ nhỏ

`presentation/assets/slides/training-figure-data.json` (59 KB) do
`presentation/build_training_figdata.py` sinh ra, chỉ đọc, không nạp model.
Công cụ vẽ nào đọc được JSON đều dùng lại được:

| Khoá | Nội dung | Dùng ở |
| --- | --- | --- |
| `example.matrix` | ma trận ΔPSI 28 × 20, `null` ở ô WT | A bước 3 |
| `example.cell.bins` | số đọc 6 bin, hai nửa a và b | A bước 1 |
| `reads_hist` | phân bố số đọc mỗi ô, log10, 19 bin | A bước 2 |
| `psi_wt_hist` | phân bố PSI(WT) 235 peptide + 4 tầng | A bước 4 |
| `folds` | 5 fold: peptide, nhóm, ô | A bước 4, B vùng 1 |
| `inner_split_seed17_fold0` | ô và nhóm của một lượt, số ô theo arm | B vùng 1 |
| `params` | số tham số encoder / LoRA / head | B vùng 2 |
| `logs.*.epochs` | MSE validation theo epoch | B vùng 3 |
| `logs.*.trace` | loss theo lô | B vùng 3, C bước 2 |
| `class_mix` | tỉ lệ ba lớp nhãn trên W | C bước 4 |
| `model_card` | campaign, revision, checkpoint, parity | C bước 1, 3, 5 |

Sinh lại: `.venv/bin/python -I presentation/build_training_figdata.py`.

---

## 7. Những gì **cố ý không** đưa vào hình

Các chi tiết sau đã có trong ghi chú người nói (`build_deck.py`) và trong luận
văn. Đưa chúng lên hình là lý do bản cũ bị quá tải chữ:

- Phép tính PSI đầy đủ của ô ví dụ (12,4×3 + 32,1×4 + 59,9×5 + 29,5×6 chia cho
  133,9 đọc = 4,80)
- Số nhóm của từng phần trong một lượt chia
- 9.882 lô mỗi epoch; ~9 phút (LoRA) và ~4 phút (frozen) mỗi epoch khi phát triển
- Tên model nền đầy đủ và revision 40 ký tự
- Số hàng parity và dung sai (chỉ cần "parity: pass" trên hình)
- Quần thể fit của bộ hiệu chuẩn
- 5.000 lần lấy mẫu bootstrap
- Chỉ số thứ cấp Precision@10 và Brier

Nếu bố cục mới còn chỗ trống thì **để trống**, đừng lấp bằng những dòng này.
