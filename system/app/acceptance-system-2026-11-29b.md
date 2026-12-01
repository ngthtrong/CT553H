# Biên bản nghiệm thu — sửa giao diện theo nhận xét, DOME, test tính chất, kiểm a11y bằng máy, song ngữ — 29/11/2026 (b)

Số liệu máy đọc: [acceptance-system-2026-11-29b.json](acceptance-system-2026-11-29b.json). Biên bản cùng ngày
[acceptance-system-2026-11-29](acceptance-system-2026-11-29.md) (gộp hai bản sửa ngày 23/11, Phase 0) giữ nguyên.
Kế hoạch: [plan-ui-blockB-C-2026-11-29.md](../plan-ui-blockB-C-2026-11-29.md), Phase 1–6.

Nghiệm thu **phần mềm**; không đổi `scientific_status` (`development_not_gate_closure`), không đóng G3, không đổi
model phục vụ mặc định (`esm2-35m-lora-d-aa4fc2b7`, kiểm qua `/healthz` sau mỗi lượt). **Không có migration mới** —
head vẫn `0011`. **Một thay đổi contract**: `ModelCard.dome` (trường thêm vào, không đổi trường cũ).

## 1. Đã làm gì

| Phase | Nội dung | Ghi lệch |
| --- | --- | --- |
| 1 | Trang `/model` bỏ dòng `source_file`/`curve_source_file`/`source_sha256` khỏi bảng chỉ số (gấp sau "?"); lưới hai cột Pin + Top k / Ranking; bấm Ranking, Top k hoặc Pin thì cuộn tới ô, chọn và focus ô; chi tiết ô dạng nhãn–giá trị có ΔPSI đo và Top 10 %, giữ ô đã chọn khi rê chuột, **tự tra ClinVar/UniProt/đo khi chọn ô**; giảm chữ (ghi công theo lớp đang bật, provenance một dòng, nhãn evidence rút gọn, Top k thành bảng, nút Terms) | DEVIATIONS §29 |
| 2 | H-4: mục **DOME** trên model card, dựng từ bản ghi sẵn có, trường thiếu ghi "not recorded" | §30 |
| 3 | H-5: **test tính chất** PROP-01…06; tìm và sửa lỗi viết hoa ký tự không phải ASCII ở 3 đường nhập backend | §31 |
| 4 | Khối C: kịch bản kiểm bàn phím + axe bằng skill `webapp-testing`, biên bản [a11y-manual-2026-11-29.md](a11y-manual-2026-11-29.md) | §32 |
| 5 | 5.3 **song ngữ Anh–Việt** cho mọi màn (trừ Styleguide), 1 045 mục dịch; sửa cùng lỗi viết hoa ở bộ kiểm chuỗi và bộ đọc FASTA phía client | §33 |

## 2. Kết quả kiểm thử `[ĐO]`

| Nhóm | Kết quả | So với 29/11 (Phase 0) |
| --- | --- | --- |
| Backend host, nhanh (`make test-fast`) | **492 pass**, 1 skip, 16 deselected | +12 |
| Backend container, PostgreSQL 16 | **489 pass**, 20 skip (406 s) | +12 |
| Backend container, SQLite | **508 pass**, 1 skip (719 s) | +12 |
| Tĩnh backend | ruff sạch; mypy 63 tệp không lỗi; `openapi.yaml` valid; truy vết TRACE-01…05 pass | — |
| Tĩnh frontend | `tsc`, ESLint, `check:api` sạch | — |
| Vitest | **301** ca: 300 pass trong lượt đầy đủ; 1 ca (E2E-04) hỏng ở lượt đó, chạy riêng và chạy lại cả tệp `flows.test.tsx` đều pass (42/42) | 274 → 301 (+27) |
| Playwright mock | **42/42** (gồm axe, 360 px, ma trận Chromium/Firefox/WebKit); ảnh chuẩn UX-01 làm mới có chủ đích ở Phase 1 (16 ảnh) và Phase 5 (model card + thanh bên 1440 px), tổng 20/24 ảnh khác commit gần nhất | không đổi số ca |
| Kiểm a11y bằng máy (Phase 4) | **18/18** mục (K1–K7, K5b, K11, C1–C4, axe hai theme 7 màn) | mới |
| E2E thật, LoRA-D mặc định | **17 pass**, 1 skip (NF-06), 0 fail (5,2 phút) | 16 → 17 pass (+1 ca mới) |
| E2E thật, npz mặc định | **18/18** pass (1,9 phút) | 17 → 18 (+1 ca mới) |

**+12 ca backend** = DOME-01…03 (3) + PROP-01…06 (9, kể cả ca tự kiểm danh sách ký tự bẫy).
**+27 ca Vitest** = U-3 chọn từ danh sách về ô (4, `flows.test.tsx`) + UX-07/UX-08 quét mã nguồn và câu cảnh báo
(6, `i18n.test.ts`) + màn tiếng Việt, R-1 và axe tiếng Việt (16, `i18n-screens.test.tsx`) + nhãn evidence giữ giới
hạn (1, `text-density.test.tsx`). U-1 và DOME-04 thêm khẳng định vào ca E2E-07 sẵn có; UX-15 viết lại 4 ca, không
đổi số ca.
**E2E thật thêm 1 ca:** UX-15 trên backend thật (chọn ô thì tra cứu ClinVar, UniProt, ΔPSI đo; không vẽ lớp nào).
DOME-04 và U-1 là khẳng định thêm vào ca model card sẵn có, chạy trên registry thật. Hai ca cũ ClinVar/UniProt sửa
theo quy tắc ghi công mới (hiện khi bật lớp). Lượt LoRA-D không gặp lại ca MSEL-04 hết giờ của Phase 0.

**Image:** `make docker-up` build lại `api`, `worker`, `web` từ bản làm việc sau Phase 1–5; API trả `ModelCard.dome`.
CSDL ứng dụng ở head **`0011`** (do Phase 0 nâng sau sao lưu), lượt này **không migrate**. Lượt npz đổi mặc định chỉ
bằng biến môi trường (`DF_DEFAULT_MODEL_ID=m3-ext4.0-platt-v1 docker compose up -d api worker web`); `.env` không bị
sửa và mặc định đã trả về LoRA-D.

## 3. Lỗi tìm được trong đợt này

| Lỗi | Tìm bằng | Sửa |
| --- | --- | --- |
| `str.upper()` / `toUpperCase()` chạy **trước** khi kiểm ký tự: `ı`→`I`, `ſ`→`S` được chấm như amino acid; `ß`→`SS` làm **lệch mọi tile phía sau** trong job protein | Test tính chất (PROP-02), lượt chạy đầu | Backend: `validation.ascii_upper()` cho `normalize_sequence`, job protein, import. Frontend: `asciiUpper()` cho bộ kiểm chuỗi và bộ đọc FASTA/protein |
| Khi bọc chữ để dịch, điều kiện "cannot be scored" của mô tả tile bị đảo | Test TileMap có sẵn | Sửa trước khi bàn giao |
| `p0_verdict_ridge` (kết luận đường cong học) suýt được hiện như "so sánh với baseline đơn giản" trong DOME | Xem DOME trên dữ liệu thật của 3 model | Không đọc khoá đó; model npz ghi "not recorded" |

## 4. Chưa kiểm / còn chờ

- **Trọng duyệt 174 nhãn khoa học tiếng Việt** ở [i18n-review-2026-11-29.md](i18n-review-2026-11-29.md); khi chưa
  duyệt, 5.3 là `[~]`.
- **Phần kiểm a11y của người**: S1–S6 (trình đọc màn hình), K8–K10, K12 (luồng cần dữ liệu thật), độ rõ của focus,
  giả lập mù màu ([a11y-manual-2026-11-29.md](a11y-manual-2026-11-29.md)).
- **Chưa xem ảnh trước/sau bằng mắt trong phiên**; ảnh ở `docs/ui-review-2026-11-29/` (Trọng đã xem và cho qua Phase 2).
- Kiểm a11y bằng máy chạy trên API mock và chỉ Chromium.
- Câu lỗi của server có kèm số (ví dụ từ chối tile ngoài miền), lý do không phục vụ và `card_markdown` vẫn tiếng Anh
  ở giao diện tiếng Việt, có chủ đích (§33).
- `/security-review` chưa chạy lại trên diff của đợt này (lượt cuối: pha 0, 22/11).
- Phụ lục DOME của luận văn thuộc plan-report §6, chờ P-7.
- Không commit.
