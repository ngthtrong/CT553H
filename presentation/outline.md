# Dàn ý slide bảo vệ CT553H và luồng demo (bản 2, 06/12/2026)

Slide bảo vệ luận văn *Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application* (Nguyễn Thanh Trọng, GVHD TS. Hồ Quang Thái).

- Tệp: `presentation/degron-footprint-defence.pptx` (17 trang, template CTU, font K2D), bản render kiểm tra `degron-footprint-defence.pdf` (LibreOffice). Dựng bằng `presentation/build_deck.py`; sửa nội dung thì sửa script rồi dựng lại.
- Số liệu trên slide đọc từ macro của luận văn (`report/assets/ch4/*.tex`), không gõ tay.
- Slide tiếng Anh, ghi chú người nói tiếng Việt kèm thời lượng và vị trí nguồn.
- **Slide chỉ trình bày quá trình huấn luyện** và hai kết quả cần thiết cho phần mềm (hai model mặc định, kiểm thử). Chi tiết ứng dụng nằm trong quyển báo cáo.

## 1. Khung đã chỉnh (so với khung gốc)

| Khung gốc | Đã chỉnh |
| --- | --- |
| Proposal: phương pháp, idea | Proposal nói **cái gì và vì sao**, theo kiểu **trước → sau** (công thức cơ sở và công thức đề xuất) kèm 3 nguyên tắc; không liệt kê RQ1–RQ6, không nói mục tiêu ứng dụng web |
| Methodology: flowchart rồi từng bước | Flowchart **12 bước** trong 3 giai đoạn, vẽ bằng Figma; ba slide chi tiết, mỗi slide một giai đoạn (4 bước, ~25 giây mỗi bước) |
| Result: show kết quả → phân tích | Ba kết quả nghiên cứu (kết quả → cách đọc → giới hạn), thêm slide **lý do hai model mặc định** và slide **kết quả phần mềm** |
| Kết luận, rồi Demo | **Demo trước Kết luận**; slide Kết luận ở lại màn hình khi hỏi đáp (không có slide "Cảm ơn" riêng) |

## 2. Dàn ý chốt và thời lượng (≈ 19:30)

| # | Phần | Slide | Phút |
| --- | --- | --- | --- |
| 1 | Bìa | Tên đề tài, tác giả, GVHD, 15/12/2026 | 0:15 |
| 2 | Tổng quan | Bốn phần của bài | 0:15 |
| 3 | Vấn đề | Degron, đột biến đơn, ΔPSI; phạm vi (không dự đoán E3, half-life, lâm sàng) | 0:50 |
| 4 | Lý do tồn tại | Ba ma trận hiệu ứng: 235 peptide đo kín, 1.410 peptide một thay thế mỗi vị trí, còn lại trống; dưới là câu hỏi nghiên cứu | 0:40 |
| 5 | Công trình trước | Năm nghiên cứu, mỗi dòng một vai trò: nguồn nhãn, mô hình gần nhất, bài toán lân cận, kiến trúc gần nhất, rủi ro đánh giá → còn thiếu gì → đề tài làm gì | 1:15 |
| 6 | Proposal | Trước → sau (nhãn, mô hình, đánh giá, đầu ra) và 3 nguyên tắc: phủ dải nhãn, thích nghi có đối chứng, khoá bài kiểm tra | 1:00 |
| 7 | Flowchart | 12 bước, 3 giai đoạn, viền đứt = bước liên quan nguồn giữ lại T | 0:30 |
| 8 | Vùng A (bước 1–4) | Sơ đồ ngang: GPS assay → số đếm → PSI → nhãn ΔPSI → nhóm protein và fold → T và W | 1:45 |
| 9 | Vùng B (bước 5–8) | Sơ đồ ngang: đầu vào; vòng lặp seed × fold; điều kiện huấn luyện theo arm; hai họ công thức; refit; OOF | 1:45 |
| 10 | Vùng C (bước 9–12) | Sơ đồ ngang: khoá giao thức; refit trên toàn W; seed ensemble; bộ hiệu chuẩn; model cuối; chấm T một lần | 1:45 |
| 11 | Kết quả 1 | Giảm sai số khi phủ toàn dải nhãn và khi dùng LoRA (biểu đồ MAE) | 1:15 |
| 12 | Kết quả 2 | Nguồn giữ lại T: thắng cả hai đối chiếu, thua ở stratum WT PSI > 5 (kết quả âm), post-hoc transfer | 1:30 |
| 13 | Kết quả 3 | Cùng ngân sách 2.350 lượt chọn: Precision@10 và số hit; giới hạn hồi cứu | 1:00 |
| 14 | Hai model mặc định | Ridge hiệu chuẩn và LoRA-D: vai trò, bằng chứng, hiệu chuẩn và parity, chi phí, chính sách miền | 1:00 |
| 15 | Tổng quan ứng dụng | Bốn nhóm chức năng và hình kiến trúc của luận văn; luồng demo do Trọng tự trình bày sau slide này, không nằm trên slide | 1:00 (+ demo 3:00 tự trình bày) |
| 16 | Kết luận | Ủng hộ / không chứng minh / bước tiếp theo; ở lại khi hỏi đáp | 1:00 |

Nếu buổi bảo vệ ngắn hơn 20 phút: bỏ slide 2 (≈ 0:15), rút slide 8–10 xuống 1:15 mỗi slide.

## 3. Flowchart 12 bước (slide 7) và ba slide chi tiết

Vẽ trong Figma (file `gxC1ZbIyZeAQnUre0Mxywc`, node `1:2`: <https://www.figma.com/design/gxC1ZbIyZeAQnUre0Mxywc>), xuất PNG 2400 × 1100 tại `presentation/assets/slides/training-process-12-steps.png`. Phông K2D như slide. Gói Figma của bạn là Starter, số lần gọi MCP có hạn: sửa nhỏ nên làm tay trong Figma.

| Giai đoạn | Bước |
| --- | --- |
| 1 · Dữ liệu | 1 Nguồn công khai ghim phiên bản · 2 Số đếm → PSI sáu bin → ΔPSI · 3 Tách W (235 peptide) và T (1.410) · 4 Nhóm protein MMseqs2 (221), 5 fold ngoài |
| 2 · Phát triển lồng nhau trên W | 5 Đầu vào: cặp tile, ngữ cảnh ±5, 60 giá trị phụ · 6 Công thức: ridge, ESM-2 đóng băng, LoRA; arm B và D · 7 Vòng trong chọn tham số và epoch · 8 OOF (5 fold × 3 seed), hiệu chuẩn, bootstrap |
| 3 · Huấn luyện cuối, khoá bài kiểm tra | 9 Khoá giao thức trước mọi dự đoán trên T · 10 Refit trên toàn W (3 seed), hiệu chuẩn bằng OOF · 11 Chấm T một lần, hai đối chiếu đã ghi trước · 12 Replay cùng ngân sách, model card |

## 4. Lý do hai model mặc định (slide 14)

Nội dung lấy từ luận văn (Ch.4, đoạn *Why the better model is still not the served model*; Kết luận). Trên slide gọi là "calibrated ridge" và "LoRA-D":

- **Ridge hiệu chuẩn** là mặc định tích hợp của registry và là model của cấu hình công khai vì: 20,2 ms mỗi tile (p95), chạy được trên máy chủ nhỏ, có bộ hiệu chuẩn Platt (Brier 0,1272 → 0,0925 trên benchmark hạn chế) và cổng miền được xây và đánh giá riêng cho nó (AUROC 0,9111 theo PSI sàng).
- **LoRA-D** là mặc định trên bản cài local của tác giả vì sai số thấp hơn cả đối chứng đóng băng lẫn ridge ở phát triển (0,3650) và trên T (0,3470), và bản refit cuối đủ ba điều kiện của model phục vụ: checkpoint xác định, bộ hiệu chuẩn có quần thể fit được ghi, khớp suy luận (9 ca parity đạt, chênh lệch tối đa 3,0e-06).
- **Vì sao LoRA-D chưa thành mặc định tích hợp:** 39,1 s mỗi tile trên CPU (gấp 1.938 lần), vượt mục tiêu 300 ms hai bậc độ lớn; cổng miền và hiệu chuẩn của baseline không được mặc nhiên coi là đúng cho model mới.
- Câu chốt trên slide: đây là lựa chọn cấu hình dựa trên bằng chứng đó, không xếp hạng hai model và không đổi kết quả nghiên cứu nào.

Cần Trọng kiểm: "calibrated ridge" ở đây là ridge của benchmark hạn chế (model `m3-ext4.0-platt-v1`), không phải ridge W5-D dùng ở các slide kết quả. Slide 14 giữ hai thứ tách bạch (cột ridge dùng số hiệu chuẩn của benchmark hạn chế, cột LoRA-D so với ridge W5-D); đừng nói chúng là cùng một model.

## 5. Luồng demo (một slide, ~3 phút)

`system/app/DEMO.md` cần cập nhật trước khi dùng, vì nó vẫn yêu cầu `DF_EMBEDDED_WORKER=1 make dev-api` + `npm run dev` và dùng tên "cổng R3"; stack hiện hành là Docker ở chế độ `accounts` (cần đăng nhập), luận văn gọi là *two-tier domain gate*. Số đo trong DEMO.md (p95 ≈ 10 ms mỗi tile) là của ridge; LoRA-D mất 39,1 s mỗi tile trên CPU nên **không chạy job protein nguyên chiếc bằng LoRA-D trên sân khấu**.

| Thời điểm | Thao tác | Câu nói chính |
| --- | --- | --- |
| 0:00 | Nói ngay: "đây là công cụ phần mềm trên benchmark development, không phải kiểm chứng sinh học" | Giữ đúng giới hạn |
| 0:10–0:50 | Mở `A6NMZ7`, chọn tile 28 | Mỗi ô của bản đồ tile có nhãn miền (đo / dự đoán / borderline), không chỉ màu |
| 0:50–1:40 | Màn kết quả: banner miền → cảnh báo → nhãn bằng chứng → ma trận hiệu ứng 28 × 19 → footprint | Cảnh báo đứng **trước** điểm số; tile này nằm trong tập huấn luyện nên điểm không phải ước lượng ngoài mẫu |
| 1:40–2:20 | "Save to project", mở analysis đã lưu | Snapshot giữ model, cổng và chú giải của ngày lưu, không tính lại |
| 2:20–3:00 | Từ History mở job protein PTEN **đã chạy sẵn** bằng ridge hiệu chuẩn; nếu còn thời gian, trang Model & evidence | Job bền, chạy tiếp được sau khi tắt máy; giới hạn bằng chứng nằm cạnh mỗi số |

Chuẩn bị sẵn trước ngày bảo vệ (kiểm lại sáng hôm đó):

1. Stack chạy healthy; đăng nhập sẵn nếu ở chế độ `accounts`, hoặc `make docker-up-local` nếu muốn không đăng nhập. Chọn một cách và tập đúng cách đó.
2. Một project có analysis `A6NMZ7` tile 28 đã lưu bằng LoRA-D (mở nhanh, không chấm lại).
3. Job protein PTEN đã hoàn tất bằng ridge hiệu chuẩn, hiện trong History (trạng thái `partial` vì cổng từ chối hai tile ngoài miền theo DEMO.md: kiểm lại trên bản chạy thật).
4. Cửa sổ trình duyệt 1440 × 900, theme sáng, không tab thừa.
5. Dự phòng: slide 16 mang ảnh màn hình (banner miền và ma trận hiệu ứng); thêm bộ ảnh `system/app/docs/screenshots/light/`. Không có clip dự phòng (đã bỏ theo yêu cầu 17/11).

Câu hỏi hay gặp (ghi trong ghi chú slide 17): vì sao có tile bị từ chối; LoRA-D chậm thì phục vụ thế nào; đã triển khai chưa (chưa); kết quả có độc lập không (không: T đã khảo sát trước, post-hoc transfer).

## 6. Việc cần Trọng quyết hoặc kiểm

- Duyệt dàn ý này (plan.md mục 4.3 vẫn đang chờ duyệt) và xác nhận thời lượng thật của buổi bảo vệ (giả định ~20 phút kể cả demo).
- Mục 4 ở trên: kiểm cách phân biệt ridge hiệu chuẩn của benchmark hạn chế với ridge W5-D.
- Slide 6 gọi baseline là "ridge trên 180 đặc trưng, WT PSI ≤ 4, benchmark hạn chế 91 peptide" theo `report/thesis-terms.md`; hình cũ trong luận văn (Fig 4.1) ghi 91 peptide ở WT PSI ≤ 3,0. Hai chỗ lệch nhau; slide theo bảng thuật ngữ.
- Slide 16 dùng ảnh cắt từ `report/assets/screenshots/05d-result-matrix-full.png` (chụp 06/12). Phiên build `report/` đang chụp lại ảnh; nếu đổi thì chạy lại `build_deck.py`. Bản cắt không lấy ô chọn model còn nhãn cũ `m3-ext4.0-platt-v1`.
- Máy trình chiếu phải cài font **K2D** (`presentation/assets/fonts/k2d/`), nếu không chữ có thể tràn khung. Chân trang của template dùng Readex Pro (đúng thiết kế CTU, giữ nguyên).
- Đã kiểm bằng LibreOffice (17 trang); chưa mở thử bằng PowerPoint thật. Mở một lần ở máy bảo vệ trước ngày 15/12, kiểm biểu đồ, ảnh và ghi chú người nói.
- Còn hai chỗ chữ vừa khít khung (slide 12 và 13) trong phép đo của script; bản render không tràn.

## 7. Hình quy trình huấn luyện vẽ lại bằng diagram-design (06/12/2026)

Vẽ lại hình tham chiếu `tmp/Fig - degron training pipeline.jpg` (ba vùng a, b, c; giữ nguyên toàn bộ ô, dòng chữ và mũi tên) bằng skill `diagram-design`, mức chi tiết *faithful*:

- Nguồn: `presentation/build_training_pipeline.py` (sinh HTML/SVG; chạy bằng `.venv/bin/python -I`).
- Đầu ra: `presentation/assets/slides/training-pipeline.{html,svg,png}`; PNG 3728 × 2186 (scale 2 của khung 1864 × 1092).
- Kiểm: `self_check.py` và `verify_geometry.py` của skill đều 0 lỗi; đã xem ảnh render.
- Phông Geist / Geist Mono / Instrument Serif (bản mặc định của skill, tải từ Google Fonts khi render).
- Chưa đưa nguyên hình vào deck: ở cỡ cả slide, chữ dòng phụ (12 px trên khung 1864 px) chỉ còn khoảng 4,5 pt. Dùng làm hình tổng thể hoặc để in; cho slide chiếu dùng ba sơ đồ theo vùng ở §8.

## 8. Ba sơ đồ ngang theo vùng A, B, C (slide 8–10)

Cùng nội dung với hình tổng thể nhưng chi tiết hơn và bố trí từ trái sang phải để mỗi vùng vừa một slide. Skill `diagram-design`, mức chi tiết *faithful*, bậc chữ trình chiếu (tên 16 px, dòng phụ 12 px).

| Vùng | Tệp | Khung | Thêm so với hình tổng thể |
| --- | --- | --- | --- |
| A · Thu thập và xử lý dữ liệu | `presentation/assets/slides/training-a-data.{html,svg,png}` | 1000 × 512 | sáu bin sắp xếp, PSI là trung bình theo trọng số bin, không loại peptide theo WT PSI, tối đa 28 × 19 = 532 ô mỗi peptide, định nghĩa sự kiện ΔPSI ≥ 1 và ≤ −1, nhóm gồm cov80, cov50 và hợp trình tự trùng, T gồm R/A/S và đã khảo sát trước |
| B · Phát triển lồng nhau | `training-b-nested.{html,svg,png}` | 1240 × 576 | 36 công thức mỗi seed và fold, weight decay 0,01, clip 1, mũi tên ra vùng C (cài đặt đã chọn và OOF của W) |
| C · Huấn luyện cuối | `training-c-final.{html,svg,png}` | 1000 × 568 | hash của kế hoạch, thời điểm chọn arm D, phiên bản nền ESM-2, hạng và hệ số LoRA, kiểm tra parity và số checkpoint, quần thể fit của bộ hiệu chuẩn, hai đối chiếu đã ghi trước |

- Nguồn: `presentation/build_training_zones.py` (chạy bằng `.venv/bin/python -I`); số liệu đọc từ macro của luận văn qua bộ nạp của `build_deck.py`.
- Kiểm: `self_check.py` và `verify_geometry.py` của skill 0 lỗi cho cả ba; đã xem ảnh render và ảnh slide.
- Slide 8–10 trong deck đã dùng ba PNG này (`build_deck.py`, hàm `diagram_slide`); ghi chú người nói giữ nguyên.
- Cỡ chữ thực trên slide: dòng phụ khoảng 9 pt (vùng A), 8 pt (vùng B và C); tên ô 11–12 pt. Nhỏ hơn mức thường dùng cho slide; vùng B dày nhất. Nếu cần chữ to hơn thì phải bớt dòng hoặc tách vùng B thành hai slide.
- Các mục kiểm tra về khác biệt so với ảnh gốc ở §7 vẫn đúng (màu theo bảng của skill, mũi tên chẻ nhánh thành các mũi tên thẳng riêng).

## 9. Bản minh họa của ba sơ đồ A, B, C (slide 8–10 hiện dùng bản này)

Vẽ lại ba sơ đồ theo kiểu *process có minh họa*: mỗi giai đoạn có một hình dựng từ dữ liệu thật và log huấn luyện (khối đẳng cự, heat map, histogram, đường cong, biểu tượng), không chỉ khối chữ. Skill `diagram-design`, mức *faithful*; ba sơ đồ dạng khối chữ ở §8 vẫn còn trong thư mục nhưng deck không dùng nữa.

| Vùng | Tệp (trong `presentation/assets/slides/`) | Khung | Hình minh họa và nguồn |
| --- | --- | --- | --- |
| A | `training-a-illustrated.{html,svg,png}` | 1088 × 572 | số đếm đọc theo sáu bin của ô A6NMZ7 L5D (bảng `observations`); phân bố số đọc mỗi ô (122.412 ô); heat map ΔPSI 28 × 20 của peptide A6NMZ7_COL6A6_28 (bảng `saturation-cells`); histogram PSI(WT) của 235 peptide theo bốn tầng 91 / 85 / 36 / 23 và năm fold 47 peptide; khối xếp lớp cho W (122.412 ô) và T (39.234 ô) |
| B | `training-b-illustrated.{html,svg,png}` | 1240 × 564 | lưới 3 seed × 5 fold; thanh chia 122.412 ô của lượt seed 17, fold 1 (huấn luyện trong 79.050, validation 18.443, test 24.919) và số ô huấn luyện theo arm (D 79.050, B 60.364); chồng 12 lớp ESM-2 35M với chấm adapter LoRA, hai tensor 28 × 480, phép trừ Δ, dải 1020 giá trị, head 1020 → 64 → 1; 249.729 trọng số học được trên 33.763.171 (0,74%); đường validation MSE theo epoch và vệt loss từng batch của chính lượt đó (log `tune-lora-D-17-0`, `tune-frozen-D-17-0`) |
| C | `training-c-illustrated.{html,svg,png}` | 1296 × 660 | hash kế hoạch khoá (campaign `aa4fc2b7…`); ba vệt loss của refit LoRA-D (log `refit-lora-D-17/29/43`); ba checkpoint 0,97 MiB và hash đầu; tỉ lệ ba lớp nhãn trên W (1.577 / 108.782 / 12.053); thẻ model (revision nền, hash bộ hiệu chuẩn, parity đạt); khối T nét đứt với hai đối chiếu |

- Dữ liệu: `presentation/build_training_figdata.py` (chỉ đọc; ghi `training-figure-data.json`), hình: `presentation/build_training_illustrated.py`.
- Chi tiết lấy trực tiếp từ nguồn và log, không có trong hình tổng thể: số lô mỗi epoch (9.882), thời gian mỗi epoch (LoRA khoảng 9 phút, frozen khoảng 4 phút, refit LoRA khoảng 12,8 phút trên một RTX 5060 Laptop GPU), bốn tầng PSI(WT), cấu hình ESM-2 35M (12 lớp, hidden 480, 20 head), vị trí LoRA ở query và value, số tham số, kích thước checkpoint, kết quả parity khi nạp lại checkpoint (32 hàng mỗi seed, lệch 0,0).
- Số tham số học được (184.320 LoRA và 65.409 head) tính từ kiến trúc trong `finetune.py` và khớp kích thước checkpoint 1.016.583 byte; tổng trọng số encoder đọc từ tiêu đề safetensors, không nạp mô hình.
- Log chỉ ghi loss huấn luyện mỗi khoảng 370 lô nên vệt loss rất nhiễu; MSE validation theo epoch trong hình là của một lượt (seed 17, fold 1), epoch chọn theo trung vị trên 60 lượt là 2 (LoRA) và 1 (frozen) như ở luận văn.
- Cỡ chữ dòng phụ thực trên slide: khoảng 9 pt (A), 8 pt (B), 7,6 pt (C); tên ô khoảng 10–12 pt. Nhỏ hơn thông thường. Cách tăng: tách B và C thành hai slide hoặc bớt dòng.
- Slide 8–10 dùng tiêu đề thu gọn để hình có thêm chiều cao.

## 10. Hình tổng thể ở slide 7 (06/12/2026)

Slide 7 dùng `tmp/Fig - degron training pipeline.jpg` (ba phần a, b, c), thu nhỏ còn 3200 × 1918 tại `presentation/assets/slides/training-pipeline-overview.jpg`, thay flowchart 12 bước vẽ bằng Figma (`training-process-12-steps.png` vẫn còn trong thư mục, deck không dùng). Hình mới không đánh số 12 bước nên tiêu đề slide 7–10 và mục lục bỏ cách gọi "12 steps"/"steps 1–4…". Slide 8–10 vẫn dùng ba bản minh họa A, B, C ở §9. Chữ nhỏ trong hình tổng thể khó đọc khi chiếu; chi tiết đọc ở slide 8–10. PDF đã xuất lại ngày 07/12 bằng PowerPoint (COM `SaveAs` định dạng 32); xem §12.

## 11. Slide kết quả dùng nguyên hình của báo cáo (07/12/2026)

Ba slide kết quả (Result 1–3) không còn biểu đồ cột dựng bằng python-pptx; chúng chèn nguyên hình của luận văn, dựng ảnh PNG 300 dpi từ PDF vector bằng `pdftoppm` vào `presentation/assets/report-figures/` (không vẽ lại):

| Slide | Hình báo cáo (`report/assets/ch4/`) | Vị trí trong luận văn |
| --- | --- | --- |
| Result 1 | `fig-campaign-core.pdf` | RQ4 (`fig:campaign-core`) |
| Result 2 | `fig-transfer-contrasts.pdf` (trên) và `fig-transfer-strata.pdf` (dưới) | transfer-refit (`fig:transfer-contrasts`, `fig:transfer-strata`) |
| Result 3 | `fig-priority-budget.pdf` | prioritization-results (`fig:priority-budget`) |

- Hàm `report_figure` trong `build_deck.py` đặt hình đúng tỉ lệ; thiếu PNG thì báo lỗi kèm lệnh dựng lại. Nếu hình trong `report/` đổi, chạy lại `pdftoppm -png -r 300 -singlefile` rồi `build_deck.py`.
- Hình Result 1 chỉ có MAE LoRA/frozen; số ridge 0,4336 → 0,4078 (RQ1, `fig-forest-rq1`) vẫn nằm trong chữ bên phải và ghi chú. Hình Result 3 là đường cong ngân sách, nên Precision@10 và số hit vẫn ở hai thẻ bên phải.
- Result 2 xếp hai hình chồng nhau rộng 7,75 in để vẫn đúng 17 slide; chữ trong hình khoảng 8 pt khi chiếu.
- Chưa kiểm bằng ảnh render (máy này không có LibreOffice), chỉ kiểm tọa độ và phép đo tràn chữ của script.

## 12. Xuất PDF (07/12/2026)

`degron-footprint-defence.pdf` (17 trang, 960 × 540 pt) xuất bằng PowerPoint của Windows qua PowerShell COM, vì WSL không có LibreOffice. Phông K2D, Readex Pro và Barlow đã được cài cho riêng tài khoản Windows (thư mục `%LOCALAPPDATA%\Microsoft\Windows\Fonts`, nguồn `presentation/assets/fonts/`); PowerPoint khởi động mới vẫn không thấy phông này nếu chưa nạp vào phiên (script nạp bằng `AddFontResourceW` rồi mới mở tệp), nếu không PDF sẽ rơi về Browallia. Kiểm `pdffonts`: chỉ K2D và Readex Pro. Đã xem render slide 7 và 11–13; chưa xem lại các slide còn lại.

## 13. Rà soát nội dung, trích dẫn và slide cuối (07/12/2026)

Deck nay **20 trang**: 17 trang thân bài (vẫn khung 15–17 trang, thời lượng ≈ 19:30) + References (18–19) + Thank you (20). Slide 17 (Kết luận) là slide đóng nội dung; khi hỏi đáp có thể quay lại slide 17 hoặc 11–13, nguồn ở slide 18–19.

**Phần 1, Problem and motivation (slide 3–4):** bỏ sơ đồ tự dựng (28 ô, hộp GPS, hộp ΔPSI). Dùng nguyên hình của luận văn Ch.2, dựng từ TikZ bằng `report/scripts/preview_figure.py` (xuất ra thư mục tạm, không ghi vào `report/build/`), cắt lề trắng, lưu ở `presentation/assets/report-figures/thesis-*.png`: `ups-pathway` và `mutation-label` (slide 3). Hình `gps-assay` không dùng vì bản dựng riêng in "Eq. ??" (tham chiếu chéo thiếu); `V2 Method overview`, `Fig 3.8` và `V6` trong `tmp/` chưa dùng (V2 là đường ridge và số của benchmark hạn chế, V6 nói về cổng miền).

Slide 4 dựng lại ngày 10/12/2026. Bản đầu của lượt này (một lưới "measured / not measured" với mũi tên) **đã bỏ**: tỉ lệ ô xanh trên ô xám là tự đặt, không có số nào chống lưng, nên không trả lời được ba câu hiển nhiên của hội đồng — đo cái gì, nguồn ở đâu, có chắc chỉ đo được chừng đó không.

Bản dùng là `presentation/assets/slides/substitution-gap.png` (2400 × 840, Figma `gxC1ZbIyZeAQnUre0Mxywc` node `7:2`): **ba ma trận hiệu ứng giống hệt nhau**, mỗi lưới 28 vị trí × 19 thay thế = 532 ô, đúng đơn vị mà Ch.2 của quyển đã định nghĩa (hình `mutation-label`).

| Lưới | Nhãn trên hình | Số đỡ phía sau |
| --- | --- | --- |
| Trái | 235 peptides · all 19 replacements | `nVthreeNCells` / `nVthreeNPeptides` = 122.412 / 235 = 520,9 ô mỗi peptide ≈ 98% của 532 |
| Giữa | 1,410 peptides · one replacement per position | `nTCells` / `nTPeptides` = 39.234 / 1.410 = 27,8 ô mỗi peptide ≈ số vị trí của một tile 28 residue |
| Phải | every other peptide · no substitution measured | không có số; chủ ý để trống vì quyển không nêu mẫu số quy mô proteome |

Lập luận là **khoảng trống không nằm bên trong một peptide đã đo mà nằm ở số peptide được đo bão hoà**: chỗ nào đã đo thì gần như kín, bộ quét phủ hết vị trí nhưng chỉ một trong 19 amino acid, phần còn lại không có ô nào. `build_deck.py` có kiểm: nếu macro `nVthreeNPeptides`/`nTPeptides` lệch khỏi số vẽ tay trong PNG thì ghi WARN và phải vẽ lại hình.

Số quy mô proteome (sàng peptidome 360.724 tile đo được / 18.536 protein; 116.702 tile degron ở PSI ≤ 3,0; ≈1.600 biến thể ClinVar chấm được bằng đúng ô đã đo so với 530.412 VUS chưa có nhãn mức ô — `research/variant-coverage-2026-10-15`) **không đưa lên slide**: đã kiểm `report/chapters/`, quyển không chứa các số này, và cùng hồ sơ có hai kết quả âm phải nói kèm. Để dành cho hỏi đáp, nói miệng, kèm giới hạn.

Ba thẻ chữ và hình `group-split` của bản cũ đã bỏ: lập luận rò rỉ dữ liệu vốn thuộc §1.2.2 và Ch.2 của quyển, và đã có ở slide 5 (thực hành đánh giá) và slide 6 (nguyên tắc khoá bài kiểm tra). `matreyek2018` rời danh mục tham khảo của deck vì không còn slide nào trích.

**Phần 2, Prior work and proposal (slide 5–6):** slide 5 là bảng nguồn: mỗi dòng ghi tác giả, năm, vai trò và đóng góp, có số `[n]` trỏ tới References; Degformer ghi rõ là mã nguồn chưa bình duyệt. Slide 6 ghi công thức cơ sở là của các nghiên cứu đầu của dự án (không phải phương pháp đã công bố) và gắn nguồn ridge, ESM-2, LoRA, MMseqs2, UniProt, dữ liệu Zhang. Danh sách `REFS` trong `build_deck.py` (17 mục, đánh số theo lần xuất hiện đầu tiên, hàm `cite()`); script cảnh báo nếu một mục không được trích. Thông tin thư mục lấy từ `report/bibliography/references.bib`.

Bảng slide 5 thu từ tám dòng còn **năm**, mỗi dòng đúng một vai trò trong chuỗi lập luận: Zhang 2023 (nguồn nhãn), Voutsinos 2026 / PAP (mô hình dự đoán gần nhất), Zheng 2024 / MetaDegron (bài toán lân cận: E3 nào, không phải ΔPSI bao nhiêu), Degformer (kiến trúc gần nhất, và checkpoint công bố đã thấy phần lớn ô của mình), Bernett 2024 (rủi ro rò rỉ — lý do chia fold theo nhóm protein). Hàng cao 0,935 in thay cho 0,60 in nên chữ lên 14/13 pt; cột trái hẹp lại còn 3,1 in để cột phải nói được cả "cung cấp gì" lẫn "vì sao có mặt".

Bốn mục rời slide nhưng **vẫn nằm trong quyển**, và ghi chú người nói nêu lý do để trả lời nếu hội đồng hỏi: Larsen 2025 (bản đồ thực nghiệm thứ ba; Ch.3 xếp là nguồn chỉ dùng cho nghiên cứu, không nhập tự động vào train, nên để trên slide dễ bị hiểu là nguồn nhãn), DEGRONOPEDIA và DegronMD (tài nguyên chú giải, không phải mô hình cho bài toán ΔPSI), DOME / Walsh 2021 (hướng dẫn báo cáo chung; quyển có bảng DOME đầy đủ ở Ch.3, slide giữ Bernett vì đó là bằng chứng trực tiếp cho cách chia fold). ESM-2 và LoRA cũng rời slide 5 vì là công cụ chứ không phải công trình về bài toán này — chúng vẫn được trích ở slide 6 nơi đề xuất phương pháp. Bốn khoá `larsen2025`, `degronopedia`, `degronmd`, `walsh2021` do đó rời `REFS` (không slide nào còn trích); `degformer` và `voutsinos2026` ở lại vì slide dự phòng Representation vẫn trích.

**Phần 3, Results (slide 11–14), các điểm đã sửa so với bản trước:**

| Thiếu hoặc lệch | Sửa |
| --- | --- |
| Result 1 không có mốc dự đoán 0, trong khi luận văn coi đây là mốc bắt buộc (biên bản 02/12) | Thêm: MAE 0,4369 trên W; LoRA-D loại bỏ 16,5% sai số, frozen-D 10,7%; tầng WT PSI > 5 không recipe nào thắng mốc |
| Chưa định nghĩa chỉ số chính | Caption ghi: MAE vĩ mô theo peptide, khoảng tin cậy bootstrap theo nhóm protein (Efron 1979) |
| Chưa có xếp hạng và xác suất | Result 1: AUROC dương của LoRA-D 0,8536 (thứ cấp). Result 2: AUROC 0,9083 trên T; Brier ba lớp 0,1291 → 0,1100 nhưng ECE sự kiện dương tăng 0,0384 → 0,0523 |
| Result 2 chỉ nêu MAE tuyệt đối | Thêm: 13,8% sai số của mốc dự đoán 0 được loại bỏ trên T |
| Result 3 mất Precision@10 khi bỏ biểu đồ cột | Đưa lại 53,62% / 46,26% / 9,78% vào thẻ bên phải |
| RQ2, RQ3 không xuất hiện | Một dòng ở Result 1: encoder đóng băng lớn hơn và tiền huấn luyện khác điểm cuối đổi sai số ít hơn độ phủ nhãn (chi tiết ở báo cáo) |

Giữ nguyên: Result 1–3 đều là bằng chứng phát triển hoặc post-hoc transfer, không phải kiểm chứng độc lập; không đóng G3, không đổi model phục vụ.

**Lưu ý hình báo cáo:** hình `ups-pathway` (Ch.2, Figure 2.2) có chữ chú thích lấn lên nhãn "repeated Ub transfer" ngay trong bản PDF luận văn; slide mang nguyên lỗi này. Sửa trong `report/assets/figures/ups-pathway.tex` rồi dựng lại ảnh sẽ tự lan sang slide.

## 14. Slide 16 thành tổng quan ứng dụng (07/12/2026)

Theo yêu cầu của Trọng, slide 16 không còn là luồng demo bốn bước mà là **tổng quan ứng dụng**: bốn nhóm chức năng (dự đoán và xếp hạng; bằng chứng trước điểm số; không gian làm việc; hai model và hai cấu hình) cùng hình kiến trúc `app-architecture` lấy nguyên từ luận văn Ch.3 (`presentation/assets/report-figures/thesis-app-architecture.png`), kèm giới hạn "kiểm thử trên máy local, không phải kiểm chứng sinh học". Ảnh màn hình kết quả (`demo-evidence-matrix.png`) và các bước demo đã bỏ khỏi slide; luồng demo và dữ liệu chuẩn bị sẵn vẫn ở §5 để Trọng tự dùng. Slide 2 và ghi chú đổi "demo" thành "tổng quan ứng dụng". Thời lượng thân bài thêm khoảng 1 phút nếu demo vẫn 3 phút.

Thứ tự tại thời điểm viết đoạn này (07/12): 14 hai model mặc định, 15 kết quả phần mềm, 16 tổng quan ứng dụng, 17 kết luận. Slide kết quả phần mềm đã bỏ ở §21; thứ tự hiện hành xem bảng ở đầu tài liệu.

## 15. Bốn sơ đồ huấn luyện vẽ lại cỡ chữ trình chiếu (07/12/2026)

Theo yêu cầu của Trọng, ba sơ đồ A, B, C ở §9 và hình tổng thể ở §10 được vẽ lại:
**bớt chữ, thêm biểu tượng và hình nhỏ cho từng khối, chữ to và đậm hơn**. Skill
`diagram-design` (clone lại từ `github.com/cathrynlavery/diagram-design`, bản `2.6`
commit `bba73a8`, vào thư mục tạm của phiên vì skill không có sẵn trên máy này).

| Hình | Tệp (trong `presentation/assets/slides/`) | Khung | Nội dung |
| --- | --- | --- | --- |
| Tổng thể | `training-overview-visual.{html,svg,png}` | 1280 × 700 | ba cột a, b, c; cột a bốn bước có hình nhỏ rồi tách T và W; cột b khung lặp nét đứt (fold, chia trong, hai họ công thức, refit) và dải OOF; cột c sáu bước; đường nét đứt dưới cùng nối T tới bước chấm T |
| A | `training-a-visual.{html,svg,png}` | 1280 × 648 | bốn thẻ: số đọc theo sáu bin, phân bố số đọc mỗi ô với ngưỡng QC, heat map ΔPSI 28 × 20, histogram PSI(WT) và năm fold; cột phải là T và W |
| B | `training-b-visual.{html,svg,png}` | 1280 × 672 | ba khung: lưới seed × fold và chia trong theo arm; chuỗi WT/đột biến, chồng 12 lớp ESM-2 với chấm LoRA, head và đầu ra; ba nhóm pLM và đường validation MSE theo epoch; dải OOF chạy ngang dưới cùng |
| C | `training-c-visual.{html,svg,png}` | 1280 × 648 | sáu thẻ 3 × 2 theo thứ tự 1→2→3→4→5→6: khoá giao thức, refit (ba vệt loss thật), gộp seed, hiệu chuẩn ba lớp (tỉ lệ nhãn thật), model cuối, chấm T một lần |

- Nguồn: `presentation/diagram_kit.py` (skin, biểu tượng, canvas) và
  `presentation/build_training_visual.py`; chạy
  `.venv/bin/python -I presentation/build_training_visual.py --png`.
  Số liệu vẫn lấy từ macro luận văn qua `build_deck.py` và từ
  `assets/slides/training-figure-data.json`, không gõ tay.
- Kiểm: `presentation/render_diagram.js` (Playwright của `system/app/frontend`)
  dựng PNG ở 2,5× và báo chữ tràn khung, chữ ra ngoài canvas, chữ chồng nhau —
  cả bốn hình **0 lỗi**; đã xem từng ảnh render.
- Cỡ chữ thực khi đặt cao 5,8 in trên slide: nhỏ nhất **10,7–11,6 pt** (dòng phụ),
  tên khối 15–16 pt. Bản cũ ở §9 là 7,6–9 pt. Một phông sans, chữ gần đen trên nền
  trắng; không còn khối chữ mono xám.
- **Bảng màu lấy của ứng dụng** (yêu cầu của Trọng 07/12), không dùng skin mặc
  định của skill. Nguồn: `system/app/frontend/src/styles/tokens.css` (theme sáng)
  và `src/lib/colors.ts`. Vai trò trong hình ↔ token: dữ liệu `--soft` + `--border`;
  phát triển `--info-bg`/`--info-text`; trọng số đã huấn luyện `--text`; khoá và
  model cuối `--accent-soft`/`--accent` (xanh lá `#12634f`); nguồn giữ lại T nét
  đứt `--muted`; ngưỡng loại bỏ dữ liệu (QC ≥ 10 đọc) `--danger-border`. Chữ dùng
  `--text` `#192b23` và `--muted` `#53625b`; phông **Roboto** như `--font-sans`
  của ứng dụng (tải từ Google Fonts khi render, không nhúng vào PNG).
- Thang màu định lượng cũng của ứng dụng: histogram và thanh số lượng dùng thang
  seed-spread (`colors.ts` `SPREAD_LOW`→`SPREAD_HIGH`); **heat map ΔPSI và thanh
  ba lớp dùng PuOr** — 33 mốc lấy mẫu trực tiếp từ hàm `rawScoreColor` của ứng
  dụng, nên một ô ΔPSI trong hình đúng màu ô đó trên ma trận kết quả của ứng
  dụng (cam = âm, tím = dương). Nhóm màu acid amin theo phân lớp chuỗi bên của
  `src/lib/aminoacids.ts`.
- Bảng màu CTU của deck (xanh `0070C0`, teal `009988`, cam `C97724`) giữ nguyên;
  chỉ hình đổi. Xanh lá `#12634f` và xanh dương `#2f5686` của ứng dụng đứng cạnh
  tiêu đề xanh CTU không chỏi, đã xem ảnh render slide 7–10.
- Khác biệt có chủ ý so với bản §9: mỗi khối chỉ còn tên, một hình minh hoạ và
  1–2 dòng; các chi tiết đã bỏ (số lô mỗi epoch, thời gian mỗi epoch, hash kế
  hoạch, phiên bản nền, số hàng parity) vẫn nằm trong ghi chú người nói và trong
  luận văn. Hình tổng thể không còn chú thích của từng ô như ảnh gốc.
- **Deck đã đổi sang bốn hình này** (07/12): `build_deck.py` slide 7 dùng
  `training-overview-visual.png`, slide 8–10 dùng `training-{a,b,c}-visual.png`.
  Bản §9 và §10 (`*-illustrated.png`, `training-pipeline-overview.jpg`) còn nguyên
  trong thư mục, deck không dùng nữa. `.pptx` dựng lại: 20 trang, chỉ còn một
  cảnh báo cũ ở slide 6 ('Baseline heading', không liên quan tới hình).
- PDF xuất lại ngày 07/12 bằng PowerPoint của Windows:
  `presentation/export_pdf.ps1` (mới — trước đây làm thủ công, §12 không lưu
  script). Script nạp phông bằng `AddFontResourceW` rồi `SaveAs` định dạng 32.
  Chạy từ một thư mục Windows (sao `.pptx` và `assets/fonts/` sang `%TEMP%`), vì
  PowerPoint đọc đường dẫn WSL không chắc chắn. Kiểm: 20 trang, 960 × 540 pt,
  `pdffonts` chỉ có K2D và Readex Pro (không rơi về Browallia); đã xem ảnh render
  slide 7–10. Các slide khác chưa xem lại ở lượt này.
- Skill nằm trong thư mục tạm của phiên nên có thể mất khi khởi động lại máy;
  hai script trong `presentation/` không phụ thuộc vào skill để chạy lại.

## 16. Quay lại bố cục gốc, bớt chữ và đổi phông (07/12/2026, thay cho §15)

Trọng chốt: **giữ nguyên bố cục ba sơ đồ minh hoạ A/B/C ở §9**, chỉ bớt chữ và
đổi phông cho dễ đọc; màu thì chọn sao cho dễ nhìn, tránh quá nhiều màu. Bốn
hình vẽ lại hoàn toàn ở §15 (`*-visual`) **không dùng nữa**, trừ hình tổng thể.

**Thay đổi trong `build_training_zones.py`** (file định nghĩa `Dia`, thẻ, chú giải
— `build_training_illustrated.py` dùng lại):

- Một phông duy nhất: **Roboto** (`--font-sans` của ứng dụng), thay cho Geist +
  Geist Mono xám. Dòng phụ không còn là chữ mono xám nhạt — đó là chỗ khó đọc nhất.
- `Dia` nhận tham số `ts` (cỡ dòng phụ, px); tên thẻ, chú giải, nhãn mũi tên và
  khoảng dòng đều suy từ `ts`. Mỗi hình đặt `ts` riêng để khi chiếu cao 5,8 in
  thì không dòng nào dưới ~11 pt: A 15 px, B 16,5 px, C 17,5 px.
- Bảng màu rút còn **trung tính + một xanh dương + một xanh lá**:
  nền trắng, chữ `#1f2a24` / `#44524b`, viền `#7d8b85`, kẻ mảnh `#dce3e0`;
  xanh dương `#2f5686` cho dữ liệu, số lượng và vai trò *development*; xanh lá
  `#12634f` chỉ cho *locked / final*, residue bị đột biến, đường LoRA và ngưỡng
  QC. Hai màu này lấy từ token của ứng dụng (`system/app/.../tokens.css`).
- Thang ΔPSI có dấu: xanh dương (âm) ↔ trắng ↔ nâu ấm `#b0601a` (dương), dùng
  chung cho cả bốn hình (`diverge` trong illustrated và `shade` trong
  `diagram_kit.py`). Dùng lại xanh dương của bảng màu nên chỉ thêm đúng một màu.

**Bớt chữ trong `build_training_illustrated.py`:** mỗi thẻ còn tên + hình minh
hoạ + 1–3 dòng (trước là 4–7). Chi tiết đã bỏ khỏi hình nhưng **vẫn còn trong
ghi chú người nói và trong luận văn**: phép tính PSI của ô ví dụ, số nhóm mỗi
tập, số lô mỗi epoch, thời gian mỗi epoch, phiên bản nền ESM-2, hash bộ hiệu
chuẩn, số hàng parity, quần thể fit, hai đối chiếu ghi trước. Vài vị trí phải
dịch lại (tensor ở vùng 2 của B, chú giải của C xuống dải dưới) vì chữ to hơn.

| Hình | Tệp | Khung | Cỡ chữ nhỏ nhất khi chiếu |
| --- | --- | --- | --- |
| A | `training-a-illustrated.{html,svg,png}` | 1088 × 508 | ~11,4 pt |
| B | `training-b-illustrated.{html,svg,png}` | 1240 × 608 | ~11,0 pt |
| C | `training-c-illustrated.{html,svg,png}` | 1296 × 652 | ~11,2 pt |
| Tổng thể | `training-overview-visual.{html,svg,png}` | 1280 × 700 | ~10,7 pt |

- Hình tổng thể vẫn là bản vẽ lại ở §15 (`build_training_visual.py`), đã chỉnh
  màu và thang ΔPSI cho khớp ba hình kia; nó dùng Roboto từ đầu. Bản cũ §9 là
  7,6–9 pt.
- Dựng lại: `.venv/bin/python -I presentation/build_training_illustrated.py` và
  `.venv/bin/python -I presentation/build_training_visual.py overview`.
  **Lưu ý:** chạy `build_training_visual.py` không kèm tham số sẽ dựng cả bốn
  `*-visual` và ghi đè ba tệp A/B/C mà deck không dùng; truyền `overview`.
- Kiểm: `presentation/render_diagram.js` — 0 lỗi cho cả bốn (chữ tràn khung theo
  cả chiều ngang và dọc, chữ ra ngoài canvas, chữ chồng chữ); đã xem từng ảnh.
  Phép kiểm không bắt được chữ đè lên hình vẽ, nên các chỗ đó sửa bằng mắt.
- Deck: slide 7 dùng `training-overview-visual.png`, slide 8–10 dùng
  `training-{a,b,c}-illustrated.png`. `.pptx` 20 trang (vẫn một cảnh báo cũ ở
  slide 6). PDF xuất lại bằng `presentation/export_pdf.ps1`: 20 trang,
  960 × 540 pt, `pdffonts` chỉ K2D và Readex Pro. Đã xem ảnh render slide 8 và
  10; slide 7, 9 và các slide còn lại chưa xem lại ở lượt này.
- Ba tệp `training-{a,b,c}-visual.*` và `presentation/diagram_kit.py` còn trong
  thư mục làm hồ sơ của §15; deck không dùng ba tệp đó nữa, nhưng `diagram_kit.py`
  vẫn cần cho hình tổng thể.

## 17. Bộ hình hai làn thay cho §16 (08/12/2026)

Trọng duyệt bản 3 của bộ hình theo `figure-spec.md`: thẻ ít khung, hai làn W và T,
nền trung tính, màu chỉ để nhấn (xanh cho phần được học và điểm nhấn, cam cho T).

- Slide 7 dùng `training-overview-lanes.png`; slide 8–10 dùng
  `training-{a,b,c}-lanes.png`. Dựng bằng `build_training_lanes.py` và
  `lane_kit.py` (khung 2000 × 1000).
- Hình tế bào, máy phân loại và máy giải trình tự do Figma AI tạo
  (`assets/illustrations/README.md`). Trục gộp seed và đường xác suất ở hình C là
  sơ đồ minh hoạ.
- Chữ bỏ khỏi hình ghi ở `figure-moved-text.md`; phần người nói cần đã thêm vào
  ghi chú slide 8–10 dưới mục "Chi tiết không còn trên hình".
- Bản sửa được trong Figma: file `YVk0iBWpfH0ciN8v2fLuIe` (cột v3).
- `.pptx` 20 trang (vẫn một cảnh báo cũ ở slide 6); PDF xuất lại bằng
  `export_pdf.ps1`: 20 trang, chỉ K2D và Readex Pro. Đã xem ảnh render slide 7–10;
  các slide khác không đổi. Chữ nhỏ nhất trong hình khoảng 9,9 pt khi chiếu.
- Các tệp `*-illustrated` và `*-visual` còn trong thư mục, deck không dùng.

## 18. Hình tổng thể kiểu đường ray cho slide 7 (10/12/2026)

Bản tổng thể mới `training-overview-rail`, thay cho `training-overview-lanes`
ở slide 7. Khác biệt là thứ tự đọc: W là **một đường ray ngang** với bảy chặng
đánh số trái sang phải, T rẽ xuống ray nét đứt ở chặng 4 và chỉ gặp lại ray
chính ở chặng cuối. Ba vùng a, b, c giữ nguyên, nay là ba dải tiêu đề phía trên.

- Dựng bằng `build_training_overview_rail.py` (dùng lại `lane_kit.py` và các
  nguồn số của `build_training_lanes.py`; chỉ đọc, không nạp model).
  `node render_diagram.js training-overview-rail` báo 0 lỗi chữ, phông Inter nạp đúng.
- Khung 2000 × 1000 như bộ hai làn, ảnh 3700 × 1850, đặt 11,5 × 5,75 in trên
  slide 7 — đúng tỉ lệ, chữ nhỏ nhất vẫn 24 px ≈ 9,9 pt khi chiếu.
- Màu theo đúng quy ước bộ hình: chỉ `ACCENT` cho phần được học (chấm adapter
  LoRA, ba checkpoint seed) và `HELD` cho T. Vạch ngưỡng đọc ở chặng 2 đổi sang
  `INK` vì đó là ngưỡng QC, không phải thứ được học.
- `.pptx` dựng lại: 20 trang, vẫn một cảnh báo cũ ở slide 6. **PDF
  `degron-footprint-defence.pdf` chưa xuất lại** — cần chạy `export_pdf.ps1`
  trên Windows. Chưa xem ảnh render slide 7 từ PowerPoint ở lượt này.
- Bộ `*-lanes` và slide 8–10 không đổi; hình trong báo cáo không đổi.

## 19. Slide dự phòng 21: RQ2, chín pLM và các bộ dự đoán đã công bố (10/12/2026)

Thêm **slide 21** sau Thank you, chỉ mở khi hội đồng hỏi "sao không dùng pLM lớn
hơn?" hoặc "so với PAP/Degformer thì sao?". Thân bài 17 slide tại thời điểm viết đoạn này; sau khi bỏ slide kết quả phần mềm ở §21 còn 16.

- Trái: nguyên hình `fig-campaign-family` của báo cáo (Ch.4 RQ2), dựng PNG 300 dpi
  bằng `pdftoppm` vào `assets/report-figures/`. Chú thích nói rõ trục chỉ chạy
  0,400–0,407 PSI để hình không phóng đại chênh lệch.
- Thẻ "Nine frozen pLMs": MAE 0,3995 (ESM-2 8M) đến 0,4056; W5 giảm MAE ở 3/9;
  chọn lồng nhau 0,3945 so với LoRA-D 0,3650. Số của chín checkpoint đọc từ
  `report/assets/ch4/tab-campaign-family.tex` (bảng sinh từ kết quả, không có macro);
  script dừng nếu không đọc đủ 9 dòng.
- Thẻ "Published predictors": benchmark 91 peptide, ridge 0,8082 so với ΔPAP 0,7693
  (+0,0389, khoảng [+0,0216; +0,0571]); checkpoint Degformer 0,9248 nhưng 88,12% ô nằm
  trong tệp huấn luyện của nó; kiến trúc huấn luyện lại 0,7500 (−0,0582 so với ridge).
- `N()` nay đổi cả `$-$` thành dấu trừ (macro của `numbers.tex` dùng dạng này).
- Giới hạn trong ghi chú: đặc trưng đóng băng + ridge, không phải LoRA; không kết luận
  ý nghĩa cho cả họ; không nói đây là lý do chọn ESM-2 35M cho LoRA.
- `.pptx` 21 trang; không có cảnh báo tràn chữ ở slide 21. Chỉ kiểm bằng ảnh xem trước
  dựng từ tọa độ shape (không có LibreOffice); **PDF chưa xuất lại** (`export_pdf.ps1`).

## 20. Sửa chồng hình ở slide 7: khung đường ray rộng hơn (11/12/2026)

Bản `training-overview-rail` ở §18 khi xem lại bị **chồng hình thật**: hộp nét
đứt "3 seeds × 5 outer folds" (chặng 5) bắt đầu ở x=960 trong khi cụm vòng tròn
"Protein groups" (chặng 4) vươn tới x=974 và năm thanh fold vươn tới x=965 —
chồng 5–14 px. Bộ kiểm `lane_kit.problems()` và `render_diagram.js` chỉ bắt chữ
chồng chữ, không bắt hình chồng hình, nên lỗi lọt qua ở §18.

- Sửa bằng cách nới khung ngang, không đổi `lane_kit.py` dùng chung cho các
  hình khác: `build_training_overview_rail.py` tự ghi đè `K.W` (chỉ trên bản
  `lane_kit` riêng của file này — `build_training_lanes.py` nạp bản `lane_kit`
  độc lập của nó, không bị ảnh hưởng) từ 2000 lên 2160.
- Thêm hằng `SHIFT = 120`: mọi toạ độ x của chặng 5, 6, 7 (hộp nested CV, khoá
  "lock and refit", tài liệu "final model"), hai dải tiêu đề b/c và các điểm
  thuộc ray T bên phải chặng 4 (đường nét đứt tới ô "Score T once") dịch phải
  120px; chặng 1–4 và phần ray T bên trái chặng 4 giữ nguyên toạ độ.
- `node render_diagram.js training-overview-rail`: 0 lỗi chữ, phông Inter nạp
  đúng. Đã xem ảnh PNG mới: hộp nested CV và cụm protein-group cách nhau rõ,
  không còn chồng.
- Khung giờ 2160 × 1000 (ảnh 3700 × 1715), đặt cùng vùng 11,5 × 5,8 in trên
  slide 7 như cũ — tỉ lệ khung đổi nhẹ (2,16 so với 2,0 trước) nên ảnh có viền
  trắng mỏng trên dưới một chút, không tràn hay méo.
- `.pptx` dựng lại 21 trang, vẫn một cảnh báo cũ duy nhất ở slide 6. PDF xuất
  lại bằng `export_pdf.ps1`: `pdfinfo` 21 trang 960×540 pt, `pdffonts` chỉ K2D
  và Readex Pro, đã xem ảnh render slide 7 — không còn chồng hình.

## 21. Bỏ slide kết quả phần mềm (11/12/2026)

Theo yêu cầu của Trọng, bỏ hẳn slide "Software · tests pass locally, and
the gaps are named" (bảng số ca kiểm thử backend/giao diện/real-backend,
ma trận hợp đồng, hộp "Not covered"). Thân bài còn **16 slide**: 14 hai
model mặc định → 15 tổng quan ứng dụng → 16 kết luận; không còn khoảng
trống số thứ tự nào.

- Xoá nguyên khối ở `build_deck.py` (slide, bảng `rows15`, hộp "Not
  covered", ghi chú người nói); các macro `nAppCur*`, `nAppOperations`,
  `nAppMatrixRoutes/Actors`, `nAppDefects`, `nAppSecFixedTotal` không còn
  đọc ở đâu trong deck nữa, nhưng vẫn còn trong `numbers.tex` của quyển.
- **Nếu hội đồng hỏi về kiểm thử phần mềm, trả lời là phần này trình bày
  trong báo cáo** (Ch.4 Part B, "Software Acceptance" và "What the
  Acceptance Does Not Cover"), không có trên slide. Không dựng lại số liệu
  bằng trí nhớ khi trả lời miệng — mở đúng mục đó của quyển.
- `.pptx` dựng lại còn 20 trang (từ 21), chỉ còn cảnh báo cũ ở slide 6.
  PDF xuất lại: `pdfinfo` 20 trang 960×540 pt, `pdffonts` chỉ K2D và Readex
  Pro. Đã xem ảnh render slide 14–15, chuyển tiếp liền mạch từ "hai model
  mặc định" sang "tổng quan ứng dụng".
- Slide dự phòng RQ2 ở §19 lùi từ 21 xuống 20 (số thứ tự PDF, không phải
  nội dung); không cần sửa gì vì slide đó không tham chiếu số trang.

## 22. Slide 4 dựng lại lần 2: lập luận tổng quát trước, số liệu riêng đi sau (11/12/2026)

Theo phản hồi của Trọng — bản §13 (ba ma trận hiệu ứng) chỉ nói tính cấp
thiết bằng cách chỉ ra khoảng trống TRONG MỘT bộ dữ liệu cụ thể, khó hiểu
và không tổng quát với hội đồng không chuyên sinh học. Đổi khung lập luận:
mở bằng lý lẽ tổ hợp chung cho MỌI sàng lọc đột biến (không riêng bộ dữ
liệu này), số liệu của bộ dữ liệu đang dùng chỉ còn là bằng chứng minh
hoạ nhỏ hơn đi kèm, không phải toàn bộ luận điểm.

- Tiêu đề đổi từ "Only a few hundred peptides have a full mutation
  matrix" thành "Why this is necessary: substitutions outnumber what any
  assay can measure".
- Hình mới `presentation/assets/slides/necessity-combinatorial.png`
  (2400 × 1000, Figma `gxC1ZbIyZeAQnUre0Mxywc` node `10:2`, **tiếng Anh,
  phông K2D** — khớp quy ước deck) thay cho `substitution-gap.png` (hình
  cũ của §13 vẫn giữ trong thư mục, không xoá, phòng khi cần so sánh).
  Bố cục hai nửa: trái là minh hoạ tổ hợp (một thanh peptide 28 ô, ba cụm
  chấm biểu diễn "19 cách đổi mỗi vị trí", số lớn "532", rồi phép nhân
  với vài hình blob biểu trưng "hàng nghìn protein khác"); phải là một
  khung nền xám nhỏ hơn "What is actually measured in this dataset" với
  ba dòng (235 saturated / 1,410 scanned / everything else) làm bằng
  chứng cụ thể; dưới cùng là câu hỏi nghiên cứu.
- `build_deck.py` vẫn giữ kiểm macro `nVthreeNPeptides`/`nTPeptides` so
  với số vẽ tay "235"/"1,410" trong ảnh (đổi thông báo WARN sang tên file
  mới); 532 = 28×19 là số học cố định, không phải macro nên không cần
  kiểm. Đã xoá khối `d.text` "Research question"/"Source note" cũ vì câu
  hỏi nghiên cứu và số liệu giờ nằm trong chính ảnh (giống cách slide 7
  tự chứa chú thích).
- Dựng lại `.pptx`, xuất `.pdf` bằng PowerShell COM (như §12); `pdffonts`
  vẫn chỉ K2D và Readex Pro, 20 trang. Đã xem ảnh render slide 4 ở độ
  phân giải trình chiếu: không chồng chữ, tiêu đề hai dòng vẫn gọn trong
  khung 0,85in.
- Ghi chú người nói (`d.notes`) viết lại theo đúng trình tự mới: lập luận
  tổng quát → bằng chứng cụ thể → câu hỏi nghiên cứu; giữ nguyên các giới
  hạn bắt buộc (không suy luận lâm sàng, xếp hạng chỉ đo bằng replay hồi
  cứu cùng ngân sách) và phần trả lời miệng về quy mô proteome thật nếu
  được hỏi.
- `presentation/speaker-script.md` (kịch bản nói rút gọn, không phải
  nguồn `d.notes`) cũng đã được chỉnh slide 3 và 4 sang lối diễn giải dễ
  hiểu hơn trong các lượt trước; chưa đồng bộ lại câu slide 4 theo đúng
  văn bản tiếng Anh mới của hình — làm ở lượt tới nếu Trọng cần.
