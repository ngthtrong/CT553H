# Đường cong validation theo epoch — 06/12/2026

Mục đích: trả lời câu hỏi "vì sao LoRA chỉ chọn 2–3 epoch" bằng dữ liệu đã lưu. **[ĐO]** Không huấn luyện, không nạp mô hình.

- Nguồn: dòng `EPOCH DONE epoch=… validation_mse=… best_epoch=…` trong log campaign local (`output/local/*/logs`, không lên git; SHA-256 từng file ghi trong `results.json`). Khôi phục đủ 60 lượt (4 recipe × 3 seed × 5 fold), 0 xung đột khi trùng epoch giữa các log; `best_epoch` ghi trong log khớp argmin ở 60/60 lượt; trung vị epoch được chọn 1, 1, 3, 2 (frozen-B, frozen-D, LoRA-B, LoRA-D) khớp bảng epoch của báo cáo.
- Chỉ có MSE inner-validation theo epoch; **không** có loss huấn luyện theo epoch trong dữ liệu dùng ở đây, nên không tách được overfit khỏi nhiễu của split validation nhỏ. Cửa sổ vẽ là 5 epoch đầu mà mọi lượt đều hoàn tất (các lượt dừng sớm theo kiên nhẫn).
- **[DIỄN GIẢI]** Frozen: sai số validation thấp nhất ở epoch 1–2 rồi tăng vài %; LoRA phẳng hơn (trong ~1–3% mức tốt nhất của lượt) — hỗ trợ chọn epoch sớm, không phải bằng chứng về hội tụ.
- Tái tạo: `python -I research/epoch-validation-curves-2026-12-06/analyze.py`; hình và macro sinh bởi `report/assets/ch4/build_epoch_assets.py`.
