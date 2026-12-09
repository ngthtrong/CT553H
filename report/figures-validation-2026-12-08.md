# Kiểm báo cáo sau khi thay ba hình pipeline — 08/12/2026

**Phạm vi:** thay ba hình chi tiết (a), (b), (c) ở Chương 3 bằng bộ hai làn W/T đã được Trọng duyệt;
sửa ba chú thích và hai câu dẫn cho khớp hình mới. Không đổi số liệu, bảng hay kết luận.

- `make -C report all` và `make -C report check`: đạt. Một mặt và hai mặt đều 228 trang.
- `check_float_references.py`: 69 hình, 75 bảng, số, danh mục, trang và đích liên kết khớp.
- Lần build đầu dừng vì overfull 1,09 pt ở chú thích hình (a); đã rút ngắn chú thích, không đổi
  lề hay cỡ chữ.
- Đã xem ảnh render trang PDF 78–87 của cả hai bản và ba trang hình (79, 82, 86) ở cỡ đọc được:
  không thấy khoảng trống lớn mới hay hình tràn trang. Các trang khác không xem lại.
- Hình in rộng 23,67 cm, 397 ppi; chữ nhỏ nhất khoảng 8,0 pt, chữ thân khoảng 9,3 pt (tính từ khung
  vẽ, chưa in thử).
- Hình (a) có ba hình vẽ do Figma AI tạo và chú thích ghi rõ. Chưa kiểm quy định của Khoa về nội
  dung do AI tạo trong luận văn.
- Ở hình (c), trục gộp seed và đường xác suất là sơ đồ minh hoạ, chú thích ghi rõ.

Build đạt không phải là nghiệm thu nghiên cứu.

| Tệp | SHA-256 (đầu) |
| --- | --- |
| `report/build/content/content.pdf` | `727307b1c584c97c…` |
| `report/build/content-twoside/content.pdf` | `fceb28f4d52e64df…` |
| `report/chapters/03-solution-design.tex` | `eafc8ff9f1741147…` |
| `report/chapters/sections/campaign-methods.tex` | `0eb5f980287ccc81…` |
| `report/assets/figures/training-detail/training-a-lanes.png` | `dd6507cbcc22ae31…` |
| `report/assets/figures/training-detail/training-b-lanes.png` | `313e1d869920b392…` |
| `report/assets/figures/training-detail/training-c-lanes.png` | `0b6bcfadf4965ddf…` |

Giá trị đầy đủ ở `figures-validation-2026-12-08.json`.
