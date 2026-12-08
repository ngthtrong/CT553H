# Biên bản đợt báo cáo 06/12/2026

Thực hiện các mục Trọng chọn ngày 06/12: 2, 4, 5, 6, 7, 8, 9 và cập nhật thông tin 10–12. **Kiểm hình thức**, không phải
nghiệm thu nghiên cứu; `development_not_gate_closure` giữ nguyên, không viết "đã triển khai". Không sửa `system/`,
`data/`, `presentation/`, `reportTemplate/`. Tạo mới một thư mục phân tích trong `research/` (mục 8). Không commit, không push.
Máy đọc được: [report-validation-2026-12-06.json](report-validation-2026-12-06.json).

## Việc đã làm

| Mục | Kết quả |
| --- | --- |
| 2 Biên tập | Tách các câu dài nhất: bốn câu ở Kết luận (kỹ năng; mô tả cấu hình local), Mục tiêu chung ở Mở đầu, câu chọn model phục vụ ở §4.7.4, câu về model thích nghi ở §3.3, tiêu chí "robust to granularity" ở B.2. Gỡ bốn cặp câu lặp theo lượt rà: câu refit ở Ch.3/Ch.4 nay dẫn chéo bằng `Section~\ref`; sửa câu "expanded acceptance scenarios are listed later" (mục đã bị gỡ từ trước) thành dẫn tới Bảng truy vết. **Chưa làm hết**: các câu dài trong bảng và chú thích, và các cặp lặp còn lại (RQ6, B.5); cần một lượt biên tập đọc toàn văn |
| 4 §4.11 | Thêm hai tiểu mục *Communication Among Stakeholders* và *Training* (theo mẫu Khoa), nêu đúng thực tế một người phát triển và kiểm thử. Câu "kết quả ghi trong biên bản nghiệm thu có ngày, là tài liệu giám sát viên xem xét" là điều tôi suy ra, xem mục Cần Trọng xem |
| 5 Phụ lục | **A: 7 → 6 trang** (rút các mục yêu cầu phần cứng/phần mềm và A.4 tái lập, ảnh chụp 0,68 → 0,60 bề rộng chữ). **B: vẫn 11 trang**: rút lời của B.1, B.2, B.4 và đặt bảng 88 cấu hình cỡ `\footnotesize`, nhưng không đủ giảm một trang vì các bảng số là phần lớn. Không bỏ bảng nào mà thân bài còn dẫn |
| 6 Mục 6.6 | Thêm §3.6 *Seed Spread and the Protein-Level Footprint* (mục đích, luồng, ràng buộc khoa học, bằng chứng): SD tổng thể, min, max của các seed được lưu cùng mỗi ô; seed spread chỉ là cờ, không phải khoảng; Spearman với \|sai số\| lấy từ macro của P3; footprint cấp protein dựng từ các cửa sổ, một làn mỗi cửa sổ, không lấy trung bình trên 5 residue chồng nhau |
| 7 Screen vs intrinsic PSI | Ch.2 §2.2.3 thêm đoạn phân biệt hai PSI của WT (lệch gần hằng số khoảng 0,9 PSI, tương quan mạnh) và dòng 35 của bảng thuật ngữ. Nguồn: ghi chép R3/R6 trong sổ dữ liệu; con số 0,9 là con số đã in sẵn ở thiết kế phương pháp, không thêm số mới |
| 8 "23–27%" | Tạo `research/inner-validation-exposure-2026-12-06/{analyze.py,results.json}` (đọc gói dữ liệu đã ghim hash bằng `python -I`, chỉ đếm, không huấn luyện). Kết quả khớp phép đếm trước: 41/178, 44/187, 49/185 cặp peptide-fold của inner validation có WT PSI > 4, tức 23,0%, 23,5%, 26,5%. **In "23 đến 26%"** (làm tròn số lớn nhất 26,49% xuống 26, nên không phải "27%" như tệp phương án) ở §4.2.4 và Kết luận, qua macro `\nInnerHighLow`/`\nInnerHighHigh` trong `build_prose_numbers.py` |
| 9 Mốc arm D | Giữ nguyên cách nói đã có ("trước mọi kết quả chuyển giao của các mô hình đang so", chọn khi biết kết quả phát triển trên W); Trọng chọn "thực hiện" nên coi là chốt |
| 10 `\PostDefence` | Trọng chốt **`true`**; hội đồng bổ sung sau, giữ dòng chấm. Không đổi gì |

Mục 11 và 12 chỉ cập nhật thông tin, phương án ở phần cuối câu trả lời.

## Kiểm tra cuối (bản dựng `\PostDefencetrue`)

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` / `check` | exit 0, 0 overfull cả hai bản / PASS |
| `check_float_references.py` | PASS: 51 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 18 cảnh báo |
| `check_submission_text.py --pdf` | 0 chặn, 57 cảnh báo, 97 ngoại lệ |
| Tiêu đề đơn độc | 0 cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất; thêm 2 macro |
| Câu giới hạn bắt buộc | còn đủ |
| Số trang | **207** cả hai bản (trước đợt này 208) |

SHA-256 một mặt `0b362d7d76b0903496589be3e94f6d652c5b737f78db4773310c1349bd8425d4`, hai mặt
`d5953d1284786923431f70a16a78c3ba8c44a7401e782e1fe8c90466a84ad1c9`.

Ghi chú bố cục: thêm đoạn ở Ch.2 làm tràn một dòng sang trang riêng; đã rút ba câu của Ch.2 để gỡ (không bỏ ý).

## Cần Trọng xem

1. §4.11 *Communication Among Stakeholders*: câu "kết quả nghiệm thu là tài liệu giám sát viên xem xét" tôi suy ra; sửa nếu thực tế khác.
2. Mục 2 chưa hoàn tất toàn văn (xem trên).
3. Mục 5: B vẫn 11 trang. Muốn xuống 10 trang cần bỏ hoặc gộp bảng (ví dụ nhạy cảm ưu tiên B.7); cần Trọng chọn.
4. Mục 11 và 12 (phương án trong câu trả lời), tên hội đồng.
