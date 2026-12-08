# Biên bản đợt báo cáo 05/12/2026

Đợt thực hiện theo master session sau các phiên P0–P3 (commit đến `506f8ab`). **Kiểm hình thức**, không phải nghiệm thu
nghiên cứu; `development_not_gate_closure` giữ nguyên, không viết "đã triển khai". Không sửa `system/`, `research/`,
`data/`, `presentation/`, `reportTemplate/`. Không commit, không push. Dữ liệu máy đọc:
[report-validation-2026-12-05.json](report-validation-2026-12-05.json).

## Kết quả từng bước

| Bước | Kết quả |
| --- | --- |
| 1 Lời cảm ơn | Dựng và xem ảnh trang iii ở bản một mặt và hai mặt: một trang, khối ký "Can Tho, …………", *Student*, tên đúng, khoảng trống hợp lý. Tên riêng và chức danh đúng (Ho Quang Thai, Ph.D.; Prof. Yu-Yen Ou; TEEP, YZU). Chỉ sửa chính tả cho khớp văn phong Anh–Anh của luận văn: *recognize → recognise*, *specialized → specialised*, *favorable → favourable*. Không làm bản tiếng Việt (Trọng chốt) |
| 2a Kết luận | §1.2 thêm một câu: seed spread là cờ yếu chưa hiệu chuẩn về sai số lớn, không phải khoảng bất định (theo P3: Spearman 0,17 với \|sai số\|, riêng phần 0,08 sau khi giữ cỡ dự đoán) |
| 2b Bảng | Bảng truy vết UC→FR→test (sinh từ SRS) **không** chứa nội dung của P3 nên không đổi. Bản P3 ghi cần cập nhật "Bảng đánh giá câu hỏi": đã thêm cùng ý vào ô "chưa giải quyết" của RQ5 trong Bảng 4.x (`tab:question-assessment`). Nếu Trọng muốn nói bảng truy vết thì cần chỉ rõ hàng nào |
| 2c ddof | Phân tích `research/error-structure-2026-12-02/analyze.py:148` dùng `seeds.std(1)` (numpy, ddof = 0). Ứng dụng: `degron_footprint/lora.py:86` `np.std(..., ddof=0)` và migration `0005` ghi "population SD, ddof = 0". **Khớp**. Với ba seed, ddof = 1 chỉ nhân mọi SD với hằng số √(3/2), nên thứ hạng, Spearman và ngũ phân vị không đổi; không cần chạy lại |
| 3 Hình quy trình ML | Lượt đầu ghi "chờ"; **đã làm ở lượt hoàn tất, xem mục dưới** |
| 4 Số e2e ở accounts | Lượt đầu ghi "chờ"; **đã làm ở lượt hoàn tất, xem mục dưới** |
| 5 Ngày/hội đồng | Giữ nguyên (`\DefenseDate` 15/12/2026, ba dòng chấm `\DottedField`). Không đổi công tắc. **Lệch cần Trọng chốt:** `config/metadata.tex` hiện `\PostDefencetrue`, trong khi biên bản 01–02/12 viết cho `\PostDefencefalse`. Bản dựng cuối dưới đây dựng với **`\PostDefencetrue`** (có trang xác nhận chỉnh sửa) |
| 6a BibTeX | `make content BIBLIOGRAPHY=bibtex`: dựng thành công, "references resolved", không còn `[?]`; **208 trang** (Biber: 207), do kiểu danh mục khác. Đường dự phòng dùng được |
| 6b `ThanhTrong-Report-Thesis.pdf` | Không được git theo dõi (bị `.gitignore` của `report/` loại), không được mã nguồn nào tham chiếu; chỉ nằm trong hai biên bản. Là bản sao tay ngày 01/12. Lệnh xoá bị hệ thống từ chối nên **chưa xoá**; tệp còn nguyên, Trọng xoá tay hoặc cho phép |

## Kiểm tra cuối

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, 0 overfull cả hai bản |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: 51 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 18 cảnh báo (cuối P3: 14; thêm do bản dựng `\PostDefencetrue` và dịch trang) |
| `check_submission_text.py --pdf` | 0 chặn, 57 cảnh báo, 97 ngoại lệ |
| Tiêu đề đơn độc | 0 cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất |
| Câu giới hạn bắt buộc | còn đủ (stratum ổn định nhất 2, "not independent" 13, "has not been deployed" 3) |
| Số trang | **207** cả hai bản (cuối P3: 206; +1 do câu seed spread ở Kết luận) |

SHA-256 một mặt `205471dded4d926ef54dc7c8b05d9c11e7c638d7f6c60e8aec0216c97d04c793`, hai mặt
`6353065b0b5ee9aa18fa3ac67e7aacb6c547b537848f53b3269c2c12adeda2be`.

## Cần Trọng xem

1. Chốt `\PostDefence` (hiện `true`; các biên bản trước viết cho `false`).
2. Xoá `report/build/content/ThanhTrong-Report-Thesis.pdf` (không dùng, không theo dõi bởi git).
3. Bước 3 và 4 chờ đầu vào (thư mục `ml-pipeline/` và JSON nghiệm thu 02/12).
4. Hiểu "Bảng 4.26" là bảng truy vết hay bảng đánh giá câu hỏi (tôi sửa bảng thứ hai).
5. Các mục master đã liệt kê là chờ quyết (Ch.3B, câu dài, Kết luận ba tiểu mục, §4.11, B.4/A.4, screen vs intrinsic PSI, 6.6, thuật ngữ "public configuration", ảnh quản trị, "23–27%", mốc arm D).

## Cập nhật lượt hoàn tất (06/12/2026)

Các số trang và hash ở phần trên là của lượt đầu (207 trang); **số liệu cuối nằm ở đây**.

- **Bước 4 (đã làm).** `build_app_assets.py` nay đọc `system/app/acceptance-system-2026-12-02.json` và thêm vào Bảng 4.28 nhóm
  "Standard local stack in the accounts mode (separate run)": backend host chế độ local 585 pass / 3 skip, chế độ accounts
  565 pass / 23 skip, và bộ browser thật ở accounts (container, tài khoản thử, model thích nghi mặc định) **16 pass, 2 skip**
  (ca share link và ca NF-06 không áp dụng). Ch.4 §4.14.5 dẫn Bảng 4.28. Số đo lại ngày 05/12 trong cùng tệp không in.
- **Bước 3 (đã làm, một hình).** Chỉ dùng `slide-0-overview` thay cho hình mười bước `research-pipeline.tex` ở đầu §3.2
  (nhãn `fig:research-pipeline` giữ nguyên; đoạn dẫn và chú thích viết lại thành ba pha; chú thích nói rõ bản đồ nhiệt,
  histogram và khối là minh hoạ, không phải dữ liệu). Hình được cắt lề (`trim`) để chữ nhỏ nhất in khoảng 7,4 pt
  (bbox 21,8 pt trên trang 1152 pt, tỉ lệ 0,406); đã xem ảnh render. `research-pipeline.tex` còn trong thư mục nhưng không
  được dùng. Trang liền trước (đoạn dẫn) và liền sau (§3.2.1) hợp lệ; thêm `\needspace` trước *System Architecture* để tiêu đề
  không đứng một mình.
- **Không đưa vào thân:** `slide-a-data`, `slide-b-nested`, `slide-c-final`. Lý do: nội dung trùng `gps-assay.tex`,
  `group-split.tex`, `nested-evaluation.tex`, `experiment-design.tex`, `lora-d-architecture.tex`; phong cách khác bộ TikZ.
  Để dành cho slide; không sửa `presentation/` hay `ml-pipeline/`.
- **Nhãn sorting bins:** hình tổng quan **không** mang nhãn "6 sorting bins / GFP/DsRed", nên không cần dẫn nguồn trong thân. Nếu
  sau này dùng `slide-a-data`, phải trích sổ nguồn dữ liệu (`data/README.md`), không nói như lời bài Zhang 2023.

### Kiểm tra cuối (bản 208 trang)

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` / `check` | exit 0, 0 overfull / PASS |
| `check_float_references.py` | PASS: 51 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 20 cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 57 cảnh báo, 97 ngoại lệ |
| Tiêu đề đơn độc | 0 cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất |
| Câu giới hạn bắt buộc | còn đủ |
| Số trang | **208** cả hai bản (bản dựng với `\PostDefencetrue`) |

SHA-256 một mặt `9fb34510b27601fb4db92e5e84d0eb4eb4c2874c94812a33e22011aad52ce156`, hai mặt
`89dd1f6405c21dc5c44ac48b9179e8e5f49607ccfcb10a85437b2a5c4594e9c1`.

### Cần Trọng xem (còn lại)

1. Chốt `\PostDefence` (hiện `true`).
2. Tự xoá `report/build/content/ThanhTrong-Report-Thesis.pdf` (ngoài git, không ai tham chiếu; lệnh xoá bị từ chối nên để nguyên).
3. Cảnh báo bố cục mới ở PDF p.105 (63% trống, sau Hình 3.14) và p.112 (cuối Ch.3); chưa sửa vì không có tiêu đề đơn độc.
4. Các mục chờ quyết đã liệt kê ở lượt đầu và của master.
