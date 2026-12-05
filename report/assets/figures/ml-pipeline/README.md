# Sơ đồ pipeline huấn luyện (bốn hình) — 05/12/2026

Bốn hình sơ đồ, nhãn tiếng Anh, vẽ bằng Python/matplotlib (không phải TikZ). **Chưa được đưa vào `.tex`**; phiên báo cáo quyết định vị trí. Tệp: `slide-*.pdf` (vector, phông K2D nhúng), `slide-*.png` (3200×1800, tỉ lệ 16:9), script `draw_ml_pipeline_figures.py`.

| Hình | Vẽ gì |
|---|---|
| `slide-0-overview` | Tổng quan ba pha: dữ liệu → nested development → huấn luyện cuối; T cất riêng, chấm một lần sau khi khoá |
| `slide-a-data` | GFP + tile 28 aa → tế bào → 6 bin sort → PSI → ΔPSI; rồi QC → nhóm protein → tách W / T |
| `slide-b-nested` | Lưới khối 3D 3 seed × 5 fold; một fit được phóng ra (inner train / inner validation / outer test); hai recipe → OOF |
| `slide-c-final` | Khoá protocol → refit 3 seed trên toàn W (LoRA-D) → mean → calibrator 3 lớp (nhận OOF của W) → model; T chấm một lần |

## Cái gì là minh hoạ, cái gì có nguồn

**Minh hoạ (không phải dữ liệu, không được trình bày như kết quả):**
- Bản đồ nhiệt ΔPSI ở `slide-0-overview` là hoạ tiết sinh bằng công thức sin/cos cộng nhiễu xác định; trên hình có ghi "illustrative pattern, not data".
- Mức tô của sáu ống bin, chiều cao histogram PSI, hai cột WT/mut, ba thanh xác suất lớp ở `slide-c-final`, và vị trí của vạch PSI chỉ là hình vẽ.
- Khối cam trong lưới 3 × 5 (overview, panel b) chỉ đánh dấu "một fit", không ứng với seed/fold cụ thể.
- Chồng "ESM-2 35M / LoRA / head" là sơ đồ khái niệm, không vẽ đúng số lớp.

**Số đếm lấy từ macro** (script đọc bằng regex, không gõ tay): W = 235 peptide · 122 412 ô · 221 nhóm từ `report/assets/ch4/numbers.tex` (`nVthreeN*`); T = 1 410 peptide · 39 234 ô · 730 nhóm từ `report/assets/ch4/transfer-numbers.tex` (`nT*`).

**Nhãn khái niệm lấy từ tệp protocol/mô tả (không phải kết quả đo):**
- 540 fit ridge (9 × 2 × 2 × 3 × 5) và 30 fit mỗi nhánh: `report/chapters/sections/campaign-methods.tex`; "15 fit mỗi cấu hình" suy ra từ 3 seed × 5 fold.
- Seed 17/29/43, nhóm MMseqs2 cov80, QC (reads ≥ 10; ≥ 10 ô đồng nghĩa mỗi nửa), WT = median ô đồng nghĩa: `research/kaggle-roadmap-2026-10-31/DATASET.md`.
- LoRA refit 2 epoch mỗi seed (2/2/2), calibrator ba lớp (≤ −1, (−1, 1), ≥ 1) fit trên OOF trung bình 3 seed của W, T chấm một lần sau khi khoá protocol: `research/lora-refit-transfer-2026-11-16/PROTOCOL.md`. Hình chỉ vẽ nhánh LoRA-D; frozen-D được refit cùng protocol (epoch 1/2/2) nhưng không vẽ riêng.

## Điểm chưa xác minh hoàn toàn

- **"6 sorting bins" / "GFP/DsRed ratio" / peptide ở đầu C của GFP.** Đã xác minh: bảng `observations.parquet` có đúng sáu cột `nb1..nb6`, và sổ nguồn `data/README.md` (mục nhãn, dòng "28-mer gắn vào đầu C của GFP … 6 bin theo tỉ lệ GFP/DsRed") mô tả như vậy. **Chưa đối chiếu trực tiếp với bài Zhang 2023**: bản PDF không có trong `resources/`, và ghi chú `resources/papers/analyzed-papers/zhang-2023.md` không mô tả bin. Phải đối chiếu với bài gốc (hoặc cite sổ nguồn) trước khi dựa vào câu chữ này trong luận văn.
- Hình vẽ tế bào là minh hoạ chung về "tế bào được sort", không khẳng định chi tiết thiết bị (FACS) hay loại tế bào.

## Chạy lại

Từ gốc repo:

```bash
.venv/bin/python report/assets/figures/ml-pipeline/draw_ml_pipeline_figures.py
```

Script tìm gốc repo bằng marker `CLAUDE.md`, đọc macro số, đọc phông K2D (OFL) từ `presentation/templateCTU/ctu-slides/assets/fonts/k2d` (chỉ đọc; thiếu thì dùng DejaVu Sans), ghi PDF + PNG cạnh script. Cần `matplotlib` và `numpy` (có trong `.venv`). Không dùng `make -C report`, không đụng `.tex`.

## Trùng với hình TikZ sẵn có

- `slide-0-overview` trùng nội dung mức cao với `research-pipeline.tex` (mười bước) nhưng ít chữ hơn.
- `slide-a-data` trùng một phần với `gps-assay.tex` (nguyên lý đo) và `group-split.tex` (tách nhóm).
- `slide-b-nested` trùng với `nested-evaluation.tex` (chọn inner, OOF) và `experiment-design.tex` (recipe).
- `slide-c-final` trùng một phần với `lora-d-architecture.tex` và các bước refit/calibration của `research-pipeline.tex`.

Phong cách khác (màu pastel, 3D, K2D) so với bộ TikZ trong luận văn (Times, Okabe–Ito phẳng); nếu đưa vào thân luận văn cần cân nhắc tính nhất quán, và cỡ chữ của hình 16:9 khi thu về khổ 15,5 cm sẽ nhỏ (khoảng 4–5 pt).
