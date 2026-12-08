# Kiểm báo cáo — thay hình pipeline tổng thể (07/12/2026)

## Thay đổi

- `assets/figures/training-pipeline.tex` (mới): sơ đồ TikZ ba phần a, b, c. Bản gốc vẽ 01–02/12 trong
  thư mục tạm của một session, đã mất trên đĩa; dựng lại từ nhật ký session. Hash bản dựng lại
  `a140c88cbd110ed3…` trùng hash ghi ở bản cuối của session đó. So với bản ấy chỉ khác chú thích đầu tệp
  và `data` trong chú giải được bọc ngoặc `{data}` (tránh `check_submission_text.py` hiểu `data/0` là
  đường dẫn).
- `chapters/03-solution-design.tex`: đầu §3.2, `slide-0-overview.pdf` được thay bằng sơ đồ trên, trong
  float `[p]` xoay 90°. Viết lại đoạn dẫn và chú thích; chú thích thêm giới hạn T đã được xem trước
  (đánh giá chuyển giao hậu nghiệm, không phải kiểm định ngoài độc lập). Nhãn `fig:research-pipeline`
  giữ nguyên.
- Không đổi template. `research-pipeline.tex` và `ml-pipeline/slide-0-overview.*` còn trong thư mục nhưng
  không được dùng.

## Kiểm tra

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` / `check` | exit 0; 210 trang cả hai bản |
| `check_float_references.py` (trong `check`) | PASS: 53 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 18 cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 44 cảnh báo |
| `Float too large` trong log | 0 |
| Thứ tự hình đầu chương 3 | 3.1 pipeline (tr. in 54), 3.2 experiment design (55), 3.3 nested (56) |

Đã xem ảnh render: trang hình (một mặt và hai mặt), trang liền trước và hai trang liền sau (một mặt).

- `content.pdf`: `bfcdf39009b3f74b9566997e997f99724e902f184fd1ef8c74969de98fbbee2d`
- `content-twoside.pdf`: `938fb63484f2b61a80c3ffa9b57e37a9dfdd17989c3028a3e65532fe18eedc81`

## Giới hạn

- Trên màn hình, trang hình là trang dọc có nội dung nằm ngang.
- Số đếm W/T trong hình lấy từ macro; các hằng số thiết kế (seed, ngưỡng, siêu tham số) gõ trực tiếp
  trong tệp TikZ, lượt này không đối chiếu lại từng giá trị với protocol.
- Phần b của hình trùng nội dung với Hình 3.3 (`nested-evaluation.tex`); chưa quyết định bỏ hay giữ.
- Ba hình chi tiết a, b, c chưa được chèn.
- Build qua không phải là nghiệm thu nghiên cứu.
