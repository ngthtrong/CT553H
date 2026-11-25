# Biên bản nghiệm thu — pha 0 và mục 3.6 — 23/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-23.json](acceptance-system-2026-11-23.json). Biên bản trước giữ nguyên
([18/11 lượt 1](acceptance-system-2026-11-18.md), [lượt 2](acceptance-system-2026-11-18b.md),
[đóng đợt 1–2](acceptance-system-2026-11-18c.md), [lượt giao diện 22/11](acceptance-system-2026-11-22.md)).

Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng G3, không đổi model phục vụ mặc định.
**Không có migration mới** — head vẫn `0008`.

Phạm vi: pha 0 của [thứ tự đề xuất](../remaining-work-2026-11-22.md) §N (H-1 rà bảo mật, H-2 hook, H-3 truy vết,
H-6 golden sample, `srs.md` lên v0.3) và **mục 3.6** gói dự án xuất/nhập.

## 1. Kết quả kiểm thử `[ĐO]`

| Nhóm | Lệnh | Kết quả |
| --- | --- | --- |
| Backend host, nhanh | `pytest -m "not slow and not realdata"` | **390 pass**, 1 skip, 15 deselected (135 s) |
| Backend container, PostgreSQL 16 | `make docker-test` | **387 pass**, 19 skip (267 s) |
| Backend container, SQLite | `make docker-test DF_TEST_BACKEND=sqlite` | **406 pass** (505 s) |
| Tĩnh backend | `make lint`, `make typecheck`, `make contract` | ruff sạch; mypy **59 tệp** không lỗi; `openapi.yaml` valid |
| Tĩnh frontend | `tsc --noEmit`, `eslint .`, `check:api` | sạch; kiểu sinh khớp contract |
| Vitest | `npx vitest run` | **227/227** (25 tệp, 110 s) |
| Playwright mock | `npx playwright test` | **42/42** (6,5 phút), gồm axe hai theme, UX-01, NFR-12 ba trình duyệt, 360 px |
| E2E thật, LoRA-D mặc định | `make docker-e2e` | **14 pass**, 1 skip (NF-06) (4,1 phút) |
| E2E thật, npz mặc định | `make docker-e2e` | **15/15** (1,8 phút) |

Tăng so với mốc 22/11: backend container PG 353 → **387** và SQLite 372 → **406**, cả hai **+34** = `SEC-06` 4 +
`TRACE` 5 + `GOLD` 10 + `DATA-06…08` 13 + 2 ca contract cho hai endpoint mới; backend host nhanh 375 → **390** (+15,
không gồm các ca `slow`/`realdata`); Vitest 223 → **227** (+4); Playwright 41 → **42** (+1 ca round trip gói dự án
trong trình duyệt thật).

Image `degron-footprint/backend:1` (WITH_LORA=1) và `degron-footprint/web` dựng lại trước khi kiểm. Lượt npz đổi mặc
định bằng biến môi trường; **`.env` không bị sửa** và mặc định đã trả về `esm2-35m-lora-d-aa4fc2b7` sau khi đo (xác
nhận qua `/healthz`).

## 2. Theo mục

| Mục | Kết quả |
| --- | --- |
| **H-1** rà bảo mật | Chạy lần đầu trên dự án. Một lỗ **phân quyền** mức cao ở profile `vps`: sau một proxy công khai, mọi địa chỉ ứng dụng thấy được đều là địa chỉ riêng, nên allow-list của trang quản trị nhận mọi request từ Internet — `/v1/admin/status` lộ trạng thái instance và `POST /v1/admin/registry/reload` là hành động đổi trạng thái, không có xác thực nào (CON-8). Đã sửa bằng cách chặn `/v1/admin*` tại biên Caddy (403 **trước** `reverse_proxy`), kèm 4 ca `SEC-06` đọc `docker-compose.yml`. Profile này được ghi trong tài liệu nhưng **chưa từng triển khai**, nên không có gì bị lộ trên thực tế. Mọi mục khác trong rà soát sạch — xem [DEVIATIONS §21](DEVIATIONS.md) |
| **H-2** hook | `.claude/settings.json` + `.claude/hooks/`: chặn sửa `data/raw/`, `output/official/`, `system/app/.env` và **phép gán** `DF_DEFAULT_MODEL_ID` từ code/test; `ruff`/`tsc` chạy sau mỗi lần sửa (async). Kiểm 8 payload và kiểm hook **chặn thật** |
| **H-3** truy vết | `TRACE-01…05` (`tests/test_traceability.py`): mọi FR/NFR có test, mọi test id được dẫn đều có định nghĩa, mọi yêu cầu test-plan dẫn đều tồn tại, mọi use case được nhắc đều tồn tại, phạm vi ở header khớp SRS. Tìm thêm hai lỗ **NFR-12** và **NFR-17** ghi văn xuôi thay vì test id → thêm `NF-08` và `COV-01` |
| **H-6** golden sample | `GOLD-01…04` (10 ca): tile train được nói rõ, ngoài miền bị chặn **không có ô nào**, override bị đánh dấu "unsupported", đo không tin cậy luôn cảnh báo, miền *dự đoán* không hiện như đo được, đúng 28 × 19 ô không-WT khớp chuỗi tile, mọi kết quả mang domain/event/evidence/hash/disclaimer |
| **srs.md v0.3** | UC-11…13, FR-37…59 (nhãn **V3**), NFR-21…24, CON-9…11, R-7…10; §1.2 nói rõ registry hai model và mặc định do biên bản quyết định; §2.3 cập nhật cổng R3 đã tích hợp. Truy vết hai chiều không còn ID lệch |
| **3.6** gói dự án | `GET /v1/projects/{id}/package`, `POST /v1/projects/package` (`api/package.py`). Gói gồm manifest (hash từng mục, schema revision, code version, model id + weights hash), project, analyses + cells, jobs + items, datasets committed + observations + **tệp gốc**, comparisons. **Không mang trọng số.** Nhập kiểm manifest và schema **trước**, rồi luôn tạo dự án mới và sinh lại mọi id. `DATA-06…08` 13 ca backend, 4 ca Vitest, 1 ca Playwright round trip. Giao diện: nút Export/Import project; hộp thoại nói rõ luôn tạo dự án mới và không mang trọng số. [DEVIATIONS §23](DEVIATIONS.md), [db-design §10e](../db-design.md) |

## 3. Hai lỗi do chính các test mới bắt được

Ghi lại vì chúng là lý do viết các test đó:

1. **`TRACE-05`** bắt tôi quên cập nhật phạm vi FR ở header `test-plan.md` sau khi thêm FR-58/59 — đúng loại sai sót
   mà việc đối chiếu bằng tay bỏ sót.
2. **Test contract** (`test_api50_contract`) bắt mã lỗi `INVALID_PACKAGE` chưa có trong enum `ErrorCode` của
   `openapi.yaml`: contract-first hoạt động đúng như mong đợi — mã mới phải khai báo trước.

Ngoài ra, viết `GOLD-02d` sửa một giả định sai của tôi: docstring `minidata` gọi tile 5 của P12345 là "unknown", đúng
ở thời điểm **trước** khi tích hợp cổng R3; nay nó là `predicted_in_domain`.

## 4. Chưa kiểm / chưa làm

- **Kiểm tay accessibility (4.6, UX-02)** vẫn chưa làm; ba bảng trong `a11y-manual-2026-11-18.md` còn trống và nay
  phải kiểm trên bố cục mới sau V-1…V-5.
- Luồng round trip gói dự án **không kiểm được bằng Vitest**: môi trường jsdom + undici gửi phần file rỗng. Ca
  Playwright trong trình duyệt thật là bằng chứng duy nhất cho luồng thành công ở tầng giao diện.
- Mock API **không dựng zip thật**: nó trả một payload JSON dán nhãn `application/zip` và chỉ đọc lại thứ do chính nó
  tạo. Định dạng gói thật chỉ có bằng chứng ở tầng backend.
- Mục 1.6 có quyết định phương án A + B của Trọng ngày 22/11 và đã triển khai; **GVHD chưa ghi nhận**.
- Các mục đợt 3 còn lại: 3.2, 3.1, 2.4, 2.5, 5.3. Pha 2 (báo cáo) chờ **P-7**; pha 4 (triển khai, phân quyền) chờ
  **D-S1**.
- 1.4 bước c (ONNX) và d (GPU) chưa làm; `.env` vẫn 4 luồng, không gộp LoRA.
- `/security-review` đã chạy một lần trên toàn bộ bề mặt; **chưa** chạy lại trên diff của chính lượt này.
