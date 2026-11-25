# Biên bản nghiệm thu — mục 2.4 lớp chú giải mở rộng — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23c.json](acceptance-system-2026-11-23c.json). Hai biên bản cùng ngày
giữ nguyên: [pha 0 và 3.6](acceptance-system-2026-11-23.md), [3.2 và 3.1](acceptance-system-2026-11-23b.md).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định.
**Migration mới `0010`** — head chuyển từ `0009` sang `0010`.

## 1. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với lượt b |
| --- | --- | --- |
| Backend host, nhanh | **434 pass**, 1 skip, 16 deselected (162 s) | +17 |
| Backend container, PostgreSQL 16 | **431 pass**, 20 skip (389 s) | +17 |
| Backend container, SQLite | **450 pass**, 1 skip (586 s) | +17 |
| Tĩnh backend | ruff sạch; mypy 60 tệp không lỗi; `openapi.yaml` valid | — |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch | — |
| Vitest | **242/242** (28 tệp) | +8 |
| Playwright mock | **42/42** (6,7 phút) | 12 ảnh chuẩn UX-01 cập nhật có chủ đích |
| E2E thật, LoRA-D mặc định | **15 pass**, 1 skip (NF-06) (4,4 phút) | +1 |
| E2E thật, npz mặc định | **16/16** (1,8 phút) | +1 |

**+17 ca backend** = 16 ca `ANN-02…04` trong `tests/test_uniprot_features.py` + 1 ca contract cho endpoint mới.
**+8 ca Vitest** ở `frontend/tests/uniprot-features.test.tsx`. **+1 ca e2e** chạy trên backend thật, sau khi dữ liệu
thật đã nạp. Ngoài ra ca `A11Y-01` và ca axe sẵn có nay bật thêm lớp phủ mới, nên số ca không tăng nhưng phạm vi có.

**12 ảnh chuẩn UX-01 đã cập nhật có chủ đích** và chỉ 12 ảnh đó: trang About (thêm một nguồn) và hai màn kết quả
(thêm nút lớp phủ + dòng ghi công), mỗi màn light/dark × 1440/360. Mười hai ảnh còn lại không đổi.

**Một lỗi lẻ không thuộc mục này.** `tests/test_jobs.py::test_job_listing` hỏng **một lần** trong một lượt host đầy
đủ rồi tự đạt khi chạy riêng và trong cả hai lượt Docker. Nguyên nhân có thật: `backend/api/jobs.py` sắp theo
`(created_at desc, job_id)`, nên hai job tạo trong cùng một tick đồng hồ bị phân định bằng UUID ngẫu nhiên. **Không
sửa trong lượt này**; đã tách thành việc riêng. Số trong bảng trên là của lượt sạch.

## 2. Mục 2.4 đã làm gì

| Phần | Nội dung |
| --- | --- |
| Lược đồ | Migration `0010`, **thuần thêm mới**: `feature_snapshot` (nguồn, `feature_release`, `reference_release`, các loại feature, trạng thái, số đếm), `uniprot_feature` (`(snapshot_id, uniprot_acc, feature_index)`), `feature_protein_excluded` (protein bị bỏ + lý do). Không sửa bảng cũ, không rebuild bảng nào. Up/down sạch trên SQLite **và** PostgreSQL 16 |
| ETL | `step_uniprot_features` đi qua **cùng** cổng hash/giấy phép như mọi nguồn khác; đọc GFF + FASTA 2026_04, so từng chuỗi với chuỗi 2026_03 đang lưu, chỉ nạp phần khớp byte-for-byte. `--features auto/yes/no`, `--features-keep-active`, `--features-activate <id>`, `--features-snapshots` |
| API | `GET /v1/proteins/{acc}/tiles/{n}/features`: feature chồng lấn tile, kèm toạ độ trong protein **và** trong tile, note, evidence, hai release, và một trong bốn trạng thái |
| Snapshot (A-6) | `annotation_snapshot.features` lưu lớp phủ cùng hai release và ghi công; mở lại phân tích cũ không đọc lại bảng hiện hành |
| Giao diện | Nút "UniProt features" + **ghi công đặt cạnh nút** (W-6); lane đánh số cạnh ma trận dùng chung trục vị trí; chú giải dưới ma trận giải nghĩa số lane và nêu hai release; tên feature trong mô tả từng ô và trong thẻ chi tiết; bảng ẩn cho trình đọc màn hình |
| Export | Header CSV có `uniprot_features_state`, `uniprot_feature_release`, `uniprot_reference_release`, `attribution`, và `uniprot_features_reason` khi không so sánh được; JSON mang cả danh sách feature |

## 3. Điểm khoa học quyết định hình dạng mục này

**Feature là release 2026_04; chuỗi tham chiếu của ứng dụng là 2026_03.** Toạ độ một feature chỉ có nghĩa trên đúng
chuỗi nó được chú giải. Vì vậy ETL **so từng chuỗi** và chỉ nạp feature cho protein giống hệt nhau; mọi trường hợp
khác được báo là không nạp. **Không bao giờ tự chỉnh lệch toạ độ.**

Trên dữ liệu thật:

| Số | Giá trị |
| --- | --- |
| Protein trong tham chiếu | 20 431 |
| Protein khớp chuỗi byte-for-byte | **20 428** |
| Đổi chuỗi giữa hai release | 1 (`Q6P5S7`) |
| Không có trong release feature | 2 (`H0UI37`, `O95397`) |
| Feature thuộc 6 loại phục vụ | 163 481 |
| Dòng thuộc loại không phục vụ (Helix, Beta strand, Natural variant…) | 613 206 |
| **Feature bị loại vì nằm ngoài chuỗi phục vụ** | **41** |
| Nạp vào CSDL | **163 440** |

Con số **41** không phải giả định phòng xa: UniProt đặt những feature đó (phần lớn là phosphosite) trên **isoform**
chứ không trên chuỗi chuẩn, nên chúng rơi ra ngoài chuỗi đang phục vụ. Chúng bị **loại và đếm**, không cắt về
residue cuối — cắt sẽ đặt một phosphosite lên một residue không mang nó.

Ba protein không so sánh được được **ghi tên kèm lý do** trong `feature_protein_excluded`, nên giao diện trả
`sequence_not_comparable` thay vì vẽ một lớp rỗng. Bốn trạng thái được giữ tách bạch: không so sánh được / tile này
không có feature loại đó / nguồn chưa nạp trong bản triển khai / chuỗi gõ tay không có ánh xạ. **Không dùng danh
sách rỗng để nói bất kỳ điều nào trong ba điều đầu.**

## 4. Nạp dữ liệu thật vào CSDL Docker

Đã `make backup` trước (`.data/backups/backup-20261123T085014Z`, 68,6 MB, schema 0010). Chạy với
**`--clinvar-scope none`**: snapshot ClinVar đang phục vụ có scope `unknown` (do migration `0009` tạo từ các hàng
có sẵn), nên một lượt ETL mặc định sẽ dựng snapshot thứ hai 2,3 triệu hàng với scope `in-tiles` **và kích hoạt nó**,
tức đổi thứ bản triển khai đang phục vụ. Bước feature không cần điều đó. Toàn bộ lượt chạy 41,5 s.

Kiểm trực tiếp trên bản triển khai thật sau khi nạp: `P04637` tile 5 trả các region đúng vị trí, `A6NMZ7` tile 28
trả domain `VWFA 4`, và `Q6P5S7` — đúng protein đổi chuỗi — trả `sequence_not_comparable`.

## 5. Chưa kiểm

- **Chưa kiểm tay accessibility** (4.6 / UX-02) sau lượt này; màn kết quả vừa thêm một nút, một track và một chú giải.
- **Chưa có release feature thứ hai thật.** `ANN-04f` kích hoạt một snapshot thứ hai **dựng bằng tay**, nên quy tắc
  A-6 có bằng chứng, còn hai release UniProt thật khác nhau thì chưa.
- **Chưa đo ảnh hưởng tới thời gian đáp ứng.** Lớp phủ là một request riêng; NF-01/NF-06 không đo lại cho nó.
- **gnomAD chưa nạp** (giấy phép chưa rõ, R-6) và ELM/MetaDegron vẫn bị chặn, nên phần "tần suất biến thể quần thể"
  của plan 2.4 **không được phủ**.
- 41 feature bị loại được mô tả bằng cách **đọc lại file GFF**, không bằng một test tự động.
- **`/security-review` vẫn chưa chạy lại** trên diff của các lượt sau pha 0.
- Đợt 3 còn 2.5 và 5.3; pha 2 chờ **P-7**, pha 4 chờ **D-S1**.
