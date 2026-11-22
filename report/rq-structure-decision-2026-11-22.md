# Rà luồng logic câu hỏi nghiên cứu — chờ quyết định (D-R4 mở rộng)

Lập ngày **22/11/2026** theo yêu cầu của Trọng: *"xếp lại theo câu hỏi nghiên cứu nhưng trước hết kiểm tra lại
luồng logic trình bày của các câu hỏi nghiên cứu, nếu không hợp lý thì chỉnh sửa lại câu hỏi nghiên cứu luôn"*.

Chưa sửa câu hỏi trong nguồn LaTeX. Mục này chỉ nêu chẩn đoán + phương án, chờ Trọng chọn.

---

## 1. Câu hỏi hiện tại (introduction.tex §Research Questions)

| RQ | Nội dung | Mục kết quả đang trả lời |
| --- | --- | --- |
| RQ1 | Training-label coverage: mở rộng dải WT-PSI khi train có cải thiện không, miền nào lợi/hại | learning curve, số cụm, ngưỡng, ridge B→D toàn dải, LoRA B vs D theo strata |
| RQ2 | Representation and head: ngữ cảnh có thứ tự và biểu diễn pLM có cải thiện baseline ghép cặp; CNN/mCNN có hơn pointwise | ridge vs ΔPAP, gated nets, Degformer, interaction designs, W5, 9 họ pLM, pointwise/CNN/mCNN |
| RQ3 | **Transfer learning**: tiền huấn luyện bằng nhãn scanning hoặc nhãn peptide có giúp dự đoán saturation | scanning pre-training (giúp CNN one-hot), tile-score pre-training (không giúp) |
| RQ4 | Adaptation: LoRA có hơn frozen cùng điều kiện qua seed và strata, kèm chi phí | LoRA vs frozen B/D, 3 seed, strata, chi phí train, độ trễ phục vụ |
| RQ5 | Generalisation and reliability: ổn định qua nhóm protein, lỗi lớn ở đâu, hồi quy và hiệu chuẩn xác suất hành xử thế nào trên tập held-source | OOF theo nhóm, residual, hiệu chuẩn, transfer W5-D, refit trên T, kiểm similarity, Koren, replay ngân sách cố định |

## 2. Năm vấn đề của luồng logic hiện tại

| # | Vấn đề | Bằng chứng trong bản thảo |
| --- | --- | --- |
| 1 | **RQ5 quá tải**: gộp bốn kết quả khác loại (tổng quát hoá theo nhóm · cấu trúc lỗi · hiệu chuẩn xác suất · chuyển sang tập held-source) | RQ5 đang hút **5 trong 13** mục kết quả của Ch.4A; dòng RQ5 của `tab:question-assessment` nhồi bốn claim vào một ô |
| 2 | **Hai nghĩa của "transfer"** trong cùng một chương: RQ3 "transfer learning" (tiền huấn luyện chéo endpoint) và "transfer" của RQ5 (chấm trên tập T cùng phòng thí nghiệm) | §*Final Refit and Held-Source Transfer* vs RQ3; người đọc dễ hiểu kết quả refit là câu trả lời cho RQ3 |
| 3 | **Hai kết quả mạnh nhất bị chôn trong RQ5**: refit chấm T một lần, và replay ngân sách cố định (Precision@10, số hit thu thêm) | cả hai là kết quả mới nhất, đều nằm dưới nhãn "generalisation and reliability" — replay không phải reliability mà là *tính hữu dụng khi ra quyết định* |
| 4 | **Phần mềm không gắn vào khung câu hỏi**: Ch.4 Part B (kiểm thử, nghiệm thu) không trả lời RQ nào, nên đọc như một chương rời | Objectives có mục 5 về ứng dụng nhưng RQ không nhắc; không có câu nào nói rõ "ứng dụng là mục tiêu kỹ thuật, không phải câu hỏi nghiên cứu" |
| 5 | **Câu dẫn mang tính báo cáo tiến độ** (đã sửa trong đợt này): "They organise the present report; they are not presented as an independent preregistration" | đã đổi thành câu trỏ sang §Design Rationale; phần "cái gì định trước, cái gì khám phá" sẽ nằm ở Ch.3A |

**Không phải vấn đề:** thứ tự RQ1 → RQ4 hiện tại *là* một thang leo hợp lý theo mức can thiệp tăng dần —
thêm nhãn cùng endpoint → nhãn từ endpoint khác → biểu diễn/head giàu hơn → encoder học được — mỗi bước có
đối chứng ghép cặp. Đây đúng là điểm T1 được khen. Nên **giữ** thứ tự và nói rõ thang này trong Mở đầu.

---

## 3. Ba phương án

### Phương án A — giữ RQ1–RQ4, tách RQ5 làm hai, đổi tên RQ3 *(khuyến nghị)*

| RQ | Tên mới | Nội dung |
| --- | --- | --- |
| RQ1 | Training-label coverage | *(giữ nguyên)* |
| RQ2 | Sequence representation and head | *(giữ nguyên)* |
| RQ3 | **Cross-endpoint pre-training** *(đổi tên, bỏ chữ "transfer")* | tiền huấn luyện bằng nhãn scanning hoặc nhãn mức peptide có giúp dự đoán hiệu ứng saturation không, và thất bại trong điều kiện nào |
| RQ4 | Parameter-efficient adaptation and its cost | *(giữ nguyên, nêu rõ chi phí train + chi phí phục vụ)* |
| RQ5 | **Generalisation across protein groups and to a held-out source** | ổn định qua nhóm giữ lại, cấu trúc lỗi lớn, và hành vi trên tập held-source đã được khảo sát trước (gồm refit, kiểm similarity, đảo chiều ở strata gt5, khảo sát Koren) |
| RQ6 | **Calibration and decision utility** | sau hiệu chuẩn, xác suất đáng tin tới đâu; và dưới cùng một ngân sách lựa chọn, thứ hạng thu hồi được bao nhiêu mutation dương đã đo so với baseline khoá và chọn ngẫu nhiên |

- **Lợi:** không đổi số của RQ nào đang dùng (chỉ thêm RQ6); mỗi mục kết quả vẫn trỏ đúng một RQ, **không gộp
  kết quả nào**, nên không có nguy cơ mất claim; bỏ được va chạm nghĩa "transfer"; refit và replay mỗi thứ có
  một câu hỏi riêng.
- **Phải sửa:** bảng `tab:question-assessment` (thêm một dòng, chia dòng RQ5), Hình `fig:experiment-design`
  (ma trận câu hỏi × yếu tố, thêm một cột), đoạn dẫn Ch.4A, §Design Rationale của Ch.3A, một câu ở Mở đầu.
- Thêm một câu ở Mở đầu: thang can thiệp RQ1–RQ4, rồi RQ5/RQ6 hỏi giá trị của model ngoài dữ liệu đã chọn nó;
  và nói rõ ứng dụng là **Specific Objective 5**, nghiệm thu ở Ch.4 Part B, không phải một RQ (xử lý vấn đề 4).

### Phương án B — 5 câu hỏi, gộp RQ1+RQ3 thành "training signal"

| RQ | Nội dung |
| --- | --- |
| RQ1 | Training signal: thêm nhãn cùng endpoint (dải WT-PSI) và nhãn từ endpoint khác (scanning/peptide) — cái nào giúp |
| RQ2 | Representation and head |
| RQ3 | Adaptation and cost |
| RQ4 | Generalisation (nhóm + held-source + cấu trúc lỗi) |
| RQ5 | Calibration and decision utility |

- **Lợi:** trục sạch nhất (dữ liệu → mô hình → thích nghi → tổng quát hoá → dùng được), chỉ 5 câu hỏi.
- **Nhược:** gộp hai kết luận **trái chiều** (mở rộng dải nhãn thì giúp; tiền huấn luyện chéo endpoint phần lớn
  không) vào một câu hỏi; **đổi số toàn bộ** RQ2→RQ2, RQ4→RQ3, RQ5→RQ4/RQ5, nên mọi tham chiếu RQ trong
  Ch.3/Ch.4/phụ lục phải soát lại; rủi ro mất claim cao hơn A.

### Phương án C — không đổi câu hỏi, chỉ xếp lại Ch.4A theo RQ1–RQ5 hiện có

- **Lợi:** ít việc nhất, không ai phải duyệt lại câu hỏi.
- **Nhược:** giữ cả 5 vấn đề ở §2; §RQ5 sẽ thành một mục dài gấp 4 mục khác, đúng cái mà hội đồng dễ chất vấn.

---

## 4. Cấu trúc Ch.4A nếu chọn A

```text
4.3.1  Setup, ba tập đánh giá, chỉ số              (gộp Experimental Setup + Metrics + integrity)
4.3.2  RQ1  Độ phủ nhãn train
4.3.3  RQ2  Biểu diễn và head
4.3.4  RQ3  Tiền huấn luyện chéo endpoint
4.3.5  RQ4  Thích nghi và chi phí
4.3.6  RQ5  Tổng quát hoá: nhóm protein và tập held-source
4.3.7  RQ6  Hiệu chuẩn và tính hữu dụng khi ra quyết định
4.3.8  Bảng tổng hợp theo câu hỏi
4.3.9  Những gì kết quả không bao phủ
4.3.10 Thảo luận
4.3.11 Tái lập
```

Mỗi mục RQ mở bằng **một câu trả lời ngắn**, rồi hai đoạn "trên benchmark giới hạn" / "trên tập toàn dải PSI",
rồi giới hạn. Quy ước này xử lý rủi ro duy nhất của việc xếp theo câu hỏi: trong một mục sẽ có hai tập dữ liệu
khác nhau, nên mỗi đoạn phải nói rõ đang nói về tập nào (hiện tại thứ tự thời gian tự làm việc đó).

Nhãn `\label` giữ nguyên hết (`sec:res-fullpsi`, `sec:lora-results`, `sec:transfer-refit`,
`sec:res-prioritization`, …) nên tham chiếu từ Ch.1/Ch.3/phụ lục không đổi.

---

## 5. Kèm theo: bảng đổi tên mã thí nghiệm nội bộ (Q-12)

Cần cho RS-5 dù chọn phương án nào. Hiện trong thân bài còn 37 chỗ.

| Mã nội bộ | Thay bằng |
| --- | --- |
| G2 | the initial saturation benchmark |
| E2 | the interaction-design comparison |
| P0 | the coverage-extension experiment |
| P1 | the learning-curve experiment |
| P3 | the cross-endpoint pre-training test |
| R0–R3 | the reproduction and parity checks |
| R6 | the representation-and-head comparison |
| v3 / "full-PSI v3" | the full-PSI campaign |

Giữ nguyên: arm B/D/E, W/T, FR-/NFR-, tên model phục vụ `m3-ext4.0-platt-v1` (hiển thị trong model card).

---

## 6. Cần Trọng chọn

1. **Phương án A, B hay C** cho bộ câu hỏi nghiên cứu.
2. Có đồng ý câu "ứng dụng là Specific Objective 5, nghiệm thu ở Ch.4B, không phải một câu hỏi nghiên cứu" không.
3. Bảng đổi tên ở §5 có chỗ nào muốn đặt tên khác không.
