# Biên bản 06/12/2026 (đợt 3): chụp lại ảnh giao diện và biên tập văn bản

Kiểm hình thức, **không** phải nghiệm thu nghiên cứu; `development_not_gate_closure` giữ nguyên, không viết "đã triển khai". `\PostDefence = true` giữ nguyên; tên ba thành viên hội đồng vẫn là dòng chấm. Không sửa `system/`, `data/`, `presentation/`, `reportTemplate/`, `research/` (chỉ thêm thư mục `research/epoch-validation-curves-2026-12-06/` ở đợt trước cùng ngày). Không commit, không push. Hồ sơ đợt trước cùng ngày: `report-validation-2026-12-06-eval-presentation.md` (nâng bản dựng 207 → 208 trang).

## Việc 1. Ảnh chụp trên bản sao CSDL

Quy trình theo A-6/QĐ-5: `pg_dump -Fc` chỉ đọc từ container CSDL của stack thật (không sửa gì ở stack thật, nó chạy liên tục) → project `degron-shots` cổng 8090 (cùng image, LoRA-D mặc định, chế độ accounts) → pseudonym hoá e-mail và tên của hai tài khoản không phải tài khoản thử trên **bản sao** → chụp bằng script Playwright đặt trong scratchpad của session (không ghi vào `system/`; thông tin đăng nhập đọc từ tệp riêng ngoài repo, không in, không lưu) → `docker compose down -v`, xoá volume chép tay, xoá bản dump và tệp compose. Đã kiểm sau khi gỡ: không còn container/volume `degron-shots`, stack thật vẫn healthy.

| Ảnh mới (`report/assets/screenshots/`) | Thay cho | Vị trí và dẫn |
| --- | --- | --- |
| `17-admin-accounts.png` (mới) | — | Hình 3.18, §3.7 *Accounts, Roles and Access Control*, dẫn ở câu về khoá/mở khoá tài khoản (`fig:app-admin-accounts`). Che: hai tài khoản khác tài khoản thử dùng tên và địa chỉ giả; cột *Last seen* bị ẩn (ngày). Chú thích ghi "Captured on a copy of the author's data" |
| `03b-new-analysis-protein-detail.png` | `03-new-analysis-protein.png` | Hình A.1; cắt đúng khối *Proteins* và *Before you submit*, độ phân giải 2×, rộng 0,66 bề rộng chữ (trước 0,60); chú thích nêu ảnh là phần cắt |
| `10b-import-form-detail.png` | `10-import.png` | Hình A.4; cắt từ ô CSV đến *Source or citation*, 2×, rộng 0,66; chú thích nêu phần form bên dưới không hiện |
| `05d-result-matrix-full.png` | `05-result-matrix.png` | Hình 3.11 (số hình đã đổi so với "3.12" trong yêu cầu); chụp trọn từ tiêu đề đến hàng 28 và chú thích *wild type*, chú thích viết lại "from the title to the last position of the tile" |

Ảnh cũ giữ nguyên trong thư mục (không ghi đè, không xoá). Phụ lục A vẫn **6 trang** (193–198). Đã xem ảnh render bản một mặt (tr. 100, 101, 109, 196, 197) và bản hai mặt (tr. 101).

## Việc 2. Biên tập

Làm theo hướng có mục tiêu, **chưa phải một lượt đọc tuần tự toàn văn** (xem *Cần Trọng xem*).

| Nhóm | Thay đổi | Lý do |
| --- | --- | --- |
| Tách câu dài (≥ 52 từ, 31 câu; 46–51 từ, 6 câu) | Ch.3: §3.1, deployment (2), pha trộn hai chế độ, hàng đợi, độ trễ và dung lượng (2), giao diện, giới hạn CLI, quyền truy cập, vòng đời tài khoản, chỉ mục; Ch.4: mục tiêu, RQ2/3, RQ5, RQ6; Kết luận: bốn câu; Mở đầu, Ch.2 (pLM), Ch.1 (hai chỗ), RQ1 (hai), RQ5 (Koren), RQ6 (tiêu chí), chẩn đoán dư (ba), Phụ lục A (môi trường), B.2 (cổng), design-rationale | Ý, số và giới hạn không đổi; chỉ đổi dấu chấm phẩy/phẩy thành câu riêng, "cannot yet sign in" → "cannot sign in" (bỏ giọng tiến độ) |
| Giọng tiến độ | "Later additions" → "Further capabilities"; "the application frozen for this thesis" → "the final application" (6 chỗ, kể cả hàng bảng `tab-app-tests` qua generator); "research runner" → "research implementation"; "These works demonstrate" → "show"; "each demonstrated" → "each supported" | Quy ước giọng không nhật ký/không "demonstrate" |
| Thuật ngữ | "development cohort" → "development set W" (RQ6/ưu tiên). Quét PDF: không còn biến thể cấm nào khác, chính tả Anh–Anh sạch | `thesis-terms.md` |
| Trùng lặp | §4.9.4 (RQ6) mở bằng dẫn tới ba mục kết quả RQ6 (hiệu chuẩn, hiệu chuẩn ba lớp, ưu tiên cùng ngân sách); câu seed đơn ở B.5 bỏ vì chú thích bảng đã có | Giữ phát biểu đầy đủ ở một chỗ; các câu giới hạn khác **không** bị rút |
| Q-11/Q-12 | RS-1: 0 chặn; 56 cảnh báo còn lại là "current/historical/session" đúng nghĩa kỹ thuật, tên TikZ, ngày bìa | Không đổi |

Không thêm số tay; không đổi macro, nhãn, hình, bảng, thứ tự mục ngoài các thay đổi ở trên và Hình mới.

## Kiểm cuối

| Kiểm tra | Kết quả |
| --- | --- |
| `make all` / `make check` | exit 0 / PASS; **209 trang** cả hai bản (đợt trước 207 → 208, đợt này +1: Hình 3.18) |
| `check_float_references.py` | PASS: 53 hình, 75 bảng |
| `check_layout.py` | 0 chặn, 16 cảnh báo (trước 18) |
| `check_submission_text.py --pdf` | 0 chặn, 56 cảnh báo, 97 ngoại lệ |
| Tiêu đề đứng một mình cuối trang | 0 ở cả hai bản (quét dòng cuối mỗi trang) |
| Abstract / Tóm tắt | mỗi bản đúng một trang (tr. 22 và 23) |
| `snapshot_report_state.py --compare state-before-review-fixes.json` | 0 macro mất, 0 trích dẫn mất; 11 nhãn không còn so với mốc 30/11 (đã có trước đợt này, không do đợt này); 33 macro đổi định dạng (dấu trừ, `\,`), có trước |
| Câu giới hạn bắt buộc trong PDF | còn đủ: "worse than predicting no effect" (2), "post-hoc transfer" (5), phân hoạch ngoài dùng chung (8), "not deployed" (8), "wet lab" (13), "entirely above zero" (2) |

SHA-256 một mặt `1af9ca9a7b4d1464223f416eee7e39da715ae531c5792dca1780fb19455e57f2`, hai mặt `fa91cd837ce9a727044706dc953ece36be7e967992d69ce33eed5d50fa4cbd0c`.

## Cần Trọng xem

1. **Biên tập chưa đọc tuần tự toàn văn** Mở đầu, Ch.1, Ch.2, Abstract/Tóm tắt. Đã quét tự động (câu dài, từ khoá, biến thể, Q-11/Q-12) và sửa các câu tìm thấy; chưa có lượt đọc để bắt văn phong đồng điệu. Có 40+ câu 46–51 từ còn giữ vì cấu trúc dấu chấm phẩy rõ.
2. Câu "Probabilities are assessed with the Brier score …, pooled over the outer-test cells and bootstrapped by cluster in the same way" (§4.2.2): không rõ mệnh đề "pooled…" áp cho cả ba độ đo hay chỉ ECE nên **không tách**; nếu Trọng xác nhận, có thể tách thành hai câu.
3. Các cặp lặp còn lại có chức năng khác nhau nên giữ: "scored once on a locked same-laboratory source" (Abstract, Ch.3, §4.7, Kết luận), "have not been exercised" (§4.11 và Kết luận phần hướng tiếp theo), kết luận hiệu chuẩn RQ6 (§4.8, §4.9.4, Bảng đánh giá RQ, nay có dẫn chéo).
4. Hình 3.11 (ma trận) chiếm gần cả trang (còn khoảng trắng ≈ 18% dưới chú thích); chấp nhận được, nhưng muốn gọn hơn có thể cắt phần đầu (banner) rồi mô tả bằng chữ.
5. Hình quản trị (Hình 3.18) cho thấy số dự án 109 và tên "E2E test" của tài khoản thử; nếu không muốn lộ thì đổi tài khoản chụp hoặc che cột *Projects*.
6. "first release" trong Ch.1/Ch.3/Ch.4B được giữ vì nó là phạm vi kiểm thử (UC-01…10 và lượt nghiệm thu đầu), không phải mô tả tiến độ dự án.
