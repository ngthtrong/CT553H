# Kiểm báo cáo — chèn hình a, b, c và dời Hình 3.9 (07/12/2026)

Nối tiếp [report-validation-2026-12-07-pipeline-figure.md](report-validation-2026-12-07-pipeline-figure.md).

## Thay đổi

- Ba hình chi tiết của pipeline huấn luyện, chèn vào Chương 3 §3.2 (bản sao nguyên trạng của
  `presentation/assets/slides/training-{a,b,c}-illustrated.png` tại `assets/figures/training-detail/`,
  kèm README ghi nguồn vẽ và dữ liệu; không sửa gì trong `presentation/`):
  - Hình 3.2 (a) Data collection and processing — ngay sau Hình 3.1.
  - Hình 3.5 (b) Nested development on W — sau Hình 3.4 (nested-evaluation) trong `campaign-methods.tex`.
  - Hình 3.7 (c) Final training and the locked test — trong §3.2.4 *Final Refit*, sau đoạn "Refit design".
  Mỗi hình là một float `[p]` xoay 90° như Hình 3.1, có dẫn `Figure~\ref{...}` trong văn bản. Không hình cũ nào
  bị thay hay xoá: `nested-evaluation` (3.4) và `lora-d-architecture` (3.6) vẫn còn, nội dung phần b trùng một phần.
- Hình "Conceptual data model" (trước là 3.9, nay 3.12): chuyển từ cuối §3.5.4 *Physical Data Model* lên ngay
  sau đoạn đầu §3.5.2 *Conceptual Data Model*, là nơi nó được dẫn lần đầu. Trước đó hình nằm ở đầu trang 74
  giữa hai nửa của đoạn "The implemented schema departs…" (nửa đầu ở trang 73, nửa cuối ở trang 74), và cách
  nơi dẫn hai mục. Hiện nằm ở đầu trang 75 ngay sau đoạn dẫn.

## Kiểm tra

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` / `check` | exit 0; 213 trang cả hai bản |
| `check_float_references.py` (trong `check`) | PASS: 56 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 18 cảnh báo (số cảnh báo không đổi so với trước lượt này) |
| `check_submission_text.py --pdf` | 0 chặn, 44 cảnh báo |
| `Float too large` trong log | 0, cả hai bản |

Đã xem ảnh render: ba trang hình a, b, c; các trang kề; ba trang quanh Hình 3.12 (một mặt) và trang hình
(hai mặt).

- `content.pdf`: `26a3e0969c55b3ebe4511d17a212b249d766857e234050a580586d216909a485`
- `content-twoside.pdf`: `d9dcf77743090ffe576a6bddec86308ad1b91b38597a1e9cbdfc23206a1dca90`

## Giới hạn

- **Cỡ chữ.** Tính từ khung SVG ở bề rộng trang xoay 22,47 cm: dòng 12 px ≈ 7,0 pt (a), 6,2 pt (b), 6,0 pt (c);
  dòng nhỏ nhất 9–10 px ≈ 5,3 / 4,7 / 5,0 pt. Thấp hơn mức 7 pt của các hình TikZ; chưa đo lại trên bản in.
- **Số liệu.** Số đếm W/T, 176 peptide của arm B, revision nền, hash kế hoạch, ba lớp nhãn (1.577) và 0,97 MiB
  có trong macro của báo cáo. Các số theo từng lượt (79.050, 18.443, 24.919, 60.364, 249.729 / 33.763.171,
  9.882 lô, 12,8 phút mỗi epoch, hash seed, tham số parity) không có trong văn bản báo cáo; chúng đến từ
  `training-figure-data.json` do `presentation/build_training_figdata.py` đọc từ dữ liệu và log. Lượt này không
  đối chiếu chúng lại với log gốc.
- **Phong cách.** Phông Geist và nền xám khác với Times và nền trắng của bộ TikZ.
- **Trùng nội dung.** Hình 3.5 (b) trùng một phần với 3.4 và 3.6; chưa quyết định bỏ hình nào.
- **Cùng kiểu với lỗi Hình 3.9.** Một trang float xen giữa hai nửa một đoạn văn là hệ quả của float cả trang; ở
  §3.2 các hình cả trang 3.1 và 3.2 nằm giữa đoạn đầu §3.2.2 (trang 53) và phần còn lại (trang 56, sau Hình 3.3).
  Chưa xử lý.
- Build qua không phải là nghiệm thu nghiên cứu.
