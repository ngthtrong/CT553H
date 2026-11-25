# Biên bản nghiệm thu — nhóm 10, sửa theo lượt dùng thử — 24/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-24.json](acceptance-system-2026-11-24.json). Bốn biên bản ngày 23/11
giữ nguyên: [pha 0 và 3.6](acceptance-system-2026-11-23.md), [3.2 và 3.1](acceptance-system-2026-11-23b.md),
[2.4](acceptance-system-2026-11-23c.md), [2.5](acceptance-system-2026-11-23d.md).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định.
**Không có migration mới** — head vẫn `0010`. Có **một thay đổi contract**: `GET /v1/projects` thêm `q` và `sort`.

## 1. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với 23/11 (`-23d`) |
| --- | --- | --- |
| Backend host, nhanh | **461 pass**, 1 skip, 16 deselected (176 s) | +6 |
| Backend container, PostgreSQL 16 | **458 pass**, 20 skip (385 s) | +6 |
| Backend container, SQLite | **477 pass**, 1 skip (603 s) | +6 |
| Tĩnh backend | ruff sạch; mypy 62 tệp không lỗi; `openapi.yaml` valid | — |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch | — |
| Vitest | **274/274** (30 tệp) | +23 |
| Playwright mock | **42/42** (6,6 phút) | 20/24 ảnh chuẩn làm mới |
| E2E thật, LoRA-D mặc định | **16 pass**, 1 skip (NF-06) | không đổi số ca |

**+6 ca backend** = `HIST-05` (5 ca) + 1 ca contract cho hai tham số mới. **+23 ca Vitest** = `UX-16` (10),
`UX-15` (4), `ANN-05` (3), `HIST-04` (2), `HIST-05` (3), `UX-14` (1).

## 2. Sáu mục đã làm gì

| # | Nội dung |
| --- | --- |
| 10.1 | Glyph `●` `▨` `◌` `○` vẽ trong từng ô tile, đúng như legend hứa. `aria-hidden` vì nhãn nút đã nói trạng thái — nếu không, trình đọc màn hình đọc hai lần |
| 10.2 | Tạo dự án **trong** hộp thoại lưu; dự án mới được chọn sẵn nên lưu được ngay. Focus đặt bằng ref sau khi người dùng bấm, **không** dùng `autoFocus` (quy tắc a11y của repo từ chối prop này) |
| 10.3 | Thẻ chi tiết ô thêm residue trong protein (`G10R at position 10 (residue 631)`), percentile trong tile và so với trung bình 19 thay thế cùng vị trí, và ClinVar/UniProt **kể cả khi lớp đang tắt** |
| 10.4 | `GET /v1/projects` thêm `q` (khớp tên, **theo nghĩa đen**) và `sort` (`updated` mặc định / `name` / `analyses`), lọc và sắp xếp **ở CSDL** |
| 10.5 | Feature phủ trọn tile → một dòng tóm tắt dưới ma trận; chỉ vẽ band cho feature chiếm một phần tile |
| 10.6 | `Explain` gấp bốn giải thích dài vào "?"; gộp hai dòng ghi công; sửa lớp `.label` |

## 3. Hai lỗi có thật, tìm được bằng cách đo và nhìn

**`.label` chưa bao giờ có luật CSS.** Không một stylesheet nào định nghĩa lớp này, nên **12 banner ở 7 tệp** in
"WarningThis tile…", "ErrorSomething went wrong", "Not scored…". Sửa CSS là **chưa đủ**: `innerText` vẫn nối hai từ
nên trình đọc màn hình đọc "WarningThis" thành một từ. Phải thêm cả `{' '}` vào JSX. Tìm ra khi **đo** chữ trên
trang, không phải khi đọc mã.

**Lớp UniProt: dữ liệu đúng, hiển thị sai mục đích.** Một band chỉ có nghĩa khi nó **chỉ ra được vị trí**. Trên dữ
liệu thật, `P04637` tile 10 trả 5 feature thì **cả 5** là Region phủ trọn tile, và tile 11 trả 7 thì 4 phủ trọn —
vẽ ra những dải full-height chồng nhau không nói gì về tile, lại lấn át Modified residue / Cross-link / Motif. Sau
khi sửa, tile 11 còn **3 band** đúng ở vị trí 1–6, 11–18, 26–28; bốn Region kia được gọi tên trong một dòng. Bảng
ẩn cho trình đọc màn hình vẫn giữ **đủ** feature, nên không mất dữ liệu.

## 4. Mức giảm chữ: 30 %, không phải 33 %

Đo bằng tổng số ký tự văn mô tả hiển thị ở **trạng thái mặc định** của trang kết quả: **1358 → 947 (−30 %)**.
Tiêu chí ban đầu là một phần ba. Phần còn lại **là chữ bắt buộc**:

| Khối | Ký tự | Vì sao giữ |
| --- | --- | --- |
| Cảnh báo tile trong tập huấn luyện | 111 | W-2 |
| Nhãn evidence + event | 141 | W-5, R-1 (đứng trước số) |
| Ghi công ClinVar + UniProt | 144 | W-6, FR-18, FR-66 |
| Disclaimer trong khối provenance | 108 | `ui-design.md` §200 ghi "always visible" |
| Dòng chân trang toàn ứng dụng | 123 | Tuyên bố mức ứng dụng |

Cộng **627/947**. Phần **được phép** rút đã giảm từ ~645 xuống ~234 ký tự, tức **−64 %**. Ép thêm chỉ còn cách bỏ
một câu bắt buộc, nên dừng lại và ghi con số thật thay vì sửa tiêu chí cho khớp.

## 5. Một điều về ảnh chuẩn đáng ghi

Ngưỡng `maxDiffPixelRatio: 0.002` khiến thay đổi glyph ở 1440 px **không vượt ngưỡng**, nên ảnh chuẩn cũ vẫn "pass"
trong khi đã lệch so với mã. Đã làm mới bằng `--update-snapshots=all`: **20/24 ảnh** đổi (4 ảnh model card không
đổi). Ảnh chuẩn phải là ảnh của mã hiện tại, không phải ảnh đủ giống.

## 6. Chưa kiểm

- **Chưa kiểm tay accessibility** (4.6 / UX-02). Vòng quét axe sạch và `UX-16` kiểm bàn phím cho popover, nhưng đó
  không thay cho một lượt kiểm bằng trình đọc màn hình thật — nhất là với `Explain`, thứ vừa thêm 4 chỗ gấp mới.
- **Chưa đo lại hiệu năng trang dự án** với số lượng dự án lớn; `q`/`sort` chạy ở CSDL nhưng chưa có chỉ mục riêng
  cho `name`, và chưa đo với vài nghìn dự án.
- **`sort=analyses`** dùng subquery đếm cho mỗi hàng; đúng nhưng chưa đo trên dữ liệu lớn.
- Mức giảm chữ đo ở **trang kết quả** với dữ liệu mock; chưa đo trên các màn khác.
- **`/security-review` vẫn chưa chạy lại** trên diff của các lượt sau pha 0.
- Đợt 3 còn **5.3** (song ngữ); pha 2 chờ **P-7**, pha 4 chờ **D-S1**.
