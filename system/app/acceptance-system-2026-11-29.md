# Biên bản nghiệm thu — gộp hai bản sửa ngày 23/11 vào `main` — 29/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-29.json](acceptance-system-2026-11-29.json). Hai biên bản của từng
nhánh giữ nguyên: [ký tự điều khiển](acceptance-system-2026-11-23-control-chars.md) và
[thứ tự danh sách](acceptance-system-2026-11-23-listing-order.md). Biên bản trước:
[24/11](acceptance-system-2026-11-24.md).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định. **Có một
migration mới**: `0011_insertion_order` (trên nhánh gốc mang số `0009`). **Không đổi contract**: hai commit gộp
không sửa `openapi.yaml` hay frontend.

## 1. Đã gộp gì

| Commit | Nội dung |
| --- | --- |
| `92195d3` | Từ chối ký tự điều khiển (NUL, BEL, ESC, DEL, VT, surrogate lẻ) trong text do client gửi, trả 422 trước khi tới CSDL; dòng nhập chứa ký tự này bị loại với mã `CONTROL_CHARACTER`. Xuống dòng và tab chỉ hợp lệ ở các trường văn xuôi |
| `61f8b7e` | Cột `seq` trên `analysis_job` và `analysis_run` giữ thứ tự chèn; danh sách job và lịch sử phân tích sắp `seq DESC`, nên không còn đảo thứ tự khi nhiều dòng trùng `created_at` |
| `93e4d2c` | Gỡ hai gitlink worktree lỡ commit ở `dd25d4c`; thêm `.claude/worktrees/` vào `.gitignore` |

Xung đột đã giải khi gộp:

- `system/srs.md`, dòng NFR-08 giữ bản của `main` và thêm vế ký tự điều khiển cùng `REG-01`; NFR-09 giữ bản `main`.
- Biên bản của nhánh đổi tên thành `acceptance-system-2026-11-23-control-chars.*` để không đè biên bản cùng ngày.
- Migration đổi số `0009` → `0011` (`down_revision = '0010'`) vì `main` đã có `0009_clinvar_snapshots` và
  `0010_uniprot_features`. Các khẳng định head trong test, tên test migration, mốc downgrade, chú thích mã và
  `db-design.md` §10i đổi theo.

## 2. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với 24/11 |
| --- | --- | --- |
| Backend host, nhanh (`make test-fast`) | **480 pass**, 1 skip, 16 deselected (384 s) | — |
| Backend container, PostgreSQL 16 | **477 pass**, 20 skip (458 s) | +19 |
| Backend container, SQLite | **496 pass**, 1 skip (789 s) | +19 |
| Tĩnh backend | ruff sạch; mypy 62 tệp không lỗi; `openapi.yaml` valid | — |

**+19 ca** = 15 ca ký tự điều khiển (12 ca tham số hoá của `test_hist01_control_characters_refused` và 3 ca khác)
và 4 ca thứ tự danh sách (gồm `test_migration_0011_insertion_order_up_and_down`, chạy lên/xuống trên cả hai
backend). Bản sửa ký tự điều khiển phải đúng trên **cả hai** backend vì SQLite lưu được NUL còn PostgreSQL từ chối;
lượt chạy này đã kiểm điều đó.

Bộ test PostgreSQL tạo và xoá CSDL tạm qua CSDL bảo trì `postgres`; CSDL ứng dụng không bị chạm.

## 3. Nâng CSDL ứng dụng và e2e thật `[ĐO]`

**Sao lưu trước:** `make backup` → `.data/backups/backup-20261129T013508Z` (76,0 MB, 21,45 s, schema `0010`,
`consistent: true`). Sau đó `make docker-up` build lại image; API tự chạy `alembic upgrade head` khi khởi động. Kết
quả trên CSDL thật: head **`0011`**, 84 dự án không đổi, **15/15** job và **256/256** phân tích được điền `seq`.

**Image:** backend tạo lúc 09:35:45, web lúc 09:36:12. Một phiên khác có sửa frontend chưa commit, nhưng mọi sửa đổi
đó đều từ 09:37:16 trở đi, nên **không** lọt vào image; backend khớp `93e4d2c`. `tests/results/nf06-real.json` được
ca NF-06 ghi lại trong lượt npz.

| Lượt | Kết quả |
| --- | --- |
| E2E thật, npz mặc định | **17/17** pass (2,2 phút) |
| E2E thật, LoRA-D mặc định, lượt 1 | **15 pass**, 1 skip (NF-06), **1 fail: MSEL-04** (11,4 phút) |
| MSEL-04 chạy riêng, cache nóng | pass (4,6 s) — không kiểm đường chấm lạnh |
| MSEL-04 chạy riêng, sau khi khởi động lại API (cache lạnh) | pass (59,3 s) |
| E2E thật, LoRA-D mặc định, lượt 2 | **không tính**: môi trường ngừng phản hồi khoảng 10:05, xem dưới |
| E2E thật, LoRA-D mặc định, lượt 3 (13:46–13:53, có lấy mẫu) | **16 pass**, 1 skip (NF-06), 0 fail (6,9 phút) — như 24/11 |

Lượt npz đổi mặc định **chỉ bằng biến môi trường** (`DF_DEFAULT_MODEL_ID=m3-ext4.0-platt-v1 docker compose up -d
api worker web`); `.env` không bị sửa, và mặc định đã trả về `esm2-35m-lora-d-aa4fc2b7`, kiểm qua `/healthz` (R-8).

**Lượt 2 là sự cố môi trường, không phải kết quả test.** Heartbeat cuối của worker là 10:05:04, Playwright không ghi
gì sau 10:03:40, và máy khởi động lại lúc 13:36; log WSL có `UtilAcceptVsock: accept4 failed 110`. Item batch bị bỏ
dở ở trạng thái `running` được worker mới nhận lại sau khởi động và xong trong 46 s (`attempts` 2). Ca *share link*
hết giờ lúc 10:03 nằm ngay trước lúc treo nên không tính.

**Lượt 3 sạch.** Lấy mẫu mỗi 5 s (`tests/results/e2e-lora-samples-2026-11-29.tsv`): CPU API tối đa 438 %, worker tối
đa 2,7 %, không có item nào chạy. Nhưng lượt này **không tái hiện điều kiện lượt 1**: cache của worker đã có peptide
batch (từ item vừa nhận lại), nên ca batch mất 9,5 s thay vì 1,1 phút và worker gần như không làm gì.

**MSEL-04 hết giờ ở lượt 1: nguyên nhân chưa xác định.** Chạy riêng khi lạnh pass trong 59 s; ở lượt 1 job batch của
ca trước đã xong trước khi MSEL-04 bắt đầu, nên giả thuyết tranh CPU với worker cũng **không được ủng hộ**. Hai commit
vừa gộp không chạm mã chấm điểm. Ghi nhận như một ca hết giờ không ổn định, chưa có cách tái hiện.

## 4. Chưa kiểm

- **Tái hiện ca MSEL-04 hết giờ** của lượt 1. Lần sau nếu gặp lại: giữ log API (thời gian chấm từng tile) và tải
  CPU cùng lúc; không nới timeout cho qua.
- **Vitest, Playwright mock**: không chạy lại vì không có thay đổi frontend hay contract.
- **Kiểm tay accessibility** (4.6 / UX-02) vẫn chờ người.
- Giới hạn đã ghi trong biên bản nhánh: `seq` được sắp chặt **trong một tiến trình**; giữa các worker chỉ so được
  tới micro giây, và dòng chèn ngoài ORM giữ mặc định 0 rồi sắp theo id.
