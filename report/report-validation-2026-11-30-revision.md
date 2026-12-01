# Biên bản thực hiện kế hoạch chỉnh sửa 30/11/2026 (revision-plan)

Thực hiện [revision-plan-2026-11-30.md](revision-plan-2026-11-30.md). Đây là **kiểm hình thức**, không phải nghiệm
thu nghiên cứu; `development_not_gate_closure` giữ nguyên. Không sửa `system/`, `research/`, `presentation/`. Không
commit. Bản chụp trước khi sửa (để so): 186 trang, SHA-256 một mặt `bef1f3d0…ce13`.

## Kết quả kiểm tra cuối

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, **0 overfull** cả hai bản |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: **43 hình, 71 bảng** cả hai bản (trước: 42, 68) |
| `check_layout.py` | **0 chặn, 22 cảnh báo** khoảng trống (trước: 20), xem mục F-6 |
| `check_submission_text.py --pdf` | **0 chặn**, 59 cảnh báo, 93 ngoại lệ |
| `snapshot_report_state.py --compare` | **0 macro mất, 0 trích dẫn mất, 0 giá trị macro đổi**; thêm 102 macro; nhãn bỏ 4, thêm 2 |
| `??` hoặc tham chiếu chưa giải quyết trong PDF | 0 |
| Số trang | **188** cả hai bản (trước 186) |

SHA-256 một mặt `14e26f7ac8189c83ac09b30fdd6b15e454089161bb3e8b3fa425d8e1683d3f48`, hai mặt
`807ae9de092217ca0c6950d0da79f67f1f925c9f4c562b85eccfcb08e137e061`.

Số trang theo chương (một mặt): Ch.1 17 → 19; Ch.2 14 → 14; Ch.3 42 → 41; Ch.4 58 → 58; Kết luận 5; Phụ lục A 7;
Phụ lục B 11.

## Trạng thái từng mục

| Mục | Trạng thái | Ghi chú |
| --- | --- | --- |
| F-1 | Đã làm | Bảng *Design decisions* và *Data roles* sang `booktabs`; còn lưới ở bảng UC và glossary (theo chốt). Hàng giữa các dòng đổi `\addlinespace`, không kẻ ngang |
| F-2 | Đã làm | Hình model card và so sánh nay nằm ngay sau đoạn dẫn ở §3.6.5 (Hình 3.15–3.16), có `\FloatBarrier` trước §3.7 |
| F-3 | Đã làm, có giá | Sáu bảng UC-14…19 theo khuôn `usecasespec`, nội dung lấy từ bảng gộp cũ và SRS (UC-16 và UC-17 tách riêng). Ch.1 dài thêm **2 trang**. Đã thử bản bảng không ngắt trang (minipage): **+7 trang**, bỏ. Tiêu đề 1.2.7 và 1.2.18 từng đứng một mình cuối trang, sửa bằng `\needspace` tại đúng hai tiêu đề đó (không áp cho mọi UC vì `\needspace` đo sai sau longtable, làm Ch.1 dài thêm 4 trang). **Dễ vỡ**: nếu Mở đầu đổi độ dài (ví dụ thêm Related Work), phân trang Ch.1 dịch và có thể xuất hiện tiêu đề đơn độc khác, cần xem lại |
| F-4 | Một phần | Hình vốn đã rộng bằng khổ chữ. Rút chữ trong hộp *routers*, *inference*, *worker*, *browser*, *web* (hết chữ tràn khỏi hộp worker, hết ngắt từ "pre-dict"); chi tiết proxy chuyển vào chú thích. Cỡ chữ trong hộp vẫn `\scriptsize` |
| F-5 | Đã làm, phần lớn là báo nhầm | chktex W12 phần lớn (121 còn lại) là **dấu chấm hết câu theo sau lệnh hoặc dấu ngoặc** (`. \newline`, `. (a)`): TeX đã đặt khoảng cách câu đúng, thêm `\ ` sẽ làm sai. Sửa 16 chỗ viết tắt thật (`vs.`, `Pos.`) bằng `~` trong generator; W13: 20 chỗ trong văn xuôi thêm `\@`, 4 chỗ trong generator; chừa 4 tiêu đề "Part A:/B:" (tránh ảnh hưởng dấu trang PDF). Bảng sinh ra chỉ đổi khoảng trắng |
| F-6 | Chấp nhận | 22 cảnh báo (11 trang, hai bản): lời cảm ơn và cam đoan (tr. 5, 6), cuối mục lục, danh mục hình, danh mục bảng (tr. 16, 18, 21), cuối Ch.2 (tr. 63), Ch.3 (tr. 104), Kết luận (tr. 167), tài liệu tham khảo (tr. 170), Phụ lục A (tr. 176) và B (tr. 188). Đều là cuối phần hoặc trang biểu mẫu; không lấp. Mới so với trước: tr. 21 và tr. 104 |
| C-1 | **CHƯA LÀM** | Bộ lọc an toàn chặn đoạn viết lại Kết luận §1.1/§1.2 (giống lần 30/11f). Không viết lại để vượt bộ lọc. Trọng tự viết, hoặc giao cách khác |
| C-2 | **CHƯA LÀM** | Cả gắn 13 trích dẫn mới lẫn viết Related Work chưa làm. 13 mục `.bib` vẫn chưa được trích (danh mục tham khảo vẫn 24 mục) |
| C-3 | Đã làm | Mã `m3-ext4.0-platt-v1`, `esm2-35m-lora-d-aa4fc2b7` và cụm "recorded serving decision" bỏ khỏi văn xuôi (5 chỗ); macro `\nAppModelId`, `\nAppLoraId` vẫn định nghĩa trong generator nhưng không dùng. Mã còn trong ảnh chụp giao diện |
| C-4 | Đã làm | Phụ lục A dùng macro (39,1 s p95, trung vị 37,7 s); chú thích ảnh 03 nói số 40,8 s là ước lượng của giao diện trên máy chụp; §3.8 ghi rõ 39,1 s (máy phát triển, không giới hạn) và 46,1 s (giả lập 2 nhân) |
| C-5 | Đã làm | Năm dòng "Reported in" gộp vào câu *Limits* |
| C-6 | **Một phần** | Ch.3B giảm 8 297 → 7 995 từ (−3,6%) và 42 → 41 trang. **Không đạt mục tiêu 23 trang.** Cắt các đoạn lặp (Functional Overview, Technology Choices, PDM, Deployment, Accounts, Conceptual Data Model); không cắt thêm vì phần còn lại là thiết kế và kiểm thử cụ thể, cắt tiếp sẽ mất nội dung. Cần quyết định nếu vẫn muốn 23 trang (ví dụ bỏ hình hoặc bảng PDM) |
| C-7 | **Một phần** | Cô đọng RQ1 §4.3.1–4.3.3 và RQ2 §4.4.1–4.4.4 (câu văn gọn, gộp hai bảng g2 thành một, bỏ nửa (a) của bảng partb). Bỏ Hình *threshold* (số đã có ở bảng partc). Thêm hai hình forest (`fig:forest-rq1`, `fig:forest-rq23`) thay `tab:v3-comparisons`; hình ghi sẵn ước lượng và khoảng. RQ3 không có hình riêng (một đối chiếu, đã nằm trong hình RQ2–RQ3); RQ4–RQ6 đã có hình tổng hợp. **Ch.4 vẫn 58 trang**: hai hình forest bù phần cô đọng |
| C-8 | Đã làm | `tab:local-acceptance` bỏ; `tab:app-trace` thêm cột *Dedicated suites* và một hàng cho NF/DEP/SEC/PUB. Lưu ý: hai bảng bổ sung nhau hơn là trùng; cột "Expected evidence" của bảng cũ không còn |
| C-9 | Đã làm | Tách 13 câu dài hơn 45 từ trong Ch.4B (bộ đếm của tôi tìm 13, kế hoạch ghi 20 theo cách đếm khác); không đổi nội dung |
| C-10 | Một phần lớn | 102 macro mới trong `prose-numbers.tex` do `build_prose_numbers.py` sinh, đọc từ tệp kết quả; script **dừng nếu chuỗi in ra khác chuỗi từng gõ tay**, nên chữ trong PDF không đổi (so sánh PDF: chỉ các số trong bảng/hình bị thay). Còn gõ tay: số hiệu năng ở Ch.3B (290 ms, 324 → 54 ms), hằng số thiết kế và phiên bản môi trường ở Ch.4A |
| C-11 | Chấp nhận | Phụ lục B vẫn 11 trang: bảng 88 cấu hình giữ đủ theo yêu cầu từ 06/11 |

## Nhãn bị bỏ

| Nhãn | Lý do |
| --- | --- |
| `fig:threshold` | C-7: số đã có ở `tab:partc` |
| `tab:v3-comparisons` | C-7: thay bằng `fig:forest-rq1` (ba dòng ridge/hạng ESM) và `fig:forest-rq23` (CNN, quét nhãn) |
| `tab:local-acceptance` | C-8: gộp vào `tab:app-trace` |
| `tab:uc-public` | F-3: thay bằng sáu bảng `tab:uc-register`, `-account`, `-admin`, `-quota`, `-share`, `-guest` |

Tệp `tab-*.tex` và generator của các bảng bỏ vẫn giữ. Số bị thay bằng hình nay chỉ còn ở dạng làm tròn bốn chữ số
trong hình (ví dụ ΔMAE −0,02577 → −0,0258); giá trị đầy đủ ở tệp kết quả.

## Thay đổi ngoài nội dung luận văn

`template/commands.tex` không đổi so với bản đầu (đã thử bản minipage rồi khôi phục). Generator mới:
`assets/ch4/build_forest_assets.py`, `assets/ch4/build_prose_numbers.py`; sửa `build_ch4_assets.py`,
`build_transfer_assets.py` (khoảng trắng), `build_app_assets.py` (cột bảng truy vết). `main.tex` thêm một dòng
`\input{assets/ch4/prose-numbers}`. Chạy generator bằng `.venv/bin/python` ở gốc repo (có matplotlib).

## Chưa làm / cần Trọng

1. C-1 Kết luận §1.1/§1.2.
2. C-2 trích dẫn 13 mục và Related Work.
3. C-6: Ch.3B còn 41 trang, mục tiêu 23 trang chưa đạt.
4. Bước rà độc lập theo vai (P6, bốn agent) chưa chạy.
5. F-3: kiểm lại phân trang Ch.1 sau khi Mở đầu đổi.
