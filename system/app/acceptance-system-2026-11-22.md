# Biên bản nghiệm thu — lượt sửa giao diện (nhóm 7, một phần) — 22/11/2026

Số liệu máy đọc: [acceptance-system-2026-11-22.json](acceptance-system-2026-11-22.json). Biên bản trước giữ nguyên
([lượt 1](acceptance-system-2026-11-18.md), [lượt 2](acceptance-system-2026-11-18b.md),
[đóng đợt 1–2](acceptance-system-2026-11-18c.md)). Nghiệm thu **phần mềm**; không đổi `scientific_status`, không đóng
G3, không đổi model phục vụ mặc định. Không có migration mới (vẫn `0008`). Code chưa commit.

Phạm vi: đóng **nợ kiểm chứng** của lượt sửa V-1/V-2 ngày 22/11 (`remaining-work-2026-11-22.md` §A). Lượt sửa đó chỉ
chạy `tsc`/`eslint`/Vitest/Playwright mock trên máy; biên bản này bổ sung Docker hai backend, e2e backend thật với cả
hai model mặc định, và `ruff`/`mypy`.

## 1. Kết quả kiểm thử `[ĐO]`

| Nhóm | Lệnh | Kết quả |
| --- | --- | --- |
| Backend container, PostgreSQL 16 | `make docker-test` | **344 pass**, 19 skip (239 s) |
| Backend container, SQLite | `make docker-test DF_TEST_BACKEND=sqlite` | **363 pass** (416 s) |
| Tĩnh backend | `make lint`, `make typecheck`, `make contract` | ruff sạch; mypy **58 tệp** không lỗi; `openapi.yaml` valid |
| Tĩnh frontend | `npx tsc --noEmit`, `npx eslint .`, `npm run check:api` | sạch; kiểu sinh khớp `openapi.yaml` |
| Vitest | `npx vitest run` | **212/212** (24 tệp, 99 s) |
| Playwright mock | `npx playwright test` | **41/41** (7,4 phút) — gồm axe sáng/tối, UX-01 hồi quy ảnh, NFR-12 Chromium/Firefox/WebKit, 360 px |
| E2E thật, LoRA-D mặc định | `make docker-e2e` | **14 pass**, 1 skip (NF-06, bỏ qua khi model chậm) (3,7 phút) |
| E2E thật, npz mặc định | `make docker-e2e` (đổi mặc định bằng biến môi trường) | **15/15** (1,8 phút) |

Image dựng lại trước khi kiểm (`make docker-up`): `degron-footprint/backend:1` (WITH_LORA=1) và
`degron-footprint/web`; cả bốn container healthy. Bundle web mới **không còn** chuỗi `Create share link` → V-2 đã có
hiệu lực trong bản Docker, không chỉ ở bản dev.

**Đổi model mặc định để kiểm:** lượt npz chạy bằng `DF_DEFAULT_MODEL_ID=m3-ext4.0-platt-v1 docker compose up -d api
worker web`; **`.env` không bị sửa** và mặc định đã được trả về `esm2-35m-lora-d-aa4fc2b7` sau khi đo (xác nhận qua
`/healthz`). Không vi phạm R-8: đây là biến môi trường của một lượt kiểm, không phải đổi model phục vụ.

## 2. Theo mục

| Mục | Kết quả |
| --- | --- |
| 7.4 V-2 | Nút "Create share link…" và khung tạo link đã bỏ; câu quyền riêng tư ở New analysis và About đã sửa. `real.spec` ca "share link retired in the UI; a legacy link still opens" **pass trên backend thật** với cả hai model — link `/shared/:runId` cũ (tạo bằng `POST /v1/runs`) vẫn mở được |
| 7.4 V-1 | Footprint nằm trong khối ma trận thẳng hàng 28 hàng; inspector là cột phải dính ở ≥ 1400 px. UX-01 pass với 12 ảnh chuẩn đã cập nhật có chủ đích; axe 0 vi phạm |
| 7.2 | 40 ảnh "trước" + `axe.json` ở `docs/ui-review-2026-11-22/`; ảnh "sau" ở `docs/ui-review-2026-11-22/after/` |
| 7.3 | Biên bản [ui-review-2026-11-22.md](ui-review-2026-11-22.md): 26/40 Nielsen, V-1…V-5 |

## 3. Chưa kiểm / chưa làm

- **Kiểm tay accessibility (4.6, UX-02)** vẫn chưa làm, và nay **phải làm lại** vì bố cục V-1 đổi chỗ inspector →
  thứ tự focus khác trước. Ba bảng trong `a11y-manual-2026-11-18.md` còn trống.
- **7.4 V-3, V-4, V-5** chưa sửa; 7.5 chưa đóng; `UX-11`/`UX-12` chưa có trong `system/test-plan.md`.
- **7.2 còn thiếu** ảnh luồng job protein / import / so sánh có dữ liệu, trạng thái loading và error, 390 px theme tối.
- `system/ui-design.md` chưa mô tả bố cục trang kết quả mới; `system/srs.md` vẫn ở mốc 07/11.
- Các mục đợt 3 còn lại: 2.4, 2.5, 3.1, 3.2, 3.6, 5.3; mục 1.6 có quyết định của Trọng ngày 22/11 (phương án A + B)
  nhưng **chưa triển khai** trong lượt này và **GVHD chưa ghi nhận**.
- 1.4 bước c (ONNX) và d (GPU) chưa làm; `.env` vẫn 4 luồng, không gộp LoRA.
- Code của lượt 22/11 **chưa commit**; ba skill mới và `.impeccable/` chưa theo dõi trong git.
- `/security-review` chưa chạy lần nào trên dự án này.

## 3b. Lượt sửa thứ hai cùng ngày (V-4, 7.4b, 7.4c, 7.2 bổ sung, 1.6) `[ĐO]`

| Nhóm | Kết quả |
| --- | --- |
| Vitest | **220/220** (24 tệp) — thêm `UX-11` (2 ca), `UX-13`, và `tests/contrast.test.ts` lên 52 ca |
| Playwright mock | **41/41** sau khi cập nhật có chủ đích 24 ảnh chuẩn UX-01 lần thứ hai |
| axe, phạm vi mở rộng | **0 vi phạm** trên 10 màn × sáng/tối × 1440/390 **cộng** các màn luồng có dữ liệu và màn lỗi (`docs/ui-review-2026-11-22/after-round2/axe.json`, 68 tệp) |
| Backend tĩnh | ruff, mypy 58 tệp sạch sau khi thêm `TRANSFER_WEAK_OUTSIDE_DOMAIN` |
| `DOM-03` | 9 ca pass (host) |

Hai lỗi tương phản **có từ trước** được tìm thấy và sửa trong lượt này: nút chính khi hover (1,14:1 → 9,94:1) và nút
bị vô hiệu hoá bằng `opacity` (→ 6,2:1 sáng / 7,0:1 tối), kèm test chặn hồi quy trong `contrast.test.ts`.

**Chưa chạy lại sau lượt sửa thứ hai:** `make docker-test` hai backend và `make docker-e2e` hai model (lượt ở §1 chạy
trước khi sửa V-4/7.4b/7.4c; thay đổi backend duy nhất sau đó là thông báo từ chối và cảnh báo `DOM-03`). Việc này
thuộc mục 7.5.

## 3c. Lượt sửa thứ ba và đóng mục 7.5 `[ĐO]`

Phạm vi: V-3 (một dải evidence), V-5 (bố cục New analysis), và chạy lại toàn bộ cổng kiểm của plan-system §8 sau cả
ba lượt sửa trong ngày. Image `degron-footprint/web` và `degron-footprint/backend:1` dựng lại trước khi kiểm.

| Nhóm | Kết quả | So với mốc 18/11 |
| --- | --- | --- |
| Backend container, PostgreSQL 16 | **353 pass**, 19 skip (235 s) | +9 (DOM-03) |
| Backend container, SQLite | **372 pass** (437 s) | +9 (DOM-03) |
| E2E thật, LoRA-D mặc định | **14 pass**, 1 skip (NF-06) (3,9 phút) | không đổi |
| E2E thật, npz mặc định | xem bảng dưới | — |

**Một ca hỏng rồi sửa trong lượt này:** `real.spec.ts:45` (`typed sequence: real domain warning, real evidence label
and model id`) hỏng **chỉ với npz mặc định**: test so nhãn trên màn hình với `evidence_label` **đọc từ API**, tức dạng
lưu `development OOF benchmark…`, trong khi giao diện nay viết `out-of-fold` (UX-13). Nhãn của LoRA-D không chứa
"OOF" nên lượt LoRA-D không phát hiện. Đã sửa test: giữ hai hằng — `EVIDENCE_STORED` (dạng lưu) và `EVIDENCE` (dạng
hiển thị) — và **thêm** một khẳng định rằng CSV xuất ra chứa `# evidence_label=<dạng lưu>` nguyên văn. Đây là bằng
chứng UX-13 trên backend thật, không chỉ trên mock.

| Nhóm | Kết quả sau khi sửa test |
| --- | --- |
| Vitest | **223/223** (24 tệp, 117 s) |
| Playwright mock | **41/41** (7,3 phút), ảnh chuẩn UX-01 cập nhật có chủ đích lần thứ ba |
| E2E thật, npz mặc định | **15/15** (1,8 phút) |
| E2E thật, LoRA-D mặc định | **14 pass**, 1 skip (NF-06) (4,4 phút) |
| Tĩnh | ruff, mypy 58 tệp, contract, `tsc`, ESLint, `check:api`: sạch |

**`testTimeout` của Vitest nâng 20 s → 40 s** (`vite.config.ts`, có ghi lý do tại chỗ): ba tệp test trang kết quả
(`presentation`, `seed-spread`, `shortcuts`) đạt trong 5–8 s khi chạy riêng nhưng hết giờ ở 20 s khi chạy song song
trên máy đang tải. Không có test nào chờ mạng hay timer — 40 s chỉ bù độ trễ xếp lịch. Trong ngày đã thấy cùng một
lượt đầy đủ cho ra 220/220, rồi 5 hỏng, rồi 3 hỏng tuỳ tải; sau khi nâng thì 223/223.

Mặc định phục vụ đã trả về `esm2-35m-lora-d-aa4fc2b7` sau khi đo (xác nhận qua `/healthz`); `.env` không bị sửa.

## 4. Kết luận

Nợ kiểm chứng của lượt sửa giao diện 22/11 đã đóng: không có hồi quy so với mốc 18/11 trên cả bốn trục (Docker hai
backend, tĩnh, mock, e2e thật hai model), và hai sửa đổi V-1/V-2 có bằng chứng trên backend thật. Mục 7.4 vẫn ở trạng
thái `[~]` vì V-3, V-4, V-5 chưa làm; mục 7.5 chưa bắt đầu.
