# Kịch bản ngắn gọn — bảo vệ CT553H (bám đúng thứ tự slide hiện tại trong `build_deck.py`)

Rút gọn từ ghi chú người nói đầy đủ đã nhúng trong `presentation/build_deck.py` (mỗi `d.notes(...)`) và `presentation/outline.md`. Đây là bản **đọc nhanh khi luyện tập**, không thay cho ghi chú đầy đủ (giữ số liệu, nguồn trích dẫn và giới hạn chi tiết trong PPTX). Thời lượng ước tính ghi trong `[...]`, tổng ≈ 19–20 phút kể cả demo.

---

**1. Bìa** `[0:20]`
Chào hội đồng, giới thiệu tên đề tài, bản thân và GVHD. Nói một câu: đề tài có hai phần — dự đoán tác động đột biến đơn lên PSI, và ứng dụng web phục vụ dự đoán đó.

**2. Tổng quan bài trình bày** `[0:15]`
Bốn phần: vấn đề/lý do → công trình trước và đề xuất → phương pháp huấn luyện (3 phần a/b/c) → kết quả, hai model mặc định, ứng dụng, demo, kết luận. Nói rõ slide chỉ tập trung phần huấn luyện; ứng dụng có một slide tổng quan rồi tự trình bày demo.

**3. Vấn đề** `[0:50]` — *bản dễ hiểu cho hội đồng không chuyên sinh học*
Mở bằng một ví dụ đời thường trước khi vào thuật ngữ: mỗi protein trong tế bào có một đoạn mã ngắn đóng vai trò như "nhãn hết hạn", báo cho tế bào biết khi nào cần phân hủy nó — đoạn mã đó gọi là degron. Chỉ cần đổi một "chữ" (một amino acid) trong đoạn mã này, "nhãn hết hạn" có thể bị hỏng theo hai chiều: protein bị phân hủy sớm hơn, hoặc không còn bị phân hủy đúng lúc — mà không thể đoán trước chiều nào chỉ bằng cách nhìn amino acid đổi là gì. Để đo mức ảnh hưởng, người ta gắn đoạn mã vào một "đèn báo" phát huỳnh quang trong tế bào (thử nghiệm GPS): đèn sáng yếu nghĩa là protein bị phân hủy nhanh, đèn sáng mạnh nghĩa là protein bền; mức sáng này được quy về một thang điểm PSI từ 1 (kém bền) đến 6 (bền). Việc cần làm trong đề tài: với mỗi thay đổi một amino acid, dự đoán điểm PSI thay đổi bao nhiêu so với bản gốc (ΔPSI) — tức dự đoán một con số, không phải phân loại tốt/xấu. Nói rõ ranh giới để hội đồng không hiểu quá tay: đề tài **không** nói protein nào trong cơ thể thật sẽ sống lâu hơn, **không** chỉ ra enzyme nào gây ra việc phân hủy, và **không** suy ra ý nghĩa bệnh lý/lâm sàng — chỉ dự đoán kết quả của một thử nghiệm đo trong phòng thí nghiệm.

**4. Vì sao cần dự đoán** `[0:40]` — *bản tổng quát, khớp hình tiếng Anh hiện dùng (`necessity-combinatorial.png`)*
Mở bằng lập luận TỔNG QUÁT trước, không nói ngay về bộ dữ liệu đang dùng: với MỘT đoạn 28 amino acid (nối tiếp ví dụ "nhãn hết hạn" ở slide trước), mỗi vị trí có 19 cách đổi khác amino acid gốc, nên chỉ riêng một đoạn đã có 28×19 = 532 trường hợp thay thế có thể xảy ra (bên trái hình). Nhân thêm với hàng nghìn protein khác trong tế bào, không gian các thay thế có thể là cực lớn — đây là đặc điểm chung của MỌI phép sàng lọc đột biến, không riêng bộ dữ liệu của đề tài này. Sau đó mới đưa bằng chứng cụ thể (khung nhỏ hơn bên phải hình): ngay cả bộ dữ liệu tốt nhất hiện có cho bài toán này cũng đo rất thưa — 235 peptide "bão hoà" đo gần đủ 532 trường hợp, 1.410 peptide "quét" chỉ đo đúng 1/19 cách đổi mỗi vị trí, phần còn lại chưa đo gì. Điểm cần nhấn khi chuyển từ trái sang phải: khoảng trống không nằm ở việc đo chưa kỹ một peptide, mà ở việc có quá ít peptide được đo đầy đủ — thí nghiệm không thể theo kịp quy mô tổ hợp. Câu hỏi nghiên cứu (dưới cùng hình): với một peptide chưa từng đo, thay đổi nào đáng thử trước?

**5. Công trình trước — còn thiếu gì, đề tài làm gì** `[1:15]`
Đọc 5 dòng theo vai trò: Zhang 2023 (nguồn nhãn) → Voutsinos 2026/PAP (mô hình dự đoán gần nhất) → Zheng 2024/MetaDegron (bài toán lân cận, dự đoán E3 không phải ΔPSI) → Degformer (kiến trúc gần nhất, checkpoint đã rò dữ liệu) → Bernett 2024 (rủi ro rò rỉ do chia fold sai → lý do chia theo nhóm protein). Còn thiếu: chưa có so sánh ghép cặp LoRA–đóng băng trên đúng điểm cuối này, với thiết kế đánh giá cụ thể (fold nhóm protein, đối chứng ghép cặp, test không bị đụng).

**6. Đề xuất — trước và sau** `[1:00]`
Bảng 4 dòng (nhãn, model, đánh giá, đầu ra): từ "chỉ WT PSI ≤ 4, ridge 180 đặc trưng, benchmark 91 peptide, điểm thô" sang "toàn dải nhãn, ESM-2 35M + LoRA (ridge W5 làm tham chiếu khoá), fold theo nhóm protein + nguồn giữ lại T chấm một lần, ΔPSI kèm xác suất hiệu chuẩn". Ba nguyên tắc: phủ dải nhãn, thích nghi có đối chứng, khoá bài kiểm tra trước khi chấm.

**7. Sơ đồ tổng — 3 phần huấn luyện** `[0:30]`
Một đường ray, 7 chặng, 3 phần: (a) dữ liệu công khai → PSI → ΔPSI → nhóm protein/fold; (b) phát triển lồng nhau trên W (seed × fold, 2 họ công thức, OOF); (c) huấn luyện cuối — khoá giao thức trước, refit toàn W, model cuối. T tách ra từ chặng 4, đi trên ray nét đứt, không bao giờ vào fit/chọn/hiệu chuẩn, chỉ chấm một lần ở cuối.

**8. Giai đoạn A — Dữ liệu** `[1:45]`
4 bước, ~25s/bước: (1) nhãn từ GPS Zhang 2023 (Mendeley v2, CC BY 4.0) + UniProt, có ghi phiên bản/hash; (2) PSI = trung bình trọng số 6 bin, ΔPSI từ WT cùng nửa nhân bản; (3) tách W (235 peptide) và T (1.410 peptide, không chồng nhóm protein đã ghi nhận nhưng đã khảo sát trước); (4) cụm MMseqs2 → 221 nhóm, 5 fold ngoài cố định cho mọi công thức.

**9. Giai đoạn B — Phát triển lồng nhau trên W** `[1:45]`
4 bước: (5) đầu vào là tile WT/mutant + 60 đặc trưng phụ, PSI đo chỉ làm nhãn không bao giờ làm đặc trưng; (6) công thức ghép cặp ridge / ESM-2 đóng băng / ESM-2 + LoRA, ở arm B (WT PSI ≤4) và arm D (toàn dải); (7) vòng trong chọn tham số/epoch bằng MSE trên fold chưa đụng; (8) 5 fold × 3 seed → OOF, bộ hiệu chuẩn 3 lớp, bootstrap theo nhóm. Lưu ý: ba seed chung một phân hoạch ngoài.

**10. Giai đoạn C — Huấn luyện cuối, khoá bài kiểm tra** `[1:45]`
4 bước: (9) khoá giao thức (công thức, đối chiếu, cách tính CI) trước khi có bất kỳ dự đoán nào trên T; (10) refit LoRA-D và frozen-D trên toàn W, 3 seed, bộ hiệu chuẩn chỉ fit trên OOF của W; (11) chấm T đúng một lần, hai đối chiếu đã ghi trước (so với frozen, so với ridge W5-D) — đây là post-hoc transfer vì T đã khảo sát trước; (12) replay cùng ngân sách, ghi model card.

**11. Kết quả 1 — Phủ dải nhãn + LoRA giảm sai số (trên W)** `[1:15]`
Hình (a) MAE 3-seed + từng seed, đóng băng vs LoRA, arm B/D; (b) hiệu LoRA−đóng băng với CI 98,75%, cả hai âm. Mốc "không hiệu ứng" MAE 0,4369; LoRA-D loại 16,5% sai số đó, frozen-D 10,7%, nhưng ở stratum WT PSI>5 không recipe nào thắng mốc. Phủ dải nhãn: ridge giảm MAE 0,4336→0,4078. LoRA thắng đóng băng ở cả hai arm (CI ghép cặp ủng hộ). Không đồng đều: LoRA-D không tốt hơn LoRA-B. Chi phí: LoRA 39,1s/tile CPU vs ridge 20,2ms. Đây là bằng chứng phát triển, chưa phải kiểm chứng độc lập.

**12. Kết quả 2 — Nguồn giữ lại T: thắng 2 đối chiếu, thua 1 stratum** `[1:30]`
Trên T (refit toàn W, chấm 1 lần): LoRA-D MAE 0,3470 < frozen 0,3875 < ridge W5-D 0,3991; hai đối chiếu ghi trước đều nghiêng về LoRA-D. **Kết quả âm giữ nguyên:** ở WT PSI>5, "không hiệu ứng" thắng LoRA-D 0,0152 (CI hoàn toàn trên 0), cơ chế chưa rõ; phép kiểm ghi trước loại trừ độ giống trình tự là nguyên nhân. Xác suất: Brier giảm nhưng ECE sự kiện dương tăng — chưa đủ kết luận. Nhấn: T đã khảo sát trước → post-hoc transfer, không độc lập.

**13. Kết quả 3 — Cùng ngân sách, nhiều hit hơn** `[1:00]`
Đường cong ngân sách (log trục): LoRA-D trên ridge W5-D ở mọi ngân sách trung gian, cả hai xa random. Cùng 2.350 lượt chọn: LoRA-D thu 1.260 đột biến ổn định đã đo, ridge 1.087, random kỳ vọng 230. Precision@10: 53,6% vs 46,3% vs 9,8%. Giới hạn nói ngay: hồi cứu trên cohort đã khảo sát nhiều lần, đếm lượt chọn không phải chi phí phòng thí nghiệm, chưa đo năng suất tiền cứu.

**14. Vì sao hai model mặc định** `[1:00]`
Đây là lựa chọn cấu hình dựa trên bằng chứng, không xếp hạng hai model, không đổi kết quả nghiên cứu. **Ridge hiệu chuẩn** = mặc định tích hợp/cấu hình công khai: nhanh (20,2ms/tile p95), có Platt calibration, có cổng miền riêng (AUROC 0,91). **LoRA-D** = mặc định bản cài local của tác giả: sai số thấp nhất ở cả W và T, refit cuối đủ 3 điều kiện serving (checkpoint xác định, bộ hiệu chuẩn có ghi, khớp suy luận). Vì sao LoRA-D chưa lên mặc định tích hợp: 39,1s/tile CPU (gấp ~1.938 lần), vượt mục tiêu 300ms hai bậc độ lớn; cổng miền/hiệu chuẩn của baseline chưa được kiểm cho model mới.

**15. Tổng quan ứng dụng — Degron Footprint** `[1:00]` *(+ demo 3:00, tự trình bày sau slide)*
4 nhóm chức năng: dự đoán/xếp hạng (28-mer hoặc tile protein, chạy job nền bền); cảnh báo/cổng miền hai tầng đứng trước điểm số, kèm chú giải ClinVar, so sánh với số đo nhập vào; không gian làm việc (project/history, analysis bất biến, export); hai model chọn/so sánh được. Hình kiến trúc bên phải (Docker Compose 1 máy: React/nginx, FastAPI, worker, PostgreSQL, ETL). Nói rõ: tool phần mềm trên benchmark development đã qua kiểm thử nghiệm thu local, không phải kiểm chứng sinh học. **Sau slide này chuyển sang demo trực tiếp ~3 phút** (xem `outline.md` §5 cho luồng/chuẩn bị sẵn).

**16. Kết luận** `[1:00]` *(giữ trên màn hình khi hỏi đáp)*
**Ủng hộ:** phủ nhãn quan trọng hơn số cụm protein; LoRA giảm sai số so với đối chứng đóng băng ở cả W và T; cùng ngân sách, xếp hạng thích nghi thu nhiều hit hơn; ứng dụng qua kiểm thử nghiệm thu local. **Không chứng minh:** kiểm chứng độc lập (T đã khảo sát trước), lợi ích tổng quát (thua ở stratum ổn định nhất), seed độc lập (chung 1 phân hoạch), lợi ích wet lab/protein nguyên chiếc/lâm sàng; cấu hình công khai chưa triển khai. **Bước tiếp:** đánh giá trên nhãn không tham gia thiết kế, thử tiền cứu, triển khai cấu hình công khai rồi đo. Trạng thái khoa học: `development_not_gate_closure`.

**17–18. Tài liệu tham khảo**
Không cần đọc; chỉ dùng khi hội đồng hỏi nguồn một khẳng định cụ thể — lật đến mục có số trích dẫn tương ứng.

**19. Cảm ơn**
Cảm ơn hội đồng và GVHD, sẵn sàng trả lời câu hỏi. Có thể quay lại slide 16 (kết luận) hoặc 11–13 (kết quả) nếu cần.

**20. Dự phòng — RQ2 (chỉ mở khi được hỏi)**
Chỉ mở khi hội đồng hỏi "sao không dùng pLM lớn hơn?" hoặc "so với PAP/Degformer?". Trái: 9 pLM đóng băng, MAE chỉ dao động trong khoảng rất hẹp (0,400–0,407), ESM-2 lớn hơn không tốt hơn. Phải: ridge thắng ΔPAP đóng băng; checkpoint Degformer công bố đạt AUROC cao nhưng phần lớn ô đã có trong tệp huấn luyện của nó (rò dữ liệu); huấn luyện lại kiến trúc đó trên fold của luận văn thì thua ridge.

---

## Câu hỏi dự kiến (trả lời ngắn, dùng khi hỏi đáp)

1. **Vì sao một số tile bị từ chối?** Cổng miền xếp tile ngoài miền theo PSI của sàng — hệ quả thiết kế của cổng, không phải lỗi.
2. **LoRA-D chậm thì phục vụ thế nào?** Cấu hình công khai dùng ridge hiệu chuẩn; LoRA-D là mặc định bản cài local. Hai lựa chọn phục vụ không xếp hạng hai model.
3. **Đã triển khai chưa?** Chưa; cấu hình công khai mới kiểm thử nghiệm thu trên máy local.
4. **Kết quả có độc lập không?** Không — T đã khảo sát ở công việc trước, đây là post-hoc transfer.
5. **Vì sao LoRA-D thua ở stratum WT PSI>5?** Cơ chế chưa xác định; đã loại trừ độ giống trình tự bằng phép kiểm ghi trước — đây là kết quả âm giữ nguyên, không được bỏ qua.
