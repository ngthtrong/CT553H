# Kế hoạch thực thi cho Sonnet 5.5 — sửa UI trang kết quả, khối B, khối C (29/11/2026)

## Context

Sau khi gộp hai bản sửa (ký tự điều khiển, migration `0011`) vào `main`, việc tồn của `system/app/` gồm:
- **Khối A** (dở): lượt nghiệm thu PostgreSQL bị ngắt ở ~45 %; chưa có biên bản, plan-system §10/§11 còn ghi head `0010`.
- **Khối B**: H-4 mục DOME trong model card, H-5 mở rộng test Hypothesis, **5.3 song ngữ Anh–Việt (Trọng chọn làm, đặt cuối)**.
- **Khối C**: việc cần người (kiểm tay a11y 4.6/7.5…); dùng skill để chuẩn bị tối đa, người chỉ xác nhận.
- **Lỗi giao diện Trọng nêu 29/11**: trang kết quả quá nhiều chữ; `/model` lộ `source_file`/`curve_source_file`; chi tiết ô
  matrix thiếu; không quay lại được ô matrix từ bảng ranking; bố cục Pin/Top 10/Ranking.

Quyết định Trọng đã chốt trong phiên (ghi vào plan-system §10 khi làm):
- Giảm chữ hướng **“gọn mạnh”** (chi tiết ở U-5).
- Chi tiết ô: thêm **ΔPSI đo + Top 10 %**, **tự tải ClinVar/UniProt khi chọn ô** (thay quyết định 10.3 “không tự gọi
  request”), **giữ ô đã chọn khi rê chuột**, **dạng key–value**.
- Bấm dòng Ranking/Top 10/Pin → **cuộn tới ô, chọn ô, chuyển focus vào ô**.
- 5.3 **có làm, sau cùng**.

## Quy tắc bắt buộc cho người thực thi

- Đọc `CLAUDE.md`, `plan-system.md` §0 (R-1…R-12) trước. Không đổi thang màu khoa học; nhãn giới hạn luôn đứng
  **trước** số trong DOM (R-1, R-2); không bỏ ghi công/disclaimer khỏi export (W-6).
- Contract-first khi đổi API (R-4): `system/openapi.yaml` → `npm run gen:api` → code.
- **Không commit/push** khi Trọng chưa yêu cầu. Không sửa `.env` (hook chặn). Không chạy migration lên CSDL Docker thật.
- Mỗi lệch thiết kế ghi `system/app/DEVIATIONS.md` (mục mới); biên bản nghiệm thu **mới**, không ghi đè biên bản cũ.
- Ảnh chuẩn UX-01 (`frontend/e2e/visual.spec.ts-snapshots/`) chỉ cập nhật **có chủ đích** sau khi xem ảnh diff.
- Dùng `mcp__ccd_turn__update_plan` theo từng phase bên dưới.

---

## Phase 0 — Khối A: hoàn tất nghiệm thu hai bản sửa đã gộp (≈ 0,5 ngày)

1. `cd system/app && make docker-test` (PG; test tạo/xoá DB tạm qua DB `postgres`, không đụng DB ứng dụng — chạy nền,
   ~7 phút) rồi `make docker-test DF_TEST_BACKEND=sqlite` (~10 phút). Ghi số pass/skip thật.
   Đã có: `make test-fast` host 480 pass/1 skip; `make lint`, `make typecheck`, `make contract` sạch (29/11).
2. Biên bản mới `system/app/acceptance-system-2026-11-29.{md,json}` theo khuôn `acceptance-system-2026-11-24.*`:
   phạm vi = gộp hai nhánh (control chars, `0011_insertion_order`), head `0011`, số test, ghi rõ **không** chạy
   frontend vì merge không đổi frontend/`openapi.yaml`, ghi rõ CSDL Docker thật **chưa** migrate lên `0011`.
3. Cập nhật `plan-system.md` §10 (dòng 29/11) và §11 (head `0011`, số test mới, link biên bản).

---

## Phase 1 — Sửa giao diện (≈ 2,5 ngày)

Các file chính: `frontend/src/components/{ResultView,Heatmap,RankTable,PriorityPanel,LayerToggles,EvidenceStrip,ProvenanceFooter,Term}.tsx`,
`frontend/src/pages/ModelCardPage.tsx`, `frontend/src/styles/ui.css`, `frontend/src/lib/labels.ts`.

### U-1 `/model`: bỏ thông tin thừa
- `ModelCardPage.tsx`: lọc khỏi bảng Performance và Calibration mọi khoá `source_file`, `*_source_file`,
  `source_sha256` (helper `isProvenanceKey(key)` áp lên kết quả `flattenMetrics`).
- Dòng “Values are read from the API; source file: …” chuyển vào `Explain` (`src/components/Explain.tsx`) nhãn
  “Where these numbers come from”, nội dung gồm `metrics_source_file` và các khoá đã lọc (không mất thông tin, chỉ gấp).
- Test Vitest mới trong `tests/components.test.tsx` (hoặc file model card hiện có): bảng không còn hàng `source_file`,
  `curve_source_file`; Explain mở được bằng bàn phím.

### U-2 Bố cục lưới: Pin + Top 10 cột trái, Ranking cột phải
- Tách khối “Pinned” khỏi `RankTable.tsx` thành component mới `PinnedPanel.tsx` (bảng: Substitution | P(ΔPSI ≥ 1) |
  Raw | Rank | Unpin). Luôn hiển thị; rỗng thì một dòng ngắn “No pinned substitutions. Use ☆ in the ranking or the
  cell details.”
- Trong `ResultView.tsx` thay `<div className="secondary-panel">PriorityPanel + RankTable</div>` bằng:
  ```tsx
  <div className="secondary-panel result-lower">
    <div className="result-lower__left"><PinnedPanel …/><PriorityPanel …/></div>
    <div className="result-lower__right"><RankTable …/></div>
  </div>
  ```
- CSS `ui.css`: `.result-lower { display:grid; grid-template-columns: minmax(18rem,1fr) minmax(0,2fr); gap: var(--space-4); align-items:start }`;
  `.result-lower__left { display:grid; gap: var(--space-4) }`; `@media (max-width:1023px)` → một cột, thứ tự Pin → Top 10 → Ranking.
  Bảng ranking: `table-wrap` max-height ~70vh, `thead` sticky. Giữ `.secondary-panel` để chế độ trình bày vẫn ẩn.
- Đây là **chỉnh lưới**, không gộp nội dung vào một bảng.

### U-3 Từ Ranking/Top 10/Pin quay lại ô matrix
- `ResultView.select(c, from)`: khi `from !== 'matrix'`: nếu đang xem bảng thì `setView('heatmap')`; tăng một
  `revealNonce` state và truyền `reveal={{ key, nonce }}` xuống `Heatmap`.
- `Heatmap.tsx`: `useEffect` theo `reveal.nonce` → `setFocus` về ô đó, `refs.current.get(...)` →
  `scrollIntoView({ block: 'center', behavior: prefersReducedMotion ? 'auto' : 'smooth' })` rồi `.focus({ preventScroll: true })`.
- `PriorityPanel` và `PinnedPanel`: mỗi dòng có nút tên đột biến (`button.link`) gọi `onSelect(c)`; thêm prop `onSelect`.
- `RankTable`: hành vi click dòng giữ nguyên (gọi `onSelect`), giờ sẽ kéo matrix vào tầm nhìn.
- Test: Vitest — chọn ở RankTable/Top 10/Pin → `aria-selected` đúng ô và `document.activeElement` là ô đó; e2e
  `e2e/matrix.spec.ts` thêm một ca cuộn thật.

### U-4 Khung chi tiết ô (`Heatmap.tsx`, khối `.hm-inspector`)
- **Giữ ô đã chọn**: `detail` = ô đã chọn (nếu có), không bị hover ghi đè. Khi đang rê một ô khác, thêm **một dòng
  xem nhanh** phía trên (“Hover: I24D · P 0.613 · raw 1.097”). Chưa chọn ô nào thì hover hiện như hiện nay.
- **Dạng key–value** (`<dl className="kv">`, đã có style ở AnalysisPanels): Substitution · Residue in protein ·
  P(ΔPSI ≥ 1) · Raw score · Rank (percentile) · vs position mean · Top 10 % (yes/no) · Measured ΔPSI · Seed spread ·
  ClinVar · UniProt features. Nhãn evidence không cần lặp (đã đứng trước matrix).
- **ΔPSI đo**: dùng dữ liệu measured đã biết (`knownMeasured`, như `knownClinvar`), “not measured” khi tile có dữ liệu
  nhưng ô không có; câu “Measured values are training data…” chỉ hiện khi có giá trị.
- **Tự tải ClinVar/UniProt/measured khi chọn ô** (tile lấy theo accession, không phải bản lưu): trong `ResultView`,
  đổi `enabled` của `clinvarQ`, `featuresQ`, `measuredQ` thành `(layers.X || selectedKey !== null) && stored !== null && !saved`.
  Các endpoint là tra cứu CSDL local theo accession/tile (không gửi ra ngoài, R-3 không bị chạm); chỉ một request mỗi
  tile nhờ cache react-query. Lớp phủ trên matrix **vẫn** chỉ vẽ khi bật toggle. Bỏ dòng “Switch on the … layer”;
  thay bằng trạng thái đang tải / không có.
- Ghi công ClinVar/UniProt hiện **trong khung chi tiết** khi có dữ liệu ClinVar/UniProt hiển thị (W-6).
- Ghi DEVIATIONS: thay đổi quyết định 10.3 theo yêu cầu Trọng 29/11. Sửa test `UX-15` có chủ đích (trước đây khẳng
  định không gọi request khi lớp tắt) → khẳng định gọi đúng một lần sau khi chọn ô, không gọi khi chưa chọn.

### U-5 Giảm chữ — hướng “gọn mạnh” (đo trước/sau bằng `tests/text-density.test.tsx`, UX-16)
Kiểm kê văn bản hiển thị thật của `/result/uniprot/P04637/11` (lấy bằng Playwright ngày 29/11):

| Khối | Hiện tại | Sửa |
| --- | --- | --- |
| Nguồn lớp (`LayerToggles` `layer-sources`) | ~430 ký tự ClinVar + UniProt luôn hiện | Chỉ hiện ghi công của lớp **đang bật**, ngay dưới toggle (W-6 vẫn đạt: cạnh toggle, trước khi dùng) |
| Provenance (`ProvenanceFooter`) | ~1.150 ký tự dl đầy đủ | Một dòng luôn hiện: `Model <id> · generated <time> · <disclaimer>` (ui-design §200 “always visible provenance line”); phần còn lại trong `<details><summary>Full provenance</summary>` |
| Evidence (`EvidenceStrip` row quiet) | nhãn evidence dài | Thêm `shortEvidence()` trong `lib/labels.ts` → “development benchmark, not external validation”; bản đầy đủ trong `Explain`. Vẫn đứng trước số |
| Thông điệp domain | “Tile PSI measured in the GPS peptidome screen (replicate 1).” | Gấp vào `Explain` cạnh tiêu đề domain |
| Top 10 (`PriorityPanel`) | lặp “P(ΔPSI ≥ 1) =” 10 lần | Bảng nhỏ, một tiêu đề cột: Substitution · P(ΔPSI ≥ 1) · Raw |
| Hàng `Terms:` (`GlossaryBar` trong `Term.tsx`) | 7 mục luôn hiện | Một nút `Terms` (`aria-expanded`) mở hàng 7 `Term` hiện có; cơ chế popover của `Term` giữ nguyên (UX-03) |

- Không đụng: cảnh báo W-2, nhãn W-5 (bản ngắn vẫn hiện), disclaimer, export/snapshot (giữ nguyên chuỗi gốc).
- Cập nhật `text-density.test.tsx` với ngưỡng mới, ghi con số đo thật vào biên bản; các test `clinvar-notice`/
  `feature-notice` trong `tests/flows.test.tsx`, `tests/uniprot-features.test.tsx`, `e2e/real.spec.ts` sửa theo
  “hiện khi bật lớp”. Ghi DEVIATIONS.

### U-6 Kiểm lại sau Phase 1
- `npx tsc --noEmit`, `npx eslint .`, `npx vitest run`, `npx playwright test` (mock, gồm axe, 360 px).
- Xem ảnh diff UX-01 rồi mới `--update-snapshots`; chụp trước/sau 1440 & 390 px, light/dark vào
  `system/app/docs/ui-review-2026-11-29/`.
- Skill: dùng **`impeccable`** (critique) hoặc **`ui-ux-pro-max`** để rà trang kết quả sau sửa — chỉ báo vấn đề;
  vấn đề chạm R-1/R-2 ghi “không áp dụng”.

---

## Phase 2 — H-4 Mục DOME trong model card (≈ 0,5 ngày)

- Không chạy lại ETL, không sửa CSDL: DOME **dựng từ dữ liệu đã có** của model.
- R-4: thêm schema tuỳ chọn `ModelCard.dome { data, optimization, model, evaluation }` (mỗi mục là danh sách
  `{label, value}`) vào `system/openapi.yaml` → `npm run gen:api`.
- Backend `backend/api/routers/reference.py` (nơi dựng model card, dòng ~298): hàm `build_dome(m)` lấy từ
  `trained_on_sources`, `domain_description` (Data); `calibration.method/fit/train_cells`, `feature_spec` (Optimization);
  `kind`, `weights_sha256`, `frozen_at` (Model); `metrics.primary_endpoint`, `evaluation`, `denominators`,
  `limitations`, `zero_baseline_note` (Evaluation). Thiếu khoá → “not recorded”, **không đoán**.
- Frontend `ModelCardPage.tsx`: mục “DOME summary” sau khối định nghĩa, bốn nhóm, dẫn nguồn Walsh et al. 2021.
- Test: contract (`tests/test_contract.py`), backend cho cả hai model (LoRA-D và npz `m3-ext4.0-platt-v1` có bộ
  khoá khác nhau), Vitest hiển thị. ID test mới `DOME-01…03` trong `system/test-plan.md`; FR mới trong `system/srs.md`.
- Phần phụ lục luận văn của H-4 **không làm ở đây** — thuộc plan-report §6 (chờ P-7).

## Phase 3 — H-5 Mở rộng test Hypothesis (≈ 0,5 ngày)

- Nền có sẵn: `tests/test_unit.py` (`@given(tiles28)`, `st.text`). Thêm `tests/test_properties.py`:
  chuỗi có ký tự ngoài 20 aa, chữ thường, khoảng trắng/xuống dòng, độ dài ≠ 28, ký tự điều khiển (khớp REG-01),
  FASTA nhiều bản ghi (3.3). Thuộc tính: validate không bao giờ 500; hoặc chấp nhận và chuẩn hoá ổn định, hoặc từ chối
  422 với mã lỗi xác định; chuẩn hoá là idempotent.
- `settings(max_examples=…, deadline=None)` vừa phải để `make test-fast` không chậm quá ~10 %. ID `PROP-01…`.

## Phase 4 — Khối C bằng skill (≈ 0,5 ngày Claude + thời gian người)

- **`webapp-testing`** (Playwright Python, `.claude/skills/webapp-testing`): kịch bản tự động đi các mục bàn phím
  K1–K12 của `system/app/a11y-manual-2026-11-18.md` trên luồng (a)–(c) của `ui-review-2026-11-22.md` (Tab order, focus
  nhìn thấy, Escape đóng popover/dialog, phím mũi tên trong matrix, U-3 cuộn+focus), và axe cho C1–C4 ở cả hai theme.
  Kết quả: bản điền sẵn `system/app/a11y-manual-2026-11-29.md` ghi rõ mục nào **máy kiểm**, mục nào **người phải xác
  nhận** (S1–S6 trình đọc màn hình NVDA/Orca, cảm nhận khung xem 3D). Không đánh dấu thay người.
- Việc chỉ Trọng làm (Sonnet chỉ soạn hướng dẫn, không thực hiện): bật `DF_LORA_THREADS=6` + `DF_LORA_MERGE` trong
  `.env` kèm dòng ghi biên bản phục vụ; chép ảnh vào `report/assets/screenshots/` (chờ P-7); quyết định commit
  `.claude/skills/` và `.impeccable/`. Liệt kê ở cuối biên bản dưới mục “Việc chờ người”.

## Phase 5 — 5.3 Song ngữ Anh–Việt (≈ 4 ngày, làm sau cùng)

- Lớp i18n nhẹ, không thêm thư viện: `src/i18n/{en,vi}.ts` (từ điển phẳng theo key), hook `useT()`, context ngôn ngữ,
  bộ chọn ngôn ngữ trong `AppShell.tsx`, đặt `document.documentElement.lang`, nhớ trong `localStorage` (chỉ mã ngôn ngữ).
- Phạm vi: giao diện chính (shell, input, tile picker, result, job, project, import/compare, model card, admin).
  Cảnh báo từ API: dịch theo `warning.code` ở frontend, fallback về `message` gốc. **Export, snapshot, provenance giữ
  tiếng Anh**. Thuật ngữ bám `srs.md` §1.4.
- Nhãn giới hạn/cảnh báo khoa học: bản dịch đưa vào `system/app/i18n-review-2026-11.md` (bảng EN | VI | ghi chú) để
  **Trọng duyệt**; khi chưa duyệt, 5.3 chỉ ghi `[~]`.
- Test: `UX-07` không còn chuỗi cứng EN trong các màn chính (quét bằng test), `UX-08` mọi nhãn cảnh báo có đủ hai
  ngôn ngữ, `UX-09` axe ở cả hai ngôn ngữ; R-1 (nhãn trước số) kiểm lại ở bản VI.

## Phase 6 — Cổng nghiệm thu và hồ sơ (≈ 0,5 ngày)

- Cổng plan-system §8: `make docker-test` (PG + SQLite), `npx vitest run`, `npx playwright test` (mock),
  `make docker-e2e` với cả hai model mặc định (cần rebuild image `api`/`worker`/`web` theo R-9 — chỉ rebuild image,
  **không** migrate CSDL thật lên `0011` khi Trọng chưa đồng ý; nếu e2e thật cần `0011` thì dừng và hỏi), `tsc`, `eslint`,
  `ruff`, `mypy`.
- Biên bản mới `system/app/acceptance-system-<ngày>.{md,json}`: U-1…U-5, H-4, H-5, 5.3, số case thật, những gì chưa kiểm.
- Cập nhật `system/openapi.yaml`, `system/test-plan.md`, `system/srs.md`, `system/ui-design.md` (bố cục lưới, inspector,
  provenance một dòng), `DEVIATIONS.md`, `plan-system.md` §6 (5.3), §10, §11, `system/remaining-work-2026-11-22.md` (H-4/H-5 xong).

---

## Verification (tóm tắt)

- Phase 0: hai lượt `make docker-test` pass, biên bản 29/11 tồn tại, §11 ghi head `0011`.
- UI: mở `http://127.0.0.1:5173` (dev, `make docker-up` profile dev) hoặc stack hiện có sau rebuild; kiểm tay:
  `/model` không còn `source_file`; chọn ô → khung key–value có ΔPSI đo/Top 10 %/ClinVar/UniProt mà không bật lớp;
  rê chuột không mất ô đã chọn; bấm dòng Ranking/Top 10/Pin → cuộn tới đúng ô và focus; Pin + Top 10 cột trái,
  Ranking cột phải ở 1440 px, một cột ở 390 px; số ký tự mặc định giảm theo UX-16.
- Test tự động như Phase 6; ảnh trước/sau lưu ở `docs/ui-review-2026-11-29/`.
