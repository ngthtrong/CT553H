# Bảng thuật ngữ và claim dùng chung — luận văn CT553H

Tạo ngày **30/11/2026** (phiên P1 của [prompt-review-fixes-2026-11-30.md](prompt-review-fixes-2026-11-30.md),
tip-report §4.2). Agent viết và agent rà đều đọc tệp này trước khi sửa `report/`. Khi đổi một thuật ngữ trong luận
văn, sửa tệp này trong cùng lượt.

## 1. Thuật ngữ

| Thuật ngữ chuẩn (EN) | Biến thể cấm trong văn bản in | Tiếng Việt (Tóm tắt) | Định nghĩa một câu | Trong glossary PDF |
| --- | --- | --- | --- | --- |
| degron | — | degron | Đoạn trình tự đánh dấu protein để phân giải có chọn lọc | Có |
| ΔPSI | delta PSI, dPSI | ΔPSI | PSI của đột biến trừ PSI của trình tự hoang dã | Có |
| WT (wild type) | wildtype | trình tự hoang dã (WT) | Trình tự tham chiếu chưa đột biến | Có |
| tile | — | tile (đoạn 28 residue) | Peptide 28 residue gắn vào reporter; đơn vị được chấm | Có |
| window | tile (khi nói về protein cắt liên tiếp) | cửa sổ | Một tile khi protein được cắt thành các đoạn liên tiếp | Có (trong mục Tile) |
| ESM-2 / ESM-2 35M, 650M… | ESM2, ESM2-35M | ESM-2 | Họ mô hình ngôn ngữ protein transformer; 35M là bản dùng cho LoRA | Có |
| ESM-1b 650M, ESM-1v 650M, ESM C 300M | ESM1b, ESM1v, ESM-C | giữ nguyên | Các checkpoint khác trong so sánh họ mô hình | Không |
| ridge (chữ thường giữa câu) | Ridge giữa câu | hồi quy ridge | Hồi quy tuyến tính có phạt L2 | Không |
| benchmark ridge | ridge M3, Ridge M3, M3 | ridge của benchmark | Ridge 180 đặc trưng, tham chiếu của benchmark 91 peptide | Có |
| W5-D | W5 ridge-D, Ridge W5-D (giữa câu) | ridge W5-D | Ridge với ngữ cảnh ±5, train toàn dải (arm D); tham chiếu khoá | Có |
| LoRA-D | LoRA D | LoRA-D | ESM-2 35M + LoRA + head 64 đơn vị, train toàn dải; 3 seed | Có |
| Frozen-D | frozen-D (đầu câu/bảng: Frozen-D) | Frozen-D | Như LoRA-D nhưng encoder đóng băng | Có |
| LoRA-B | — | LoRA-B | Công thức LoRA train trên arm B | Có |
| arm B / arm D | B-arm | nhánh B / nhánh D | Train với WT PSI ≤ 4 / train toàn dải WT PSI | Có |
| W (development set) | development cohort (khi chỉ W) | tập phát triển W | 235 peptide full-PSI, bão hoà | Có |
| T (held-out source) | held source, held-source set | tập T (nguồn giữ lại) | Tập scanning cùng phòng thí nghiệm, đã từng khảo sát, chấm một lần sau refit | Có |
| restricted benchmark | original benchmark (khi không cần) | benchmark hạn chế | 91 peptide WT PSI ≤ 4 dùng ở các nghiên cứu đầu | Không |
| two-tier domain gate | R3 gate, R3 | cổng miền hai tầng | Gắn nhãn tile in/borderline/out theo PSI đo hoặc dự đoán | Có (Domain gate) |
| out-of-fold (OOF) | — | ngoài fold (OOF) | Dự đoán trên nhóm không tham gia fit | Có |
| protein group / cluster | — | nhóm protein | Cụm MMseqs2 cov80 dùng để chia fold | Có |
| seed | — | seed | Hạt giống ngẫu nhiên (17, 29, 43) | Không |
| equal-budget replay | fixed-budget replay (dùng một tên) | đánh giá hồi cứu cùng ngân sách | Chọn 10 đột biến mỗi peptide, cùng tổng số lựa chọn | Không |
| prioritisation | prioritization | ưu tiên hoá | Chính tả Anh–Anh trong văn bản in | — |
| local configuration / public configuration | public instance, deployed | cấu hình local / cấu hình công khai | Cấu hình chuẩn một người dùng / cấu hình có tài khoản, đã kiểm thử, chưa triển khai | Không |
| development evidence | proof, validation (khi chỉ là OOF) | bằng chứng phát triển | Bằng chứng trên dữ liệu đã dùng để thiết kế | Không |

Quy ước số: phân cách hàng nghìn bằng `\,` (in ra khoảng trắng hẹp), dấu thập phân là dấu chấm ở **cả Abstract
lẫn Tóm tắt** (macro dùng chung), MAE 4 chữ số thập phân, dấu trừ thật (`\ensuremath{-}`).
