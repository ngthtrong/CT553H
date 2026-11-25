# Biên bản nghiệm thu — mục 3.2 và 3.1 — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23b.json](acceptance-system-2026-11-23b.json). Biên bản cùng ngày cho pha
0 và mục 3.6 giữ nguyên: [acceptance-system-2026-11-23.md](acceptance-system-2026-11-23.md).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định.
**Migration mới `0009`** — head chuyển từ `0008` sang `0009`.

## 1. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả |
| --- | --- |
| Backend host, nhanh | **417 pass**, 1 skip, 16 deselected (146 s) |
| Backend container, PostgreSQL 16 | **414 pass**, 20 skip (323 s) |
| Backend container, SQLite | **433 pass**, 1 skip (555 s) |
| Tĩnh backend | ruff sạch; mypy 59 tệp không lỗi; `openapi.yaml` valid |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch |
| Vitest | **234/234** (27 tệp) |
| Playwright mock | **42/42** (6,7 phút); không ảnh chuẩn nào đổi ở lượt 3.1 |
| E2E thật, LoRA-D mặc định | **14 pass**, 1 skip (NF-06) (4,1 phút) |
| E2E thật, npz mặc định | **15/15** (1,8 phút) |

Tăng cho **mục 3.2**: backend container PG 387 → 394 và SQLite 406 → 413, cả hai **+7** =
`DATA-04` 2 ca + `DATA-05` 3 ca + một ca mới cho nghĩa "đã nạp nhưng tile này rỗng" + một ca contract cho endpoint
mới; backend host nhanh 390 → **397**; Vitest 227 → **230** (+3); Playwright **42/42** không đổi, sau khi cập nhật có
chủ đích **4 ảnh chuẩn UX-01 của trang About** (và chỉ 4 ảnh đó).

Tăng thêm cho **mục 3.1**: PG 394 → **414** và SQLite 413 → **433**, cả hai **+20** = 19 ca `DATA-01…03` không phải
`realdata` + 1 ca contract cho endpoint mới; host nhanh 397 → **417**; Vitest 230 → **234** (+4). Số `skip` tăng 1 vì
ca `realdata` của MaveDB tự bỏ qua trong container — thư mục 26 score set không được mount vào đó, và test nói rõ
điều kiện đó thay vì hỏng.

**Một lượt chạy phải bỏ và chạy lại.** Lượt cổng đầu tiên hỏng vì hạ tầng, không vì mã: PostgreSQL trong Docker đang
`syncing data directory (fsync)` để phục hồi sau một lần dừng đột ngột (hơn 110 s), nên healthcheck của `api` hết giờ
và `docker-up` thất bại; trong lượt đó `MSEL-04` cũng hỏng một lần. Sau khi chờ CSDL khoẻ và chạy lại, cả hai lượt
e2e đều đạt. Số trong bảng trên là của lượt sạch.

## 2. Mục 3.2 đã làm gì

| Phần | Nội dung |
| --- | --- |
| Lược đồ | Migration `0009`: bảng `clinvar_snapshot` (ngày file, nguồn, **scope**, trạng thái, số biến thể, ghi chú ETL) và `clinvar_variant.snapshot_id`; khoá chính `(snapshot_id, variation_id)`; **partial unique index** đảm bảo đúng một snapshot `active`. Up/down kiểm trên SQLite sạch |
| Kích hoạt | Chỉ đổi cờ `state` — không chép hàng nào. Trên dữ liệu thật ~2,3 triệu hàng, đổi file phục vụ là tức thì |
| ETL | Mặc định **vẫn kích hoạt** file vừa nạp (runbook cũ không đổi); `--clinvar-keep-active` nạp để so sánh; `--clinvar-activate <id>`; `--clinvar-snapshots` liệt kê kèm khác biệt |
| API | `GET /v1/sources/clinvar`: file đang dùng, file nạp bên cạnh, khác biệt (thêm/bớt/đổi phân loại, mẫu ≤ 20 mỗi loại, kèm `clinsig_before`) |
| Giao diện | Mục "ClinVar version in use" trên trang About, **không có nút kích hoạt** — quyết định đó đổi thứ mà mọi phân tích sau này được chú giải, nên thuộc ETL (cùng lý do 4.2 không đặt nút chạy ETL trên trang quản trị) |
| Test | `DATA-04` (2 ca): phân tích đã lưu không đổi sau khi kích hoạt file mới — overlay, CSV export và **báo cáo HTML**, cả khi đọc lại từ client khác. `DATA-05` (3 ca): khác biệt báo cáo khớp đếm trực tiếp bằng SQL; mẫu nêu cả hai phân loại; snapshot `available` không bao giờ trả lời request. Thêm 3 ca Vitest cho trang About |

## 3. Ba điều phát hiện khi làm

1. **ETL mất tính luỹ đẳng.** Lượt đầu tôi xoá rồi chèn lại snapshot khi cùng (ngày file, scope), nên chạy ETL hai
   lần báo 9 hàng đổi và `ETL-02` hỏng. Sửa thành refresh tại chỗ: `sync` để nguyên hàng không đổi.
2. **Nghĩa của "ClinVar chưa nạp" đã đổi.** Trước đây bảng biến thể rỗng nghĩa là chưa nạp (503). Nay trạng thái đó
   nằm ở bảng snapshot, nên bảng biến thể rỗng mà vẫn có snapshot là "đã nạp, tile này không có biến thể" (200 với
   overlay rỗng). Test cũ được tách thành hai ca nói rõ hai tình huống.
3. **Ba chỗ ghim head `0008`** trong test (`test_workspace_schema`, `test_backup`, `test_admin`) phải đổi sang
   `0009` — đúng mục đích của chúng: một migration mới không được lọt qua mà không ai nhận ra.

## 3b. Mục 3.1 — nhập MaveDB theo URN `[ĐO]`

| Phần | Nội dung |
| --- | --- |
| Nguyên tắc | Bộ ánh xạ **chỉ ánh xạ**: `api/mavedb.py` dựng một tệp theo schema import, rồi endpoint gọi **nguyên** `importer.validate` và đường staged-preview của tệp tải tay; commit vẫn là bước tường minh của người dùng (FR-28) |
| Khai báo endpoint | `compatibility: other`, `endpoint: mavedb_score`, đơn vị "score of the score set (arbitrary)" — nên so sánh báo các ô ghép được nhưng **không có** MAE/Spearman gộp (FR-30) |
| Quyền riêng tư | Đọc đĩa trước (26 bộ CC0 có sẵn); `DF_MAVEDB_FETCH` **mặc định tắt**; khi bật chỉ gửi URN. `parse_urn` chỉ nhận đúng dạng URN — URL, đường dẫn, id trần, scheme khác đều bị từ chối **trước** khi đọc gì |
| Toạ độ | Vị trí từ `hgvs_pro` đặt lên tile của protein tham chiếu; vị trí trong vùng chồng 5 residue xuất hiện ở **cả hai** tile với vị trí riêng, không gộp; biến thể mà residue tham chiếu không khớp thì **báo cáo**, không tự chỉnh lệch |
| Chỉ missense đơn | Đồng nghĩa (`p.Met1=`), stop (`p.Met1Ter`), đa biến thể (`p.[…;…]`) và dạng nucleotide (`c.…`) được đếm theo lý do |
| Test | **DATA-01…03**: 20 ca backend (gồm **một ca trên file MaveDB thật**: 4112 missense đơn / 4409 khai báo, tổng khớp chính xác với hai nhóm bị bỏ) + 4 ca Vitest. `DATA-02` biến mọi lời gọi mạng thành lỗi test, nên chứng minh được việc từ chối xảy ra **trước** khi có request |
| Giao diện | Ô nhập URN trên trang Import, cùng báo cáo ánh xạ (URN, giấy phép, protein, nguồn đọc, số đã ánh xạ / không ánh xạ được, hash tệp) |

Một lỗi do test contract bắt: endpoint trả **415** khi content type không phải JSON mà `openapi.yaml` chưa khai mã
đó — contract-first hoạt động đúng, đã bổ sung.

## 4. Chưa kiểm / chưa làm

- **Chưa tải score set MaveDB nào qua mạng.** `DF_MAVEDB_FETCH` tắt và mọi test đọc file đã chuẩn bị, nên **đường
  tải qua mạng chưa có bằng chứng chạy thật** — chỉ có bằng chứng rằng nó không được gọi khi chưa bật.
- **Chưa tải snapshot ClinVar mới thật.** Cơ chế và test chạy bằng snapshot thứ hai dựng từ snapshot đang có, nên
  `DATA-05` kiểm được số học, nhưng **chưa có bằng chứng trên một file ClinVar thật khác ngày**. Việc tải cần Trọng
  đồng ý (R-6: ghim SHA-256 và ghi `data/README.md` cùng phiên).
- Migration `0009` **đã chạy trên CSDL PostgreSQL thật** của bản Docker: 2.338.863 hàng ClinVar, tạo đúng một
  snapshot `active` ngày 2026-10-12 với `scope = unknown` (lược đồ cũ không lưu scope). Trên **SQLite** nó dựng lại
  bảng, nên với dữ liệu cùng cỡ sẽ tốn thời gian và chỗ trống — sao lưu trước bằng `make backup`.
- Kiểm tay accessibility (4.6, UX-02) vẫn chưa làm, và trang About vừa đổi nên phải kiểm cả mục mới.
- Mục 1.6 có quyết định A + B của Trọng, **GVHD chưa ghi nhận**.
- Còn lại của đợt 3: 3.1, 2.4, 2.5, 5.3. Pha 2 chờ **P-7**; pha 4 chờ **D-S1**.
