# Biên bản kiểm tra báo cáo — 22/11/2026d (8.2 rà bố cục cuối, 8.3 biên bản cuối)

Tiếp [report-validation-2026-11-22c.md](report-validation-2026-11-22c.md), không ghi đè. Đây là **lượt kiểm hình
thức cuối** của giai đoạn rà soát bản nộp (§7b và §8 của [plan-report.md](../plan-report.md)). Không đổi số liệu,
kết quả âm hay giới hạn bằng chứng nào (Q-2). **Không phải nghiệm thu nghiên cứu.**

## 1. P-6 — đối chiếu biểu mẫu của Khoa

| Kiểm | Kết quả |
| --- | --- |
| Thứ tự phần đầu | **Khớp bản gốc sạch** `reportTemplate/main.tex` của Khoa: bìa → trang tên → xác nhận chỉnh sửa → nhận xét GVHD → lời cảm ơn → cam đoan → Abstract → Tóm tắt → mục lục → danh mục hình → danh mục bảng → bảng thuật ngữ. Khác biệt duy nhất khi `diff` là số dòng, do bản làm việc nạp thêm tệp macro số liệu |
| Trang cần chữ ký | Bốn: *Comments of the Advisor* (GVHD viết nhận xét trên 20 dòng chấm rồi ký), *Acknowledgements* (sinh viên), *Commitment to Results* (sinh viên), *Thesis Revision Confirmation* (GVHD). Cả bốn dùng `\SigningDate` dạng "Cần Thơ, ………", tức ngày viết tay |

## 2. D-2 — quyết định ngày 22/11: giữ trang, điền tay

Bốn placeholder cuối cùng mà RS-1 báo (`\DefenseDate` và ba `\CommitteeMember…`) đều chỉ xuất hiện trên **một
trang**: *Thesis Revision Confirmation* (trang i), vốn là biểu mẫu xác nhận **sau bảo vệ**. Theo quyết định của
Trọng, trang này **được giữ trong bản nộp và điền tay**.

Thực hiện: trong `config/metadata.tex`, bốn macro đổi từ `[Name], Ph.D.` / `[Month DD, YYYY]` thành dòng chấm
cùng kiểu với `\SigningDate`, qua macro mới `\DottedField[<độ dài>]`. Trang in ra ba dòng chấm cho hội đồng,
một dòng chấm cho ngày báo cáo, và khối ký "Cần Thơ, ………" của GVHD — không còn dấu ngoặc vuông nào.
Nếu sau này có tên hội đồng trước khi in, chỉ cần thay dòng chấm bằng tên trong cùng bốn macro.

Kết quả: `check_submission_text.py` còn **0 chỗ chặn**.

## 3. 8.2 — rà bố cục trên cả hai bản

| Kiểm | Kết quả |
| --- | --- |
| Chữ ra ngoài vùng văn bản (lề trái 3,5 cm, phải 2 cm, trên/dưới 3 cm) | **0** trên cả hai bản |
| Float cắt ngang một đoạn văn (V-5) | **0** trên cả hai bản |
| Khoảng trống lớn hơn 1/3 chiều cao vùng chữ | 24 cảnh báo = **12 trang × 2 bản** |
| Danh mục, nhãn và tham chiếu float | PASS — 41 hình, 64 bảng; số thứ tự, tiêu đề/số trang trong danh mục, đích liên kết PDF và tham chiếu đều khớp |
| A4, phông nhúng, số trang hai bản | PASS — **171 trang** mỗi bản, A4, phông nhúng; smoke 9 trang |

24 cảnh báo = **12 trang × 2 bản**_NOTE

## 3b. Một lỗ hổng của RS-1 đã vá

Lượt quét PDF phát hiện cụm "the present review" ở trang 91 mà lượt quét nguồn **không** bắt được: câu bị ngắt
dòng giữa "the present" và "review", trong khi `check_submission_text.py` so khớp theo **từng dòng**. Đã sửa hai
việc:

1. Câu đó đổi thành "the integrity check does not reload model tensors".
2. Script đổi sang so khớp theo **đoạn văn**: các dòng liên tiếp được nối lại trước khi so, mỗi phát hiện vẫn
   được báo ở đúng dòng mà nó bắt đầu. Nhờ vậy mọi mẫu nhiều từ đều bắt được dù bị ngắt dòng.

Ngoài ra thêm một ngoại lệ cấp PDF: chuỗi 32 ký tự hex `3f5ee24…` ở danh mục tài liệu tham khảo là **mã băm
trong URL của một nguồn trích dẫn** (proceedings.neurips.cc), không phải hash campaign.

## 4. Tổng kết giai đoạn rà soát bản nộp

| Lượt | Nội dung | Biên bản |
| --- | --- | --- |
| 22/11 | RS-1 (script kiểm) + RS-2, RS-3, RS-6 (phần local), RS-7, RS-8, P-2…P-5 | `report-validation-2026-11-22.md` |
| 22/11b | RS-4, RS-5: Ch.4A xếp theo RQ1–RQ6 (phương án A), §Design Rationale, Hình 3.2 và A.6 | `report-validation-2026-11-22b.md` |
| 22/11c | RS-9 + 8.1: chktex, quét trùng câu, đọc toàn văn, thống nhất thuật ngữ | `report-validation-2026-11-22c.md` |
| 22/11d | P-6, D-2 (điền tay), 8.2, 8.3 | biên bản này |

**`check_submission_text.py` qua bốn lượt: 230 → 67 → 4 → 0 chỗ chặn.**

Macro số liệu: 308/308 giữ nguyên so với HEAD (không mất, không thêm); mọi macro dùng đều có định nghĩa.

## 5. Những gì bản dựng này **không** chứng minh

- Không phải nghiệm thu nghiên cứu: `make`/`check`/float/layout chỉ kiểm hình thức. Trạng thái khoa học của
  campaign vẫn là `development_not_gate_closure` (Q-2); mọi claim vẫn đi kèm mười giới hạn của Bảng 4.x.
- Phần hệ thống tổng thể (§6.1–6.7, P-8: use case/actor, kiến trúc, CDM/LDM/PDM, số test, ảnh mới) **chưa cập
  nhật** và đang chờ hoàn thành hệ thống theo quyết định P-7.
- D-R2 (có nhắc quyết định đóng mục tiêu phạm vi development hay không) **vẫn mở**; văn bản hiện tại không nhắc.
- Sai lệch hash có sẵn trong hồ sơ nghiên cứu (`integrity-recheck.json` so với `results.json`, commit `1dd827a`)
  **chưa xử lý** — không ảnh hưởng số liệu trong luận văn, nhưng bản tự kiểm của hồ sơ hở một mắt xích truy vết.

## 6. Hash bản dựng cuối

```text
SHA-256 build/content/content.pdf
  36b8cb55ba11fab693f1cea2902b5296ff93220dbd887e1575b4ae030a5d31bc
SHA-256 build/content-twoside/content.pdf
  9b1298e0778503f28a8d6d0be45e0d5bb67a91e1f3d1accf2d9d4fc3027e22ba
SHA-256 build/smoke/smoke.pdf
  f82222c631ded47dc2889fabd28dcaa46a88e15858de8e5fae7538291b34ac06

171 trang mỗi bản · 41 hình · 64 bảng · 29 mục thuật ngữ.
```
