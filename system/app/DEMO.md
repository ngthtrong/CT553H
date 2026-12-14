# Kịch bản demo trực tiếp ~3 phút (bảo vệ luận văn 15/12/2026)

Cập nhật 14/12/2026 theo `presentation/outline.md` §5 và một lượt chạy thử trên stack thật. Bản 17/11 dùng
`make dev-api` + `npm run dev` và tên "cổng R3"; bản này dùng stack Docker chuẩn ở chế độ `accounts`, còn luận văn gọi
cổng là *two-tier domain gate*. Nói ngay câu đầu: **đây là công cụ phần mềm trên một benchmark development, không phải
kiểm chứng sinh học.**

## Chuẩn bị (tối 14/12 và kiểm lại sáng 15/12)

1. Khởi động stack: `make -C system/app docker-up`, rồi chờ 4 container healthy (`docker ps`). Mặc định là LoRA-D
   (`esm2-35m-lora-d-aa4fc2b7`), chế độ `accounts`, giao diện ở `http://127.0.0.1:8080`.
2. Chuẩn bị dữ liệu và làm nóng cache (sau mỗi lần container `api` khởi động lại thì chạy lại):

   ```bash
   cd system/demo-video && DEMO_EMAIL=<tài khoản trình diễn> DEMO_PASSWORD=<mật khẩu> node live-check.mjs prepare
   ```

   Lệnh này chỉ thêm, không xoá: tạo project "Demo bảo vệ 15/12" nếu chưa có, lưu phân tích A6NMZ7 tile 28 bằng model
   mặc định, chạy job PTEN bằng ridge hiệu chuẩn `m3-ext4.0-platt-v1`, rồi gọi dự đoán tile 28 để cache giữ kết quả.
   Không truyền `DEMO_EMAIL` thì lệnh dùng tài khoản thử `e2e@localhost` (`~/.config/degron-footprint/e2e.env`).
3. Chạy thử cả luồng (không cần màn hình; mỗi lần chạy lưu thêm một phân tích vào project):

   ```bash
   cd system/demo-video && DEMO_EMAIL=<…> DEMO_PASSWORD=<…> node live-check.mjs walk
   ```

   Kết quả: `system/demo-video/.work/live/<thời điểm>/report.json` và 13 ảnh chụp. `DEMO_LANG=en` để chạy bằng giao diện tiếng Anh.
4. Trình duyệt trình chiếu: một cửa sổ khoảng 1440 × 900, theme sáng, không có tab thừa, đã đăng nhập, đã chọn ngôn ngữ.
   Ở trình duyệt này, bấm **Bỏ qua hướng dẫn** một lần, nếu không thì thẻ "Bắt đầu · bước 1/4" sẽ chiếm nửa màn Phân tích mới.
5. Dự phòng: ảnh màn hình ở [docs/screenshots/light/](docs/screenshots/light/) và ảnh của lượt chạy thử. Video 13/12
   (`system/demo-video/degron-footprint-demo.mp4`, quay trên stack demo riêng) chỉ được dùng nếu Trọng quyết định dùng
   clip; bản 17/11 đã bỏ clip dự phòng.

## Luồng trên sân khấu

| Thời điểm | Thao tác | Câu nói chính |
| --- | --- | --- |
| 0:00 | (Màn hình đang ở trang chủ, đã đăng nhập) | Công cụ phần mềm trên benchmark development, không phải kiểm chứng sinh học |
| 0:10–0:50 | **Phân tích mới** → *Chọn protein* → gõ `A6NMZ7` → chọn COL6A6 → bản đồ 98 tile → bấm tile **28** | Mỗi ô có nhãn miền bằng ký hiệu và chữ, không chỉ bằng màu (trong miền, ngoài miền, đo không tin cậy, chưa biết). Tile 28: residue 622–649, trong miền (đo được), PSI 1.88 |
| 0:50–1:40 | **Dự đoán tile này** → hộp thoại "Mô hình này chậm" → **Vẫn chạy** → kết quả hiện ngay vì cache đã có | Thứ tự trên trang: miền → **cảnh báo** → nhãn bằng chứng → ma trận 28 × 19 → cột Footprint. Cảnh báo đứng trước điểm số: tile này nằm trong dữ liệu huấn luyện nên điểm không phải ước lượng ngoài mẫu |
| 1:40–2:20 | **Lưu vào dự án** → chọn "Demo bảo vệ 15/12" → **Lưu** → trang phân tích đã lưu | Lưu là hành động chủ động. Bản chụp giữ model, cổng và chú giải của ngày lưu, không tính lại. Các tab: So sánh, Mô hình khác, Ứng viên, ClinVar và chú giải |
| 2:20–3:00 | **Dự án** → "Demo bảo vệ 15/12" → mở job PTEN (đã chạy sẵn bằng ridge hiệu chuẩn) → cuộn tới "Footprint dọc theo protein"; còn giờ thì mở **Mô hình & bằng chứng** | 403 residue, 17 cửa sổ, đoạn 397–403 không có cửa sổ đầy đủ. Job ra **Một phần**: 15 cửa sổ được chấm, cổng miền từ chối 2. Job chạy ở worker riêng, tắt trình duyệt vẫn chạy tiếp |

Không chấm tile mới hay chạy job protein bằng LoRA-D trên sân khấu: trên máy này một tile LoRA-D mất khoảng 52 s khi
chưa có cache (`[ĐO]` 14/12). Nếu cache mất (container `api` khởi động lại) mà không kịp chạy `prepare`, bỏ bước
"Dự đoán" và mở thẳng phân tích đã lưu từ project: trang đó đọc bản chụp, không tính lại.

## Chỗ dễ bị hỏi khi nhìn màn hình

- *Ô chọn model ghi "Đo khoảng 53,8 s mỗi tile trên máy này", luận văn ghi 39,1 s?* Ô chọn hiện số đo trên chính máy
  đang chạy; số trong luận văn là phép đo riêng ghi trong báo cáo. Cả hai đều cho thấy LoRA-D chậm hơn ridge hai bậc độ
  lớn, vì vậy job dài dùng ridge.
- *"Cửa sổ không chấm được: không có" nhưng có 2 cửa sổ bị từ chối?* Mục đó chỉ đếm cửa sổ có ký tự không chuẩn. Hai
  cửa sổ bị từ chối là do cổng miền và hiện thành ô nét đứt trong biểu đồ footprint và trong bảng cửa sổ.
- *Vì sao một số tile huấn luyện bị từ chối?* Cổng xếp 11/176 tile huấn luyện vào "ngoài miền" theo PSI của sàng; đó là
  hệ quả của cổng (độ chính xác in-domain 0,934), không phải lỗi (`DEVIATIONS.md` §7).
- *Đã triển khai chưa?* Chưa. Chỉ có stack local; cấu hình công khai đã cài và kiểm thử nhưng chưa triển khai.
- *Kết quả có độc lập không?* Không: T đã được khảo sát trước, kết quả trên T là post-hoc transfer.

## Lượt chạy thử 14/12/2026

`[ĐO]` Stack `degron-footprint` dựng lại bằng `make docker-up` (api khởi động 03:17Z; frontend và backend không có thay đổi chưa commit so với `68d97363`), schema
`0013`, 3 model đang phục vụ. Tài khoản thử `e2e@localhost`, project `a440e48e-a342-41a9-a04a-11a80ef7f638`.

- `prepare`: lưu phân tích A6NMZ7 tile 28 bằng LoRA-D 52 s (chưa có cache); job PTEN bằng `m3-ext4.0-platt-v1` 4,1 s,
  trạng thái `partial` (15 thành công, 2 bị từ chối, 0 lỗi); dự đoán tile 28 sau đó 0,1 s.
- `walk`: 13/13 bước đạt cả với giao diện tiếng Việt và tiếng Anh. Thời gian máy của cả luồng khoảng 4 s; thời lượng
  3 phút là thời gian nói. Hộp thoại "Mô hình này chậm" vẫn hiện dù có cache. Lỗi duy nhất ghi được là 401 của
  `/v1/auth/me` trên trang đăng nhập, đúng thiết kế cho khách chưa đăng nhập.
- Lượt đầu (trước khi đặt cờ hướng dẫn và ngôn ngữ) hỏng ở bước tìm protein vì tài khoản thử mở giao diện tiếng Anh;
  script đã đổi sang nhận nhãn cả hai ngôn ngữ.

Đây là lượt chạy thử thao tác, không phải nghiệm thu hay số đo hiệu năng mới.

### Sửa breadcrumb (14/12, sau lượt chạy thử)

Trước khi sửa, mục thứ hai của breadcrumb ở bốn trang (phân tích đã lưu, job, so sánh mô hình, bộ dữ liệu) dùng nhãn
chung "Project". Vì tiếng Việt dịch cả "Projects" và "Project" thành "Dự án", breadcrumb hiện "Dự án / Dự án / …".
Đã sửa để hiện tên dự án (thành phần `ProjectName` trong `frontend/src/components/workspace.tsx`, dùng chung cache
`['project', id]` với trang dự án; khi đang tải hoặc không đọc được thì vẫn hiện "Dự án").

`[ĐO]` Kết quả kiểm tra:

- `tsc` và ESLint sạch.
- Vitest toàn bộ: 360/361. Ca hỏng là `result-review` UX-17, hết thời gian chờ 40 s khi máy đang tải; chạy lại riêng
  tệp đó thì 5/5 đạt. Ca này không dùng các trang vừa sửa.
- Thêm một test breadcrumb cho phân tích đã lưu và job; năm tệp test liên quan đạt 48/48.
- Chỉ build lại ảnh web và khởi động lại container `web` (`--no-deps`). API không khởi động lại nên cache vẫn còn.
  Ảnh cũ được gắn tag `degron-footprint/web:pre-crumb-20261214` để có thể quay lại.
- `walk` sau khi sửa đạt 13/13 bằng cả tiếng Việt và tiếng Anh; script chờ tên dự án xuất hiện trong breadcrumb ở bước
  phân tích đã lưu và bước job.

Nếu cần quay lại ảnh web cũ:

```bash
cd system/app && docker tag degron-footprint/web:pre-crumb-20261214 degron-footprint/web:latest && docker compose up -d --no-deps --no-build web
```
