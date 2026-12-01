# Biên bản sửa luận văn theo bản rà 30/11/2026 (nhóm A và B)

Lập ngày **30/11/2026** theo [prompt-review-fixes-2026-11-30.md](prompt-review-fixes-2026-11-30.md) và
[thesis-review-2026-11-30.md](thesis-review-2026-11-30.md). Đây là **kiểm hình thức**, không phải nghiệm thu nghiên
cứu; `development_not_gate_closure` giữ nguyên. Không sửa `system/`. Không commit.

Một phiên làm liền P1→P5b thay vì một phiên mỗi đợt (Trọng chọn "toàn bộ"); biên bản gộp các đợt vào một tệp.

## Kết quả kiểm tra cuối (bản dựng 30/11, sau P5b)

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, **0 overfull** cả hai bản |
| `make -C report check` | PASS (A4, phông nhúng, tham chiếu) |
| `check_float_references.py` | PASS: **42 hình, 68 bảng** cả hai bản (trước: 47, 73) |
| `check_layout.py` | **0 chặn, 20 cảnh báo** khoảng trống (trước: 36); còn lại là cuối chương, cuối danh mục, trang ranh giới phụ lục |
| `check_submission_text.py --pdf` | **0 chặn**, 59 cảnh báo, 88 ngoại lệ |
| `chktex` (chương, phụ lục, abstract) | W12 136 (trước 147), W44 61, W13 43, W9 29, W17 18; không có loại cảnh báo mới |
| Số trang | **186** cả hai bản (trước: 200) |
| `snapshot_report_state.py --compare` | **0 macro mất, 0 trích dẫn mất**; 32 macro đổi **chỉ định dạng** (xem dưới) |

SHA-256 sau khi chụp lại ảnh: một mặt `8e7dfbdb…dfdb6`, hai mặt `21f58b05…9156f` (trước đó: `8d7cfcb9…0898`,
`b7ccef3d…268d`; smoke `f82222c6…ac06`).

### Nhãn bị bỏ và lý do

| Nhãn | Lý do |
| --- | --- |
| `fig:guide-projects`, `fig:guide-saved`, `fig:guide-context`, `fig:guide-guest`, `fig:guide-members` | QĐ-8: hướng dẫn sử dụng còn 4 hình một ảnh; không nhãn nào được thân bài dẫn tới |
| `fig:campaign-lineage` | QĐ-8: sơ đồ vận hành campaign, không được thân bài dẫn tới; ý kế thừa không đếm hai lần giữ trong một câu ở A.4 |
| `tab:campaign-inventory` | Bảng kho tệp vật lý (vận hành), không được dẫn |
| `tab:campaign-timing` | Tổng thời gian đã có trong §RQ4 *Recorded Computational Cost*; bỏ tham chiếu ở câu đó |
| 6 bảng `usecasespec` UC-14…19 (`tab:uc-register` …) | QĐ-7: gộp thành `tab:uc-public`; các nhãn cũ không được dẫn ở đâu |

Tệp `tab-*.tex` và generator của các bảng bị bỏ **vẫn giữ** để truy vết.

### Macro đổi định dạng (giá trị không đổi)

Phân cách hàng nghìn `1,410` → `1\,410` (8 macro); dấu trừ ASCII → `\ensuremath{-}` (14 macro); MAE năm chữ số → bốn
(`\nVthreeRidgeB` 0.43358 → 0.4336 và 8 macro cùng nhóm); kỳ vọng hit random 229.86 → 229.9. `\nPrioritySelections`
trước gõ cứng `'2,350'` trong generator, nay đọc từ `budget_total` của kết quả.

## Đã làm theo mục rà

| Mục | Trạng thái | Ghi chú |
| --- | --- | --- |
| A-1 | Đã sửa | Abstract và Tóm tắt viết lại theo brief §2.1/§2.2, mỗi bản đúng một trang kể cả từ khoá |
| A-2 | Đã sửa | Discussion viết lại theo RQ1–RQ6 + đối chiếu tài liệu + *What is not claimed* + threats theo ba quần thể; đối chiếu đủ 5+3+7+8 ý cũ, không mất giới hạn nào |
| A-3 | **Chưa** | Kết luận §1.1/§1.2: Trọng tự viết (lần sửa bị bộ lọc an toàn chặn) |
| A-4 | Một phần | 14 mục `.bib` mới từ DOI/arXiv (metadata tra qua Crossref/arXiv, chỉ gửi mã định danh). Mới trích `walsh2021`; 13 mục còn lại chưa được trích, Related Work chưa viết (bị chặn) |
| A-5 | Đã sửa | Ảnh model card cắt còn khối tóm tắt (`12-model-summary.png`), che giờ đóng băng và hash; chú thích ghi rõ phần bị che |
| A-6 | Đã sửa | Ảnh 03, 08, 10 chụp lại trên bản sao CSDL (xem mục *Chụp lại ảnh* dưới); mọi ảnh đang dùng nay cùng phiên bản giao diện |
| A-7 | Đã sửa | Một quy ước số cho cả hai bản tóm tắt (chấm thập phân, khoảng trắng hẹp hàng nghìn); Tóm tắt Việt hoá thuật ngữ |
| A-8 | Đã sửa | Abstract bỏ W5-D/arm; glossary thêm Benchmark ridge, W5-D, Frozen-D/LoRA-D, Domain gate. Đính chính: "ridge M3" vốn có định nghĩa ở §Setup, vẫn đổi thành "benchmark ridge" để bỏ mã nội bộ |
| A-9 | Đã sửa | Bảng `tab:app-trace` sinh từ SRS (19 UC → FR → ca kiểm thử); §Test Scenarios viết lại cho ứng dụng; thêm parity LoRA-D (câu văn với macro sẵn có, không thêm dòng vào bảng ridge) |
| A-10 | Đã sửa | Bỏ now/completed/earlier review/historical ở 15 chỗ; RS-1 thêm 5 từ khoá mức cảnh báo |
| B-1 | Đã sửa | Ch.4 Part A: 4.2 Setup, 4.3–4.8 RQ1–RQ6, 4.9 Assessment and Discussion; Part B 4.10–4.14; không còn cấp 4 |
| B-2 | Đã sửa | Mỗi RQ có dòng *Population(s)* |
| B-3 | Đã sửa | Ch.1: 6 bảng UC-14…19 → 1 bảng gọn `tab:uc-public` (không chuyển sang phụ lục) |
| B-4 | Đã sửa | Ch.3A *Design Rationale* không còn số kết quả; một kết quả chỉ có ở Ch.3 (mCNN vs CNN một cửa sổ) chuyển sang RQ2 |
| B-5 | Đã sửa | "R3 gate" → "two-tier domain gate"; tiêu chí cổng Koren G1/R1/R2/R3 → C1–C4 |
| B-6 | Đã sửa | Xem *Macro đổi định dạng* |
| B-7 | Đã sửa | Câu "số đo của bản đầu" chuyển vào *What the Acceptance Does Not Cover* |
| B-8 | Đã sửa | "national novelty", "recorded serving decision" (4 chỗ), mô tả Degformer, hai câu LoRA–frozen/LoRA–ridge |
| B-9 | Đã sửa | ESM2→ESM-2 (cả generator), ESM1b/1v/ESM-C → ESM-1b/1v/ESM C, "Ridge" giữa câu → "ridge" |
| B-10 | Đã sửa | Abstract và Tóm tắt cùng 7 ý, cùng thứ tự |
| B-11 | Đã sửa | Trang 54: bỏ `\FloatBarrier` trước bảng 3.2 (hết khoảng trống 59% và hết lỗi tiêu đề "continued" in trước tiêu đề đầu) |
| QĐ-8 | Một phần | Phụ lục A: 14 → **7 trang** (đạt ≤ 8). Phụ lục B: 16 → **11 trang** (chưa đạt ≤ 8): bảng 88 cấu hình giữ đủ theo yêu cầu 06/11 và chiếm ~3 trang dù đã gom theo campaign và bỏ cột ngắt dòng; 16 bảng số còn lại đều được thân bài dẫn tới. Bảng B chuyển sang độ rộng tự nhiên và cỡ chữ `\small` (trước có `\footnotesize`) |

## Chưa làm / cần Trọng

1. Kết luận §1.1/§1.2 (A-3) — Trọng tự viết.
2. Gắn 13 trích dẫn mới và viết Related Work (A-4).
3. ~~Chụp lại ảnh 03, 08, 10~~ — đã làm (30/11, Trọng duyệt).
4. `report/thesis-terms.md` chỉ có bảng thuật ngữ và quy ước số; phần claim được phép chưa có (bị chặn).
5. P6 rà độc lập bằng agent theo vai chưa chạy.
6. Tồn tại Q-1 có từ trước (số gõ tay trong văn xuôi, ví dụ `evaluation-setup.tex` 4\,278 artefact, RQ2 *Context and
   Encoding Controls* 0.4017…) — ngoài phạm vi A/B, chưa sửa.

## Chụp lại ảnh 03, 08, 10 trên bản sao CSDL (A-6, Trọng duyệt "Yes, recapture now")

Theo quy trình 30/11c, không đụng stack thật: `pg_dump -Fc` chỉ đọc từ container CSDL đang chạy của
`degron-footprint` (revision **0012**, dump 75 MB trong scratchpad) → `pg_restore` vào project riêng `degron-shots`;
volume `models`/`workspace` chép qua mount chỉ đọc; API/worker/web dùng image có sẵn (`--no-build`), cổng
`127.0.0.1:8090`, LoRA-D mặc định. Không chạy lại `screenshots.spec.ts` (spec đó ghi vào `system/app/docs/` và tạo
job cả protein); thay vào đó một script Playwright trong scratchpad lặp lại đúng các bước của spec cho ba màn này,
ghi ảnh vào scratchpad, giao diện tiếng Anh, theme sáng, 1440×900, tắt hướng dẫn bắt đầu. Sau đó
`docker compose -p degron-shots down -v`, xoá hai volume chép tay và bản dump. Stack thật chạy liên tục suốt lượt
(không khởi động lại). Dữ liệu tạo trên bản sao (một dự án, một phân tích, một dataset minh hoạ) mất cùng bản sao.

| Ảnh | Nội dung | Dùng ở |
| --- | --- | --- |
| `03-new-analysis-protein.png` | PTEN (P60484), tóm tắt trước khi gửi: 17 cửa sổ, phần không phủ, "Domain gate" (không còn "R3") | Hình A.1 |
| `08-comparison.png` | So sánh với dataset minh hoạ: số đếm, MAE/Spearman, biểu đồ cặp khớp có $n$ | Hình 3.19 |
| `10-import.png` | Form nhập dữ liệu: assay, endpoint, đơn vị, nguồn bắt buộc | Hình A.4 |

Chú thích ghi "Captured on a copy of the author's data"; chú thích Hình 3.19 nêu thêm phần dư không đổi là do dữ
liệu minh hoạ. Ảnh cũ còn trong git. Bản dựng sau khi thay ảnh: 186 trang; `make all` exit 0, 0 overfull;
`make check`, float PASS; layout 0 chặn (20 cảnh báo); RS-1 `--pdf` 0 chặn.

## Ngày báo cáo 15/12/2026 (D-2, Trọng chốt)

`\DefenseDate` đổi từ dòng chấm thành `December 15, 2026`, in ở dòng *Reporting date* của trang *Thesis Revision
Confirmation*; `\ThesisDate` giữ `12/2026` trên bìa; ba thành viên hội đồng và ngày ký vẫn là dòng chấm điền tay.
`scripts/submission-text-allowlist.json` thêm ngoại lệ Q-11 cho đúng chuỗi `December 15, 2026` trên PDF. Bản dựng:
186 trang; `make all` exit 0; `make check`, float PASS; layout 0 chặn; RS-1 `--pdf` 0 chặn (91 ngoại lệ).
SHA-256: một mặt `bef1f3d02a…` (`bef1f3d0915a52e9a66c3b02313789e5e8dfff0a8d42040740942bec0b85ce13`), hai mặt
`25d610047eea8e11c9d57a6dc5bc9e04c2ee9065cea3c3b65d0e5f6d59a02e86`.
