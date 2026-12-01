# Biên bản C-1 và C-2 — 01/12/2026

Hai mục còn mở của [revision-plan-2026-11-30.md](revision-plan-2026-11-30.md). Đây là **kiểm hình thức**, không phải
nghiệm thu nghiên cứu; `development_not_gate_closure` giữ nguyên. Không sửa `system/`, `research/`, `presentation/`,
`data/`. Không commit. Mốc so sánh: biên bản
[report-validation-2026-11-30-revision.md](report-validation-2026-11-30-revision.md) (188 trang, SHA-256 một mặt
`14e26f7a…3f48`).

## Kết quả kiểm tra

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, **0 overfull** cả hai bản |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: **43 hình, 71 bảng** cả hai bản (không đổi) |
| `check_layout.py` | **0 chặn, 22 cảnh báo** khoảng trống (không đổi) |
| `check_submission_text.py --pdf` | **0 chặn**, 59 cảnh báo, 93 ngoại lệ (không đổi) |
| Tiêu đề mục đứng một mình cuối trang | **0** cả hai bản, sau khi thêm bốn `\needspace` |
| `snapshot_report_state.py --compare` | **0 macro mất, 0 trích dẫn mất**; thêm 14 key trích dẫn, thêm nhãn `sec:related-work` |
| Tham chiếu chưa giải quyết | 0 |
| Số trang | **191** cả hai bản (trước 188) |
| Danh mục tài liệu tham khảo | **37 mục** (trước 24) |

SHA-256 một mặt `5a8c2f5c11009c99605c39273fb3c4da9baff91a932e761626d168443381a516`, hai mặt
`918bfc0b4576dffc534e67163b0e0600e3a9985f52e3001a9f4165c474bb9fbd`.

Số trang theo phần (một mặt): Mở đầu 7 → **9**; Ch.1 19; Ch.2 14; Ch.3 41; Ch.4 58; Kết luận **5** (không đổi);
Tài liệu tham khảo 3 → **4**; Phụ lục A 7; Phụ lục B 11.

## C-1 — Kết luận §1.1 và §1.2

Viết theo brief §2.4 của `prompt-review-fixes-2026-11-30.md`.

- §1.1 bỏ lối kể theo thời gian; không còn "initial", "then", "extension", "A final refit then". Thay bằng một câu
  mở phạm vi và sáu đoạn theo RQ1–RQ6, mỗi đoạn 2–4 câu, **một kết quả then chốt mỗi RQ** (số chi tiết để ở Ch.4).
  Đoạn cuối là kỹ năng: nhãn có truy vết, đánh giá theo nhóm protein và bootstrap theo nhóm, đối chứng ghép cặp và
  kế hoạch phân tích cố định trước, kỹ nghệ phần mềm có kiểm thử truy cập. Dài 1,2 trang.
- §1.2 mở bằng hai cấu hình của ứng dụng, không còn mở bằng "calibrated restricted-domain ridge baseline". Giữ toàn
  bộ số kiểm thử qua macro và câu "Acceptance of the software is not acceptance of the science".
- **Không ý nào về kết quả âm hay giới hạn bị bỏ.** Giữ nguyên: lợi ích không đều theo stratum; chưa tách được vùng
  WT-PSI khỏi protein; encoder lớn hơn không đều tốt hơn; phần lớn so sánh encoder là khám phá; quality weighting
  không giúp ridge; pre-training chỉ giúp thiết kế đã thử; ba seed chung một phân hoạch ngoài; full fine-tuning chưa
  đánh giá; ở stratum ổn định nhất dự đoán 0 **tốt hơn** LoRA-D với khoảng điều chỉnh hoàn toàn trên 0 và chưa có cơ
  chế; phép kiểm similarity bác bỏ cách giải thích bằng đồng dạng chuỗi; T là post-hoc, không phải kiểm định độc
  lập; ECE và độ tin cậy ở xác suất cao còn lỗi; replay là hồi cứu, không phải tiết kiệm wet lab đo được; ứng dụng
  **chưa triển khai**; chi phí mỗi tile không đạt mục tiêu độ trễ.
- Số macro dùng trong Kết luận giảm (mỗi RQ một kết quả), nhưng **không macro nào mất khỏi luận văn**: tất cả vẫn
  được dùng ở Ch.4.

## C-2 — Trích dẫn và Related Work

13 mục `.bib` chưa được trích nay đều được trích ít nhất một lần; danh mục tham khảo từ 24 lên 37 mục.

| Vị trí | Key |
| --- | --- |
| Ch.2 §Protein Language Models and Embeddings (câu mới về các họ mô hình) | `rives2021`, `meier2021`, `elnaggar2022`, `elnaggar2023ankh` |
| Ch.2 §Event Ranking and Probability Calibration | `brier1950`, `guo2017` |
| Mở đầu §Research Process and Technologies | `pedregosa2011`, `paszke2019` |
| Ch.3 Bảng *Data roles in research and in the application* | `uniprot2023`, `landrum2018`, `varadi2022`, `esposito2019` |
| Mở đầu §2.2 Related Work (mới) | tất cả các key trên và `notin2023`, `lin2023esm`, `hu2022lora`, `fowler2010`, `matreyek2018`, `walsh2021`, `bernett2024` |

Tiểu mục mới **2.2 *Variant Effects, Shared Data and Evaluation Practice*** (`sec:related-work`), khoảng một trang,
ba đoạn: mô hình ngôn ngữ protein dùng cho hiệu ứng biến thể; hạ tầng dữ liệu đột biến dùng chung (MaveDB,
ProteinGym) và các nguồn chú giải (ClinVar, UniProtKB, AlphaFold DB); thực hành đánh giá và báo cáo (DOME, rò rỉ do
đồng dạng chuỗi, Brier và ECE). Mỗi câu nói về tài liệu đều có trích dẫn và chỉ nêu điều bài báo đó thực sự nói;
không có câu "chưa ai làm". Đoạn cuối nối sang thiết kế đánh giá của luận văn.

## Bố cục

Mở đầu dài thêm 2 trang làm phân trang dịch và để lại bốn tiêu đề mục đứng một mình cuối trang: *Objectives* (Mở
đầu), *Data Design* (Ch.3), *Assessment and Discussion* và *Part B: Software Testing* (Ch.4). Đã thêm
`\needspace{6\baselineskip}` (hai mục đầu và *Assessment and Discussion*) và `\needspace{10\baselineskip}`
(*Part B*). Sau đó quét lại dòng cuối của mọi trang ở cả hai bản: **0 tiêu đề đơn độc**. Ch.1 trở lại đúng 19 trang,
hai `\needspace` của F-3 vẫn hoạt động.

## Ghi chú

- `\nScanCnnDelta` in 5 chữ số thập phân (−0.00639) trong khi quy ước B-6 là 4 chữ số cho MAE và hiệu MAE. Đây là
  giá trị đã có sẵn trong văn xuôi RQ3 ở Ch.4 nên Kết luận in giống Ch.4; nếu đổi thì sửa ở generator cho cả hai nơi.
- Văn bản mới là bản thảo cần Trọng và GVHD duyệt nội dung; biên bản này chỉ xác nhận bản dựng, kiểm tra và phạm vi
  claim.

## Còn mở

1. C-6: Ch.3B còn 41 trang, mục tiêu 23 trang chưa đạt.
2. Bước rà độc lập theo vai (P6, bốn agent) chưa chạy.
3. Duyệt nội dung Kết luận mới và Related Work.
