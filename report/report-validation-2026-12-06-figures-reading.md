# Biên bản 06/12/2026 (đợt 4): vẽ lại sáu hình và đọc tuần tự Mở đầu, Ch.1, Ch.2

Kiểm hình thức, **không** phải nghiệm thu nghiên cứu; `development_not_gate_closure` giữ nguyên. Không sửa `system/`, `data/`, `presentation/`, `reportTemplate/`, `research/`. Không commit. Nguồn hình nằm trong `report/assets/figures/`; xem từng hình bằng `scripts/preview_figure.py` rồi trong PDF dựng.

## Hình

| Hình | Tệp nguồn | Thay đổi |
| --- | --- | --- |
| 2.6 (pLM và đặc trưng đột biến) | `plm-embedding.tex` | Kéo dài theo chiều dọc: mỗi mũi tên xuống ≥ 0,7 cm (tám mũi tên residue→encoder, encoder→"predict", tile→ESM-2, Δ→site row→aux); tiêu đề đưa lên, chú thích hạ xuống; sửa "Pretraining" → "Pre-training" |
| 2.7 (đầu CNN) | `conv-heads.tex` | Thu hẹp khoảng giữa khối (a) và (b) (khối (b) dịch trái ≈ 0,5 cm, bus ngắn lại), nhờ đó khối (c) rộng thêm ≈ 0,5 cm: ba mũi tên sang phải (pool→dropout, aux→dropout, dropout→ΔPSI) dài hơn |
| 3.3 (chọn và đánh giá theo nhóm) | `nested-evaluation.tex` | Giãn dọc: khoảng giữa các ô từ ≈ 0,3 lên ≥ 0,7 cm ở cả hai cột; hạ cột T xuống tương ứng |
| 3.4 (kiến trúc LoRA-D) | `lora-d-architecture.tex` | Tách ô head khỏi pool và $s_k$ (mũi tên ≈ 0,3 → 0,6 cm); nới khoảng giữa ô trung bình seed, ô hiệu chuẩn và đầu ra (mũi tên xuống ≈ 0,3 → 0,9 cm); khung rộng vẫn vừa 15,5 cm |
| 3.5 (thành phần ứng dụng) | `app-architecture.tex` | **Vẽ lại**: hàng dịch vụ ở trên (browser, web, api, db), worker dưới api, ba volume gom trong một nhóm, ETL ở cột trái; mọi mũi tên ≥ 1 cm, không còn chồng chéo; chiều cao tăng từ ≈ 9,6 lên ≈ 12 cm, vẫn là một float hình, không chèn giữa đoạn văn; giữ logo và nội dung (cùng các dịch vụ, volume, nhãn) |
| 2.8 (thích nghi encoder, LoRA) — bổ sung sau yêu cầu | `adaptation-lora.tex` | Khoảng giữa khối (a), (b), (c) tăng 2,85 → 3,1 cm; mỗi cột giãn dọc (mũi tên xuống ≥ 0,7 cm); khối (d) giãn: $A\to B$ dài 0,3 → 0,7 cm, đầu ra $+\to h$ dài 0,5 → 1,0 cm, $x$ và $W$ tách xa hơn |
| 3.19 (hai cấu hình triển khai) | `app-deployment.tex` | Giãn dọc khối (b) (và (a) cho cân): mũi tên API–PostgreSQL, web–API, Caddy–web dài ra; dời nhãn "one small server" và "only ports…" để không chồng lên nhau; chiều cao +≈ 2 cm |

Kiểm: `preview_figure.py` không còn Overfull; trong bản dựng đã xem các trang 2.6, 2.7, 3.3, 3.4, 3.5, 3.19 (một mặt). Trang chứa Hình 3.5 còn khoảng trống ≈ 22% dưới chú thích (dưới ngưỡng một phần ba).

## Đọc tuần tự

Đọc liền một lượt **toàn bộ Mở đầu và Chương 2 (từ đầu đến hết)** và phần lời của **Chương 1** (mở đầu mục, phạm vi, bảng truy cập, yêu cầu phi chức năng, ràng buộc). Các bảng đặc tả use case (UC-01…19) chỉ quét tìm giọng tiến độ và từ cấm, **chưa đọc từng ô**.

| Nhóm | Thay đổi | Lý do |
| --- | --- | --- |
| Trùng lặp | Hai chế độ cấu hình (accounts / một người dùng) chỉ định nghĩa ở Ch.1 §1.1 (thêm nhãn `sec:problem-modes`); Mở đầu (phạm vi) và Ch.1 §ràng buộc triển khai dẫn tới đó. Đoạn pLM ở Ch.2 dẫn tới §Related Work thay vì nhắc lại bốn trích dẫn | Giữ phát biểu đầy đủ một chỗ |
| Giọng tiến độ | Mở đầu: "The first software release targets… later additions add…" viết lại thành mô tả phạm vi; "current sequence-only model" → "sequence-only model". Ch.1: "recorded local computer" → "local computer used for acceptance"; "as recorded" bỏ. Ch.2: "current model/design" bỏ "current"; "historical cov80/cov50" → "cov80 and cov50"; "earlier restricted benchmark" → "restricted benchmark" | Quy ước văn phong |
| Lặp ý | Ch.1 §1.1 gộp câu "motivation… supported in the introduction; this project has not measured…" thành một câu giữ nguyên giới hạn | Trùng Mở đầu §1.1.2 |
| Chính tả/mã | "Pretraining" → "Pre-training" (Ch.2 và nhãn hình); chú thích hình đường ubiquitin–proteasome "not an observed CT553H mechanism" → "not a mechanism observed in this work" (bỏ mã học phần, Q-12); sửa câu "contains/contain" ở §4.9.4 từ đợt trước | Nhất quán |
| Giữ nguyên | Các câu giới hạn, số liệu, nhãn, thứ tự mục; đoạn "Four things are explicitly not claimed" | Q-2 |

## Kiểm cuối

`make all`/`check` PASS, **209 trang** cả hai bản (không đổi so với đợt trước), `check_float_references` PASS (53 hình, 75 bảng), `check_layout` 0 chặn/16 cảnh báo, `check_submission_text --pdf` 0 chặn/44 cảnh báo/97 ngoại lệ (giảm từ 56), 0 tiêu đề đơn độc cuối trang ở cả hai bản, Abstract/Tóm tắt vẫn một trang (22, 23), các câu giới hạn bắt buộc còn trong PDF.

SHA-256 một mặt `0081119bc892e281c45834785c54fa2063f160eeea0540895ecde1523c792f0a`, hai mặt `f3d6a821503630273c104d2c5546b2304927b5cad5a8202ffb215e4ae1066084` (sau khi sửa Hình 2.8; hash trước đó `84b46ea3…`/`852d0e70…`).

## Cần Trọng xem

1. Hình 3.5 nay cao hơn (≈ 12 cm); nội dung giữ nguyên nhưng bố cục khác hẳn bản cũ. Nếu muốn kiểu cũ hẹp hơn thì cần thương lượng giữa độ rõ mũi tên và chiều cao.
2. Hình 3.4: mũi tên pool→head và head→$s_k$ dài ≈ 0,6 cm (giới hạn do khung 15,5 cm); nếu muốn dài hơn nữa cần bỏ ô note dưới hình hoặc xoay bố cục thành hai hàng.
3. Bảng đặc tả use case Ch.1 chưa đọc từng ô (xem trên).
4. Vẫn còn các cụm "not independent validation" lặp ở Ch.1/Ch.3/Ch.4 vì Q-2 ưu tiên giữ cạnh claim.
