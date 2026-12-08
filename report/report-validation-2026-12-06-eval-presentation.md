# Biên bản chỉnh trình bày phần đánh giá — 06/12/2026

Kiểm hình thức theo phản biện bản đánh giá cách trình bày Chương 4; **không** phải nghiệm thu nghiên cứu, `development_not_gate_closure` giữ nguyên. Không train, không nguồn mới.

| Mục | Thay đổi |
| --- | --- |
| A | Thêm ECE+ của Frozen-D trên T (0,0537; LoRA-D 0,0523; W5-D 0,0384) qua macro `\nTFrozenEce` từ `lora-refit-transfer-2026-11-16/results.json`; câu mới nêu mức tăng đi cùng biểu diễn ESM-2, không riêng adapter (mô tả, không khoảng; trên W thì LoRA tăng ECE so với frozen). |
| B | `tab:metric-summary` thành 3 nhóm (hồi quy/footprint, xếp hạng/xác suất, ưu tiên), thêm cột chiều tốt hơn; thêm AUROC±, Brier/BSS, ECE, enrichment, Precision@10, budget-to-recall; câu dẫn tới `tab:question-assessment`. |
| C | Gỡ cụm "post hoc and descriptive" lặp ở chú thích footprint (RQ6) và câu lặp về seed đơn trong B.5 (đã có trong chú thích bảng). **Chưa** rà toàn văn các câu rào đón còn lại. |
| Thêm | Hình 4.6 + `research/epoch-validation-curves-2026-12-06/`: MSE inner-validation theo epoch (60 lượt, từ log); đoạn mô tả ở RQ4. Sửa nhãn `\ensuremath{-}` hiện nguyên văn trong Hình 4.5 (lỗi có từ trước, `build_campaign_assets.py`). |

Kiểm: `make all`/`check` PASS, 208 trang cả hai bản (trước 207), `check_float_references` PASS (52 hình, 75 bảng), `check_layout` 0 chặn/18 cảnh báo, `check_submission_text --pdf` 0 chặn/57 cảnh báo. Xem ảnh các trang bảng 4.2 và Hình 4.5–4.6. SHA-256 một mặt `7869a7c104541eb9d906cf3b37c476d88352e883a9ae86b8bbeb74661dbaaa42`, hai mặt `8258017ffa72e4b9e62deade01859222deacee6879b072cad0bf17fac72b0275`.
Chưa commit.
