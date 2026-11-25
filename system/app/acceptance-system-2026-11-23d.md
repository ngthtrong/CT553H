# Biên bản nghiệm thu — mục 2.5 xem cấu trúc 3D — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23d.json](acceptance-system-2026-11-23d.json). Ba biên bản cùng ngày
giữ nguyên: [pha 0 và 3.6](acceptance-system-2026-11-23.md), [3.2 và 3.1](acceptance-system-2026-11-23b.md),
[2.4](acceptance-system-2026-11-23c.md).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định.
**Không có migration mới** — head vẫn `0010`; cấu trúc là **tệp**, không phải bảng (db-design §10h).

## 1. Hai quyết định mà plan để ngỏ

### 1.1 Viewer: **3Dmol.js 3.0.0 (BSD-3)**, và **không phải nới CSP**

Plan ghi "chốt sau khi kiểm CSP". Đã kiểm bằng cách đọc mã của cả hai thư viện:

| | 3Dmol.js 3.0.0 | Mol\* 5.13.1 |
| --- | --- | --- |
| WebAssembly | **không có dòng nào** | `WebAssembly.instantiateStreaming` trong bundle viewer |
| Worker | chỉ `SurfaceWorker` tạo từ blob URL; `GLViewer` tự chuyển sang tính đồng bộ khi không có — và ứng dụng này **không vẽ surface** | — |
| Kích thước gói | 16 MB giải nén | **99 MB** giải nén |
| Giấy phép | BSD-3-Clause | MIT |

Nên CSP giữ nguyên `script-src 'self'`, **không** `unsafe-eval`, **không** `wasm-unsafe-eval`, không `blob:`.
Điều khoản rủi ro của mục 2.5 ("nếu phải nới CSP thì cân nhắc bỏ tính năng") **không kích hoạt**. Đã dựng một model
thật 2 MB trong Chromium với policy thật: **0 vi phạm CSP, 0 lỗi trang**. Test `SEC-03` sẵn có cũng sẽ bắt nếu ai đó
nới: biểu thức của nó loại cả chuỗi `'wasm-unsafe-eval'` vì có chứa `unsafe-eval`.

**Kích thước bundle** (rủi ro thứ hai plan nêu): thư viện nằm ở **chunk riêng** 628 kB (183 kB gzip), nạp bằng
`import()` khi người đọc mở khung xem. Bundle chính 551 kB (174 kB gzip) **không đổi** — trang kết quả không tải
thư viện.

### 1.2 Nguồn dữ liệu: **cả hai đường** (Trọng chọn)

- **Tải sẵn:** `etl/fetch_alphafold.py` → `data/raw/alphafold-2026-11-23/`, **164/176 protein** có nhãn đo,
  **25,9 MB** `.cif.gz`, ghim SHA-256 của cả bản gốc lẫn bản nén.
- **Theo yêu cầu:** `DF_ALPHAFOLD_FETCH` **tắt mặc định**; khi bật, mỗi request chỉ gửi **một accession** và tên
  chương trình chung, từ chối mọi thứ không phải accession và từ chối cả model được chỉ tới một host khác.

## 2. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với lượt c |
| --- | --- | --- |
| Backend container, PostgreSQL 16 | **452 pass**, 20 skip (379 s) | +21 |
| Backend container, SQLite | **471 pass**, 1 skip (878 s) | +21 |
| Tĩnh backend | ruff sạch; mypy 62 tệp không lỗi; `openapi.yaml` valid | — |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch | — |
| Vitest | **251/251** (30 tệp) | +9 |
| Playwright mock | **42/42** (6,4 phút) | 12 ảnh chuẩn UX-01 cập nhật có chủ đích |
| E2E thật, LoRA-D mặc định | **16 pass**, 1 skip (NF-06) (3,9 phút) | +1 |

**+21 ca backend** = 19 ca `VIZ-05`/`VIZ-06` trong `tests/test_structures.py` + 2 ca contract cho hai endpoint mới.
**+9 ca Vitest** ở `frontend/tests/structure.test.tsx`. **+1 ca e2e thật** dựng model 2 MB dưới CSP thật. Ngoài ra
`A11Y-01` và vòng quét axe nay **mở khung xem**, nên khung xem nằm trong phạm vi các ca accessibility sẵn có.

## 3. Quy tắc khoa học — giống 2.4, nhưng hậu quả nặng hơn

Một số thứ tự residue chỉ có nghĩa trên đúng chuỗi nó được gán. Với lớp chú giải, sai nghĩa là chú thích lệch; với
**một dải ribbon có màu**, sai nghĩa là một hình ảnh rất thuyết phục nhưng đặt màu lên sai residue.

Nên: chỉ phục vụ model **phủ toàn bộ** protein và có chuỗi **trùng byte-for-byte** với chuỗi đang phục vụ. Manifest
lưu SHA-256 của chuỗi đó, và API **kiểm lại khi trả lời**, nên nạp lại tham chiếu không thể âm thầm làm model lệch.
`VIZ-05c` chứng minh: manifest ghi `usable` nhưng chuỗi khác → **không phục vụ gì cả**.

Năm trạng thái giữ tách bạch, mỗi trạng thái một câu riêng: chưa chuẩn bị ở máy này / AlphaFold không có /
chỉ dự đoán theo fragment / dựng trên chuỗi khác / bản triển khai không có kho. **Danh sách rỗng không được dùng để
nói bất kỳ điều nào trong số đó.**

Trên dữ liệu thật:

| Số | Giá trị |
| --- | --- |
| Protein yêu cầu | 176 |
| Model dùng được | **164** |
| AlphaFold không có | 9 |
| Chỉ có fragment (4 600–6 900 aa) | 3 (`Q86UP3`, `Q8TD57`, `Q8WXH0`) |
| pLDDT tổng thể: min / trung vị / max | 35,7 / **76,6** / 97,8 |
| **Model có pLDDT tổng thể < 70** | **54/164** |

Con số cuối là lý do nhãn "vùng pLDDT < 70 là không tin cậy" được đặt **trên** khung xem và hiện ngay cả khi chưa mở.

## 4. Ba lỗi chỉ phát hiện khi nhìn ảnh dựng

1. **Model dựng ra toàn màu xám.** Effect tô màu đọc `viewer.current` — một **ref**, được gán bên trong một
   `import()` bất đồng bộ — nên nó chạy một lần khi chưa có viewer rồi không bao giờ chạy lại. Đã thêm state `ready`.
2. **Tô theo pLDDT không có tác dụng.** Dải màu chọn bằng `properties: {b: {gte: n}}`, không phải cách 3Dmol chọn
   B-factor. Cả hai chế độ nay dùng **một `colorfunc`**.
3. **Script tải loại nhầm gần hết bộ.** API trả thêm một entry cho **mỗi isoform**; bản đầu đọc "nhiều entry" thành
   "fragment" và loại protein. Bắt được ngay ở lượt thử 3 protein đầu.

**Không test nào bắt được (1) và (2):** test đơn vị kiểm `residueColors` — vốn vẫn đúng — và jsdom không có WebGL.
Ca e2e nay có kiểm canvas được vẽ, nhưng thứ thực sự bắt được hai lỗi này là **xem ảnh chụp**.

## 5. Một lỗi có sẵn, không thuộc mục này

`POST /v1/projects` với tên chứa ký tự **NUL** đi thẳng xuống PostgreSQL và trả **503** (IntegrityError) thay vì
**422**. Ca fuzz contract bắt được, làm hỏng cổng PG một lần ở lượt này và một lần ở lượt c. Tái hiện:

```bash
curl -s -X POST http://127.0.0.1:8080/v1/projects -H 'Content-Type: application/json' --data-binary $'{"name": "a\u0000b"}'
```

**Chưa sửa trong lượt này**, đã tách thành việc riêng. Số trong bảng §2 là của lượt chạy lại sạch.

## 5b. Hai lượt chạy bị bỏ, và vì sao

- **Lượt SQLite đầu báo 1 ca hỏng.** Nguyên nhân là **hai container test chạy cùng lúc**: một lượt `nohup` của tôi
  không chết khi vỏ bọc của nó thoát. Không xác định được ca nào vì chỉ giữ phần đuôi log. Đã dừng lượt thừa và
  chạy lại một mình: **471 pass, 1 skip, 0 fail**.
- **Lượt Vitest đầy đủ đầu tiên sau khi cài `3dmol` báo 15 ca hỏng ở 9 tệp.** Vite phải tối ưu dependency mới ngay
  trong lượt đó, đẩy vài tệp test trang vượt ngưỡng 40 s — đúng cái bẫy đã ghi trong bàn giao 23/11. Mọi lượt sau
  đều **251/251**; số trong bảng là của lượt chạy nguội đã ấm cache.

Cả hai đều là nhiễu hạ tầng, không phải lỗi mã; ghi lại vì một con số "hỏng rồi tự hết" mà không có lời giải thích
thì không dùng làm bằng chứng được.

## 6. Chưa kiểm

- **Chưa kiểm tay accessibility** (4.6 / UX-02) sau lượt này. Vòng quét axe có mở khung xem và sạch, nhưng đó
  **không** thay cho một lượt kiểm bằng trình đọc màn hình trên một canvas 3D.
- **Chỉ chạy trên Chromium.** Ma trận trình duyệt (`NF-08`) không mở khung xem, nên chưa có bằng chứng WebGL trên
  Firefox và WebKit.
- **Chưa đo ảnh hưởng tới thời gian/bộ nhớ**: `NF-01`/`NF-06` không đo lại với một model 2 MB đã nạp.
- **Đường tải theo yêu cầu chỉ có bằng chứng đơn vị**: `DF_ALPHAFOLD_FETCH` vẫn tắt, dịch vụ đang chạy chưa hề tải
  model nào qua mạng.
- 12 protein không dùng được được mô tả từ manifest do chính script ghi, **không** bằng một lượt kiểm độc lập.
- **`/security-review` vẫn chưa chạy lại** trên diff của các lượt sau pha 0.
- Đợt 3 còn **5.3**; pha 2 chờ **P-7**, pha 4 chờ **D-S1**.
