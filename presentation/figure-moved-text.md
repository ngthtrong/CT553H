# Phần chữ đã bỏ khỏi bốn hình huấn luyện (bản 3)

Hình bản 3 chỉ giữ nhãn ngắn và các giới hạn bắt buộc. Những câu dưới đây vẫn đúng, dùng cho
chú thích hình trong báo cáo hoặc ghi chú người nói. Nội dung gốc: `figure-spec.md`.

## Đã thay vào deck và báo cáo (08/12/2026)

Ba chú thích hình và hai câu dẫn ở Chương 3 đã sửa cho khớp; thông số huấn luyện vẫn nằm ở mục
Frozen Features and Matched Adaptation của báo cáo. Ghi chú slide 8–10 có mục "Chi tiết không còn
trên hình". Biên bản: `report/figures-validation-2026-12-08.md`.

## A · dữ liệu

- Cells are sorted into six bins by their GFP/DsRed ratio.
- QC: at least 10 reads per cell and at least 10 valid synonymous cells per half; no PSI threshold.
- PSI(WT) is the median of the synonymous cells of the same half.
- A peptide has up to 28 × 19 = 532 mutation cells.
- An event is ΔPSI ≥ +1 (positive) or ≤ −1 (negative).
- No peptide is dropped because of the stability of its wild type.
- Groups are MMseqs2 clusters (cov80) on UniProt, with cov50 hits and identical sequences merged.
- The five outer folds are shared by all recipes; the inner group split is drawn per seed (17, 29, 43).
- WT PSI of the 235 W peptides: 91 at most 3, 85 in (3, 4], 36 in (4, 5], 23 above 5.

## B · phát triển lồng nhau

- Encoder: 12 layers, hidden size 480, 20 heads, frozen; LoRA rank 8, alpha 16 on query and value.
- Pooled input: 480 values at the mutated site, 480 mean values, 60 sequence features.
- Head: Linear 1020 → 64, ReLU, dropout 0.2, Linear 64 → 1.
- 249,729 trainable = 184,320 LoRA + 65,409 head, against 33,763,171 encoder weights.
- Measured PSI, read counts, group ID and fold ID only set labels, training conditions and strata.
- Nine frozen pLMs: ESM-2 8M, 35M, 150M, 650M; ESM-1b 650M; ESM-1v 650M; ESM C 300M; ProtT5
  encoder; Ankh base.
- Ridge features: Δ site and Δ mean embedding reduced to 64 principal components, 60 sequence
  inputs, without or with ordered W5 context. Penalty from {0.1, 1, 10, 100, 1000} by inner MSE.
- 9 × 2 × 2 = 36 recipes per seed and fold, 540 outer fits.
- Training: AdamW 1e-4, weight decay 0.01, batch 8, FP32, gradient clip 1, at most 20 epochs,
  patience 4 on the inner validation set.
- The chosen setting is refitted on all outer-training groups before the outer fold is scored.
- Metrics: peptide-macro MAE and AUROC, bootstrap by protein group.
- The curve is one of 15 runs (seed 17, outer fold 1), not an average.

## C · huấn luyện cuối

- The batch-loss traces of the three refits are no longer drawn; the figure shows the fixed epochs.
- The probability curves in step 4 are a schematic, not the fitted calibrator.
- Locked before any LoRA prediction on T: recipes, endpoint, two contrasts, interval method.
- Arm D was chosen after the development results on W and before any transfer result, to match the
  full-range ridge, not because its error was lower.
- Base model `facebook/esm2_t12_35M_UR50D`, revision `6fbf070e65b0`.
- Epochs are the median over development folds: LoRA 2/2/2, frozen 1/2/2. No early stopping.
- About 12.8 minutes per LoRA epoch on one RTX 5060 Laptop GPU.
- One checkpoint per seed (adapter and head), 1,016,583 bytes, about 0.97 MiB.
- Calibrator: multinomial logistic regression fitted on the three-seed out-of-fold predictions of W,
  applied once to the mean score; hash `4a982bb2`. No T cell enters any fit.
- Labels of the 122,412 W cells: 1,577 at most −1, 108,782 between, 12,053 at least +1.
- The model card records model IDs, hashes and the base revision.
- After the refit, predictions on W are in-sample and diagnostic only.
