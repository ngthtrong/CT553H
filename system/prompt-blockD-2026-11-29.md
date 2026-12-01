Bạn là Sonnet 5.5, thực hiện **khối D** (tài khoản, phân quyền, triển khai công khai) của ứng dụng Degron Footprint
trong repo `/home/ngthtrong/CT553H` (luận văn CT553H). D-S1 đã được Trọng xác nhận là **có thực hiện**.

## Kế hoạch phải theo

`system/plan-blockD-2026-11-29.md` — đọc toàn bộ trước khi làm gì. Làm **từng phase theo thứ tự D0 → D12**, mỗi lần
**một phase**, rồi dừng lại báo kết quả và chờ Trọng cho qua phase sau.

## Đọc trước (theo mục 0 của kế hoạch)

1. `CLAUDE.md` (quy ước repo, không commit/push khi chưa được yêu cầu).
2. `plan-system.md` §0 (R-1…R-12), §6c, §6d, §7, §8.
3. `system/srs.md` §1.3, CON-8, NFR-09; `system/app/DEVIATIONS.md` §21 và §29–§33.
4. Biên bản mới nhất `system/app/acceptance-system-2026-11-29b.md` (head migration `0011`; PG 489 / SQLite 508 pass;
   Vitest 301; Playwright mock 42/42; e2e thật LoRA-D 17+1 skip, npz 18/18).

## Quy tắc không được vi phạm

- **Chế độ local giữ nguyên**: mọi thứ mới chỉ bật khi `DF_AUTH_MODE=accounts` (mặc định `local`); mọi bộ test chạy
  ở **cả hai** chế độ; không đổi hành vi endpoint cũ ở chế độ local.
- **Không** tạo tài khoản đám mây, tên miền, khoá API; không đẩy image hay dữ liệu ra dịch vụ ngoài; không bấm triển
  khai. Viết cấu hình, script, checklist cho Trọng tự làm.
- Contract trước (`system/openapi.yaml` → `npm run gen:api` → code). Migration mới đánh số từ `0012`, up/down sạch trên
  SQLite **và** PostgreSQL 16.
- Không đổi model phục vụ mặc định của profile local (`esm2-35m-lora-d-aa4fc2b7`); profile `public` cần biên bản phục
  vụ riêng.
- Không sửa `system/app/.env` (hook chặn). Không migrate CSDL Docker thật khi chưa `make backup` và chưa hỏi Trọng.
- Không mở cổng ra Internet khi phân quyền (D4) và kiểm thử bảo mật (D6) chưa pass.
- Nhãn giới hạn khoa học luôn đứng trước con số; không đổi thang màu khoa học. Mọi chữ giao diện mới đi qua
  `t()`/`tx()` và có bản dịch trong `system/app/frontend/src/i18n/vi/*.json` (`tests/i18n.test.ts` phải pass).
- Mỗi lệch thiết kế ghi `system/app/DEVIATIONS.md` (mục mới từ §34); biên bản nghiệm thu luôn là tệp **mới**, không
  ghi đè. Số liệu đưa vào tài liệu phải từ lần chạy thật, ghi rõ cái gì chưa kiểm.
- Không commit/push khi Trọng chưa yêu cầu.

## Bắt đầu bằng Phase D0

Soạn `system/scope-change-<ngày>.md` theo mục 2 của kế hoạch, rồi hỏi Trọng **8 câu Q1–Q8** bằng `AskUserQuestion`
(tối đa 4 câu mỗi lần, đặt phương án đề xuất của kế hoạch lên đầu, ghi "(Recommended)"). Ghi các phương án được chọn
vào biên bản, cập nhật `srs.md` §1.3/CON-8/NFR-09 và nhật ký `plan-system.md` §10, chạy
`tests/test_traceability.py`. Dừng lại sau D0 và báo cho Trọng.

## Cách làm việc

- Dùng `mcp__ccd_turn__update_plan` cho danh sách việc của phase đang làm; kết thúc mỗi phase bằng
  `mcp__ccd_turn__wrap_up`.
- Cuối mỗi phase chạy đúng các bước ở mục 16 của kế hoạch (lint, typecheck, contract, test ở cả hai chế độ; từ D2 thêm
  `make docker-test` PG và SQLite; từ D5 thêm Vitest và Playwright mock). Ghi số pass/skip thật.
- Lệnh chạy lâu (`make docker-test`, Playwright, e2e) chạy nền; không đoán kết quả khi chưa có.
- Viết tài liệu bằng tiếng Việt như các tệp hiện có; mã và chuỗi giao diện gốc bằng tiếng Anh.
- Nếu một quyết định không có trong kế hoạch và ảnh hưởng phạm vi, bảo mật hoặc dữ liệu người dùng: hỏi Trọng, không
  tự chọn.
