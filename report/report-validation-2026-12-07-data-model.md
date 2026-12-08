# Kiểm báo cáo — thay sơ đồ CDM/LDM/PDM (07/12/2026)

## Thay đổi

- `assets/diagrams/data-model/` (mới): 14 hình chân chim dựng từ schema PostgreSQL sau migration `0001`–`0013`
  bằng skill `cdm-ldm-pdm`; kiểm đếm và phần lược ở `assets/diagrams/data-model/README.md`.
- `chapters/03-solution-design.tex`: CDM TikZ được thay bằng `data-model/cdm.png` (Hình 3.12, float xoay 90°);
  thêm Hình 3.13 (PDM workspace); thêm đoạn ký pháp; sửa câu dẫn ở ba tiểu mục CDM, LDM, PDM. Câu "departs from
  the logical design" đổi thành "the logical model of the design stage" và ghi rõ sơ đồ logic trong phụ lục được
  đọc ngược từ schema đã cài đặt. Hai bảng LDM, PDM (Bảng 3.4, 3.5) giữ nguyên.
- `appendices/b-supplementary-materials.tex`: thêm §B.8 *Data Model Diagrams* (Hình B.1–B.12).
- Xoá: `assets/figures/app-cdm.tex`, `assets/diagrams/fig-3-3a-erd-reference-data.png`,
  `assets/diagrams/fig-3-3b-erd-models-and-runs.png`, hai tệp `.mmd` tương ứng trong `assets/diagrams/src/`,
  bản xem trước `build/preview/app-cdm.*`. `assets/diagrams/diagram-index.md` đã cập nhật.
- Không đổi template, số liệu hay bảng. `system/db-design.md` (hai khối `erDiagram` thời thiết kế) không đổi.

## Kiểm tra

| Kiểm tra | Trước | Sau |
| --- | --- | --- |
| Số trang (một mặt) | 213 | 228 |
| `make -C report all` / `check` | — | exit 0; 228 trang cả hai bản |
| `check_float_references.py` | — | PASS: 69 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 18 cảnh báo | 0 chặn, 28 cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 44 cảnh báo | 0 chặn, 43 cảnh báo |
| `Float too large`, `Overfull` trong log | — | 0 |

Mười cảnh báo bố cục tăng thêm là năm trang ở mỗi bản (khoảng trống dọc, số trang PDF):

| Trang PDF | Lý do giữ |
| --- | --- |
| 17 | Cuối danh mục hình (dài thêm 13 mục) |
| 102 | Phần chữ trước các float toàn trang; Bảng 3.4 không vừa phần còn lại |
| 219, 225 | Hình kế tiếp (B.4, B.10) cao, không vừa phần còn lại |
| 228 | Trang cuối tài liệu |

Đã xem ảnh render một mặt: trang 99–110 và 214–228 ở cỡ thu nhỏ, trang CDM ở 90 dpi. Đoạn văn §B.7 bị các
bảng chen giữa đã có trong bản trước khi sửa.

- `content.pdf`: `97f57bab34955b19f02d8eea66e0d20bc0bb512c57764c83b0541b4c0aa379c4`
- `content-twoside.pdf`: `21967b96c0c27d79d8b9c7f167021e149c8dd6cab13ada8aa7d8a481bd49f1e6`

## Giới hạn

- Bản hai mặt chỉ kiểm bằng script, chưa xem ảnh trang.
- Chưa in thử. Chữ trong hộp ước khoảng 6–10 pt; `pdm-workspace` (Hình 3.13) và `pdm-accounts` (Hình B.11)
  nhỏ nhất, khoảng 6 pt; nhãn quan hệ nhỏ hơn.
- Đoạn Chương 3 vẫn ghi vùng tài khoản "used only by the public configuration", trong khi §Product Context ghi
  stack local chuẩn chạy ở chế độ accounts. Câu này có từ trước; lượt này không sửa.
- Build qua không phải là nghiệm thu nghiên cứu. Chưa commit.
