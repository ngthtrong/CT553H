# Sửa theo nhận xét GVHD — 13/12/2026

Nguồn nhận xét: `Nhan xet LVTN - Nguyen Thanh Trong.md` (gốc repo, ngày 13/12/2026). Trọng yêu cầu
làm các mục 2, 3, 4, 6, 7, 9. Không đổi số liệu, kết quả hay giới hạn bằng chứng; chỉ thêm văn bản dẫn,
bảng tóm tắt và một hình đã duyệt. Mọi con số mới trong văn bản lấy từ macro sẵn có.

## Đã làm

| Mục | Thay đổi | Tệp |
|---|---|---|
| [2] | Điền hội đồng theo `resources/ListHoiDong_CNPM_Hk12627.pdf` (QĐ 616/QĐ-CNTT&TT ngày 04/12/2026, dòng 9, 15h15, phòng họp 3/DI): Cu Vinh Loc, Ph.D.; Nguyen Thanh Khoa, Ph.D.; Ho Quang Thai, Ph.D. (cùng thứ tự chủ tịch, ủy viên, thư ký; Trọng yêu cầu bỏ nhãn vai trò). Ngày ký vẫn ghi tay. | `config/metadata.tex` |
| [3] | Bảng 4.1 *Labels used in Part A* ở đầu §4.2: quần thể (restricted, W, T), arm A–E, W3/W5, W5-D, Frozen-B/D, LoRA-B/D, zero predictor, OOF; mỗi dòng trỏ mục dùng lần đầu. | `chapters/04-testing-evaluation.tex` |
| [4] | Câu **Answer.** đầu mỗi mục RQ1–RQ6 được bổ sung số liệu chính và giới hạn. Không thêm khối kết luận lặp ở cuối mục, vì Answer đã đứng đầu và §4.9.2 đã tổng hợp; thêm khối thứ ba sẽ trùng lặp và làm bài dài hơn. | `chapters/sections/rq{1..6}-*.tex` |
| [6] | Đoạn mở và Bảng 4.31 *Verification chain of the application at a glance* ở đầu Part B: use case → yêu cầu → test case → suite → kết quả → chỗ báo cáo, có dòng "Not executed" cho triển khai public; nêu ma trận 79 route × 7 actor ngay đoạn mở. Bảng truy vết sinh tự động (`tab-app-trace`) giữ nguyên vì không có kết quả từng case. | `chapters/04-testing-evaluation.tex` |
| [7] | Hình 3.1 mới *Overview of the research on one page*: bản sao nguyên trạng `presentation/assets/slides/training-overview-rail.png` (bản Trọng duyệt 08/12, SHA-256 `e923dd4f…b62b66`), kèm đoạn dẫn ở đầu Chương 3. Hình TikZ chi tiết giữ nguyên (nay là 3.2). Không cần tạo ảnh Figma mới. | `chapters/03-solution-design.tex`, `assets/figures/training-detail/` |
| [9] | Câu **In short.** ở đầu §4.7.1–4.7.3; một câu diễn giải sau số đếm peptide xấu đi (khoảng 1/5 ở arm B, 1/3 ở arm D); một câu nối sau kết quả chính ở §4.7.5 (thứ tự bốn predictor trên T giữ như trên W). | `chapters/sections/residual-diagnostics.tex`, `transfer-refit.tex` |

## Kiểm tra

| Lệnh | Kết quả |
|---|---|
| `make -C report all` | build xong cả một mặt và hai mặt, tham chiếu đã giải quyết |
| `make -C report check` | 228 trang, A4, phông nhúng; 70 hình, 77 bảng, đánh số và danh mục khớp ở cả hai bản |
| `check_layout.py` | 0 chặn; 19 trang có khoảng trống > ⅓ mỗi bản, bằng biên bản 08/12 |
| `check_submission_text.py` (chỉ nguồn, không `--pdf`) | 0 chặn, 19 cảnh báo, 51 ngoại lệ đã duyệt |
| Xem ảnh render | trang xác nhận (PDF 3), đầu Ch.3 và Hình 3.1 (72–73), Bảng 4.1 (120), các câu Answer (126, 133, 140, 144, 160), §4.7 (146, 152), Part B và Bảng 4.31 (175–176) |

PDF một mặt `58b082b2d4ab461d013989dc35093732a48c2ffb3d9a315a1954c293f959d72c`,
hai mặt `88c128b48611aac048135d1dd7c7c7ffb390acf0180a3c9af668ba32af40b518`; 225 → 228 trang
(sau lượt bỏ nhãn vai trò hội đồng; build/check lại, kết quả như bảng trên).
`build/content/BAO_CAO_LUAN_VAN_NguyenThanhTrong.pdf` đã chép lại từ bản một mặt mới.

## Chưa làm

- [1] không cần sửa: hai bìa theo đúng mẫu Khoa (bìa 1 `20.. – 20.. (K48)`, bìa 2 `DI1996A1, K48`).
- [5] rút trang và [8] triển khai public không nằm trong yêu cầu lượt này.
- Slide chưa đồng bộ với các thay đổi này. Chưa commit.
