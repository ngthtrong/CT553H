# Phương án cho tám mục số liệu của lượt rà P6 (mục C.9–C.16) — 02/12/2026

Phiên **chỉ đọc và đề xuất**. Không sửa `.tex`, generator, `research/`, `system/`, `data/`; không chạy
`make`; không commit. Nguyên văn tám mục: [report-validation-2026-12-01-p6.md](report-validation-2026-12-01-p6.md)
§6.3 C, mục 9–16. Mọi phương án dưới đây là sửa trình bày hoặc phân tích phụ; không phương án nào đổi trạng
thái `development_not_gate_closure`, đóng G2/G3 hay đổi model phục vụ.

**Phiên bản đã đọc.**

- Nguồn: `main` @ `40f28bc`.
- Trong lúc phiên này chạy, agent song song đã sửa (chưa commit) `build_app_assets.py`, `app-numbers.tex`,
  `01-problem-description.tex`, `03-solution-design.tex`, `metadata.tex` và `template/*`. Các sửa đó chỉ đụng
  migration 0013 và tên use case. Đã kiểm lại: không macro hay số dòng nào được trích dưới đây bị đổi.
- PDF một mặt: `report/build/content/ThanhTrong-Report-Thesis.pdf`, sha256
  `8cb89535b4d3ec76a57411f53703890ca5d14f08db27536ffe2ee282dbd3a9e3`, 190 trang, lúc 01/12 09:38.
- Lúc bắt đầu, `content.pdf` đang được agent khác build dở: tệp bị cắt, sha256 `f9453a52…`, không đọc được.
- Bản `content.pdf` build xong lúc 02/12 00:26 có sha256
  `d4e2e45ed6e0721fc7d06e39d5bea7e6e2e11c0e078750da3284d1b33f2eb114`. Văn bản `pdftotext` của nó **trùng
  từng ký tự** với bản trên, nên số trang dưới đây đúng cho cả hai hash.
- Biên bản P6 ghi hash cuối `f56af6c8…`, khác cả hai bản trên. Chưa xác định bản đó; không ảnh hưởng nội
  dung các mục dưới đây.
- Số trang ghi theo dạng "tr. in N (PDF M)". Thân bài có M = N + 22.

**Nhãn.** `[ĐO]` = đọc/tính trực tiếp trong phiên này từ tệp nêu kèm (JSON đọc bằng `python3 -I`; parquet
trích từ gói dữ liệu vào scratchpad, đọc bằng `.venv/bin/python -I`). `[DIỄN GIẢI]` = suy luận của phiên này.

**Phát hiện chung.** Commit `1e3e113` ("update the review", 01/12 13:01) đã thêm câu làm rõ cho mục 9, 12
và 13, và đã đổi phần lớn số MAE 5 chữ số của mục 15. Danh sách C của P6 nằm trong cùng commit đó nhưng mô
tả trạng thái **trước** các sửa này. Vì vậy bốn mục 9, 12, 13 và 15 nay chỉ còn phần nhỏ.

---

## 1. Bảng tóm tắt

| Mục | Nguyên nhân gốc (một dòng) | Phương án đề xuất | Loại phiên | Cần chạy lại thí nghiệm? |
| --- | --- | --- | --- | --- |
| 9 | **Không phải lỗi.** Hai cấu hình khác nhau của cùng mạng. Bảng 4.2 và cổng tái lập dùng lr cố định 2e-3. Cột *rand* của Bảng B.4 chọn lr trong lưới {2e-3, 5e-4} theo từng fold. Câu làm rõ đã có trong nguồn và PDF. | **9-A** giữ nguyên. Tuỳ chọn thêm một mệnh đề nêu số lr cố định (0.8154/0.8016). | (a) | Không |
| 10 | Macro `\nAppDefects`=8 đếm danh sách của `acceptance-2026-11-17.json`. Văn bản mô tả 6 phát hiện, nhưng chỉ 5 thuộc danh sách 8, còn 1 đến từ hồ sơ 29/11. Ba lỗi trong số 8 không được nêu. Kết luận chỉ đếm 3 lỗi của §4.14.4. | **10-A** liệt kê đủ 8 lỗi theo nguồn, tách "phát hiện sau đó" và 3 lỗi bảo mật. Kết luận nêu cả 8 + 3. Thêm assert trong generator. | (a) | Không |
| 11 | Tỉ số 1938 tính từ **một** lần đo, nên nhất quán. Lỗi chỉ nằm ở chữ: Kết luận gọi lần đo qua container là "recorded local host". Ngoài ra 9.48 ms (host, gọi thẳng API) và 20.2 ms (qua nginx + container) là hai lần đo khác nhau, chưa được nói rõ. | **11-A** sửa chữ ở Kết luận và §4.14.2. Không trộn hai cơ sở đo. | (a). Tuỳ chọn (c) để lưu lại tệp đo 9.48 đã bị ghi đè. | Không |
| 12 | Câu nêu tỉ lệ đã có tại §4.2.4: 235 peptide nằm trong 221 nhóm, gần mức peptide. Chưa có con số tỉ lệ/phân bố. | **12-A** thêm tỉ lệ 0.94 tính từ macro sẵn có. Tuỳ chọn 12-B thêm phân bố kích thước nhóm, cần một JSON nhỏ. | (a). Phần 12-B cần (b). | Không. Chỉ đọc dữ liệu đã có. |
| 13 | Thân bài đã nêu điều kiện; Abstract và Tóm tắt thì chưa. Đo được 23–27% lượt peptide của inner validation có PSI_WT > 4. | **13-A** thêm một mệnh đề điều kiện vào Abstract, Tóm tắt và Kết luận. Tuỳ chọn 13-C chạy lại ridge B với inner validation ≤ 4. | (a). Phần 13-C cần (b) + (d). | Chỉ với 13-C (ridge, CPU) |
| 14 | D được chỉ định lúc khoá replay (07/11). Lúc đó **đã biết** kết quả OOF trên W, kể cả strata, nhưng **chưa có** kết quả T của mô hình nào. Strata W5-D trên T ra ngày 08/11; LoRA-D trên T ra ngày 16–17/11. Văn bản chỉ nói "fixed before replay utility" và "before any prediction on T". | **14-A** thêm hai câu về mốc thời gian và cách xếp loại. Trọng xác nhận cách gọi. | (d) rồi (a) | Không. Phương án 14-C (refit LoRA-B) không khuyến nghị. |
| 15 | Quy ước 4 chữ số cho MAE (B-6) **đã áp dụng**. Không còn MAE hay hiệu MAE 5 chữ số nào trong PDF. Chỉ còn hiệu Brier gõ tay 5 chữ số, `+0.00002` (Platt−isotonic) và một bảng mồ côi. | **15-A** đổi hiệu Brier thành macro 4 chữ số, giữ `+0.00002`, sửa hoặc bỏ bảng mồ côi. | (a) | Không |
| 16 | B.7 có **hai** cặp trùng, không phải một. `ordered-w5-D` và `sat-only-D` lệch nhau cỡ 1e-8, vì sat-only thêm một cột 0. `onehot-cnn-D` và `cnn-transfer-scratch-D` trùng từng bit. Như vậy 88 hàng OOF ứng với 86 đặc tả khác nhau. | **16-A** giữ 88 hàng, đánh dấu hai cặp trong bảng và nói "88 hàng, 86 đặc tả" ở §4.2.5. | (a) | Không |

**Mục cần Trọng (hoặc GVHD) quyết về phương pháp:**

- **14:** gọi việc chọn arm D là gì. Đề xuất: "định trước so với kết quả T, có thông tin từ kết quả phát triển".
  Có đưa thành giới hạn riêng không.
- **13:** có chạy phân tích độ nhạy 13-C không. Đây là phân tích post-hoc mới.

Các mục còn lại là quyết định trình bày. Trọng chỉ cần chọn phương án.

---

## 2. Chi tiết từng mục

### Mục 9 — Bảng B.4 so với Bảng 4.2 (0.8175/0.8009 so với 0.8154/0.8015)

**Vị trí.**

- Bảng 4.2 `tab:curve`: `report/chapters/sections/rq1-coverage.tex:33`, nội dung `report/assets/ch4/tab-curve.tex`;
  tr. in 91 (PDF 113).
- §B.3: `report/appendices/b-supplementary-materials.tex:62-81`. Câu cổng tái lập và câu làm rõ ở dòng 74-79;
  tr. in 159 (PDF 181).
- Bảng B.4 `tab:p3auroc`: dòng 96-97, nội dung `report/assets/ch4/tab-p3-auroc.tex`; tr. in 160 (PDF 182).

**Generator.**

- `report/assets/ch4/build_ch4_assets.py:180-189` (`tab-curve`) đọc `research/learning-curve-2026-10-22/results.json`
  → `results.gate_no_pap.{100,ext}.macro_auroc_ensemble`.
- `build_ch4_assets.py:375-404` (`tab-p3-auroc`, `\nPtGateGap`) đọc `research/pretrain-p3-2026-10-22/results.json`.

**Nguyên nhân gốc [ĐO]** (`research/pretrain-p3-2026-10-22/results.json`):

| Đại lượng | ext (ngưỡng 4.0) | base (ngưỡng 3.0) | Khoá JSON |
| --- | --- | --- | --- |
| Bảng 4.2, cột gated (mốc tham chiếu) | 0.8153733 | 0.8015100 | `reproduction_gate.*.ref.gate_no_pap` (= learning-curve) |
| Cổng tái lập, *rand* lr 2e-3 | 0.8153991 | 0.8015700 | `reproduction_gate.*.got.gate_no_pap` |
| Bảng B.4, *rand* chọn lr theo fold | **0.8174877** | **0.8009407** | `results.*.rand.macro_auroc_ensemble` |
| *rand* lr cố định 2e-3 / 5e-4 | 0.81540 / 0.81741 | 0.80157 / 0.80100 | `results.*.rand.macro_auroc_per_lr_fixed` |

- Lệch lớn nhất của cổng: |0.8015700 − 0.8015100| = 6.0e-05 ở base. Đây đúng là `\nPtGateGap`.
- `research/pretrain-p3-2026-10-22/run_p3.py:236` chạy cổng ở `lr=2e-3`. Dòng 296-304 chọn lr trong lưới
  `lr_grid` [0.002, 0.0005] theo MSE inner.
- README của P3 (dòng 48) ghi: `rand` chọn 5e-4 ở 13/15 lần. Dòng 63 ghi rõ: 0.8175 khác 0.8154 vì lưới lr.

**Kết luận.** **Không phải lỗi số.** Hai bảng báo hai cấu hình khác nhau. Câu "The gate repeats the gated network
at the single learning rate … their values are not expected to agree" đã có tại
`b-supplementary-materials.tex:75-79` và đã in ở tr. 159. Câu này được thêm trong `1e3e113`, sau khi P6 ghi mục C.9.

**Phương án.**

- **9-A (đề xuất): giữ nguyên.** Công sức 0.
- **9-B:** thêm một mệnh đề có số vào câu làm rõ, ví dụ "…(at that fixed rate the random-initialisation network
  gives 0.8154 and 0.8016)". Cần hai macro mới từ `results.*.rand.macro_auroc_per_lr_fixed['0.002']` trong
  `build_ch4_assets.py` (khối P3).
  - Tệp: generator, `numbers.tex`, `b-supplementary-materials.tex`.
  - Rủi ro: không đổi số cũ; có thể đẩy B.4 sang trang sau, cần kiểm bố cục.
  - Công sức ~20 phút + build.
- **9-C:** thêm cột "Random init., fixed lr" vào Bảng B.4. Bảng rộng hơn, dễ tràn lề. Không cần.

**Loại phiên:** (a), chỉ khi chọn 9-B.

### Mục 10 — Đếm lỗi nghiệm thu (8 / liệt kê 6 / +3 / Kết luận 3)

**Vị trí.**

- §4.14.2: `report/chapters/04-testing-evaluation.tex:426-443`. Phát hiện fuzz ở dòng 429-431, property test
  ở 431-433, ba lỗi giao diện ở 440-442, câu "\nAppDefects{} defects were found and fixed" ở 442-445.
  Tr. in 137-138 (PDF 159-160).
- §4.14.4: dòng 505-520 (`\nAppSecFixedReview`=2 và `\nAppSecFixedEtoE`=1); tr. in 140-141 (PDF 162-163).
- Kết luận: `report/chapters/conclusion.tex:76-77` ("…found and fixed \nAppSecFixedTotal{} defects"); tr. in 144 (PDF 166).

**Generator.**

- `report/assets/ch4/build_app_assets.py:246` tạo `'AppDefects': str(len(A['defects_found_and_fixed']))`, với
  A = `system/app/acceptance-2026-11-17.json`.
- Dòng 336-338 đếm `G['security_review']['fixed']`, với G = `system/app/acceptance-system-2026-11-30b.json`.

**Nguyên nhân gốc [ĐO].** `system/app/acceptance-2026-11-17.json` → `defects_found_and_fixed` có 8 mục:

1. ClinVar date full scan (324 → 54 ms mỗi tile) — **không có trong văn bản**
2. worker commit race trên SQLite — **không có**
3. cross-site writes accepted (SEC-03) — **không có dưới dạng lỗi**. §4.14.3 chỉ nêu thành thuộc tính "rejects
   cross-site write requests with status 403".
4. model page horizontal scroll at 360 px — có (dòng 440)
5. dialog focus on close button — có (dòng 442)
6. overflow at 360 px from the footprint hidden table — có (dòng 441)
7. offset overflow → HTTP 500 (schemathesis) — có (dòng 429-430)
8. undeclared 400s in the contract (schemathesis) — có (dòng 430-431)

Phát hiện thứ sáu mà văn bản mô tả (upper-casing → ký tự non-ASCII qua được) **không** thuộc 8 mục trên. Nó nằm
trong `system/app/acceptance-system-2026-11-29b.json` → `bugs_found[0]` ("found by property test PROP-02").

§4.14.4 lấy 3 lỗi từ `acceptance-system-2026-11-30b.json` → `security_review.fixed`: pre-registration hijack,
IDOR qua `compare_with`, và `/v1/auth/me` tiêu hao rate bucket. Kết luận chỉ đếm 3 lỗi này. Phạm vi câu Kết
luận vì thế đúng chữ, nhưng bỏ mất 8 lỗi của lần nghiệm thu đầu.

Ngoài ra `system/app/docker-validation-2026-11-17.json` → `defects_found_and_fixed` có thêm 8 lỗi cấu hình
container, ví dụ nginx 8k body limit và thiếu service worker. Văn bản không nói chúng được tính hay loại.

**[DIỄN GIẢI].** Không có số nào sai so với nguồn. Cái thiếu là định nghĩa "đếm cái gì, theo hồ sơ nào". Câu
"Counting the whole acceptance run…" khiến người đọc cộng các phát hiện đã liệt kê (6) và thấy lệch với 8.

**Phương án.**

- **10-A (đề xuất): liệt kê theo nguồn.** Sửa dòng 442-445 thành cấu trúc sau:
  - "The acceptance record of the first release lists 8 defects found and fixed: the three interface defects and
    the two fuzzing findings above, a slow full scan of ClinVar dates, a commit race of the worker on SQLite, and
    cross-site writes that were accepted. The property-based finding was made later and is not among them; the
    container move and the account work recorded their own defects (Section 4.14.4)."
  - Kết luận dòng 76-77: "the first-release acceptance fixed 8 defects, and the security review and the
    real-backend run of the account work a further 3".
  - Trong `build_app_assets.py:246` thêm assert rằng danh sách đúng 8 mục với các chuỗi nhận dạng trên, để văn bản
    không lệch nếu JSON đổi.
  - Tệp: `04-testing-evaluation.tex`, `conclusion.tex`, `build_app_assets.py`.
  - Rủi ro: không đổi số; thân bài dài thêm ~3 dòng.
  - Công sức ~30–45 phút + build.
- **10-B: bảng lỗi ở phụ lục.** Generator sinh bảng "Defects found and fixed" từ bốn hồ sơ:
  `acceptance-2026-11-17`, `docker-validation-2026-11-17`, `acceptance-system-2026-11-29b`,
  `acceptance-system-2026-11-30b`. Bảng có cột nguồn và cách phát hiện. Thân bài chỉ dẫn tổng theo từng nguồn.
  - Rủi ro: thêm một bảng (phụ lục đã dài; C-6 về độ dài Ch.3B vẫn mở). Phải dẫn bảng trong thân bài.
  - Công sức ~1,5–2 giờ.
- **10-C:** bỏ con số 8, chỉ mô tả định tính. Mất thông tin; không khuyến nghị.

**Loại phiên:** (a). Không cần chạy lại hệ thống.

### Mục 11 — Cơ sở đo 20.2 ms, 9.48 ms và tỉ số 1938

**Vị trí.**

- §4.14.2: `04-testing-evaluation.tex:447-449` ("With the ridge model on the host, a single tile is served in
  \nAppTilePfive{}~ms … (\nAppRidgeContainerPfive{}~ms in the container)"); tr. in 138 (PDF 160).
  Bảng 4.29: tr. in 139 (PDF 161).
- §4.7.3: `report/chapters/sections/transfer-refit.tex:176-181` ("In one measurement run … \nTLatRidge{}~ms …
  \nTLatRatio{} times longer"); tr. in 115 (PDF 137). **Câu này không dùng chữ "local host".**
- Kết luận: `conclusion.tex:106-107` ("**on the recorded local host** it needs \nTLatLora{}~s per tile against
  \nTLatRidge{}~ms"); tr. in 145 (PDF 167). Cũng là con số này ở `conclusion.tex:33` (tr. 142) và
  `04-testing-evaluation.tex:193` (tr. 127).
- Ch.3: `03-solution-design.tex:834` (20.2 ms "in the same container"; tr. in 83) và `03-solution-design.tex:823`
  (`\nAppSizeRidgePfive` = 20.2 ms dưới giới hạn 2 lõi; tr. in 82).

**Generator.**

- `build_app_assets.py:232` (`AppTilePfive` ← `acceptance-2026-11-17.json` → `nonfunctional.NF-01_single_tile_p95_ms.typed`).
- `build_app_assets.py:260` (`AppRidgeContainerPfive` ← `docker-validation-2026-11-17.json` → `lora.latency_p50_p95_ms_per_tile`).
- `build_app_assets.py:341` (`AppSizeRidgePfive` ← `system/app/tests/results/deploy-sizing-oracle-a1.json`).
- `build_transfer_assets.py:197-247` (`TLatRidge`, `TLatLora`, `TLatRatio` ← `system/app/tests/results/latency-lora.json`).

**Nguyên nhân gốc [ĐO].** Có ba lần đo khác nhau:

| Số in | Tệp nguồn | Điều kiện đo | n | p95 |
| --- | --- | --- | --- | --- |
| 9.48 ms | `acceptance-2026-11-17.json` → NF-01, ghi `source: tests/results/latency.json` | Gọi thẳng API trên host WSL2 (loopback, không qua nginx), ngày 17/11 03:04 | 300 | 9.48 |
| 20.2 ms và 39.1 s | `tests/results/latency-lora.json` (`base: http://127.0.0.1:8080`) | Qua nginx (container web) → container API, cùng protein A6NMZ7 và 10 tile, ngày 17/11 09:53 | 10 | ridge 20.2; LoRA 39 148.9 ms |
| 20.2 ms (Ch.3) | `deploy-sizing-oracle-a1.json` → `latency."m3-ext4.0-platt-v1 (npz)"` | Stack bị giới hạn 2 lõi / < 12 GB, ngày 30/11 | 50 | 20.2 (trùng số, khác lần đo) |

- **1938 = 39 148.9 / 20.2**, cả hai số từ cùng tệp `latency-lora.json`, cùng lần đo, cùng đường nginx → API.
  Vậy tỉ số **không** trộn hai cơ sở đo. Câu ở §4.7.3 ("one measurement run … on the same computer") mô tả đúng.
- Chỗ sai chữ duy nhất: Kết luận dòng 106 gọi lần đo này là "on the recorded local host", trong khi nó chạy qua
  container. §4.14.2 dùng "on the host" cho 9.48 ms, nên cùng chữ "host" chỉ hai lần đo khác nhau.
- Thêm một điểm về nguồn gốc [ĐO]. `system/app/tests/results/latency.json` hiện tại ghi ngày 29/11, p95 typed
  **8.97** ms (đã commit trong `1e3e113`). Bản 9.48 ms là bản ở commit `1561ff8` (ngày 17/11 03:04).
  Hồ sơ nghiệm thu vẫn giữ 9.48 nên generator đúng. Nhưng tệp mà hồ sơ trỏ tới đã bị ghi đè.
- Thông tin thêm, không cần sửa: `tests/results/latency-lora-after.json` (18/11) đo LoRA p95 28.1 s trong một
  process mới. Lần đo đó không đo ridge, và báo cáo không dùng nó.

**Phương án.**

- **11-A (đề xuất): sửa chữ, không đổi số.**
  - `conclusion.tex:106`: "on the recorded local host" → "in one recorded measurement through the containers
    on the development computer".
  - `04-testing-evaluation.tex:447-449`: "With the ridge model called directly on the host, … 9.48 ms … (20.2 ms
    through the web server and API containers, in the separate run that also timed the adapted model)".
  - Tuỳ chọn `transfer-refit.tex:177`: thêm "through the same containers".
  - Tệp: hai hoặc ba tệp `.tex`. Rủi ro: không đổi số. Công sức ~20 phút + build.
- **11-B: thêm vào khối (a) một mệnh đề ở `03-solution-design.tex:823`.** Mệnh đề nói 20.2 ms dưới giới hạn 2 lõi
  là một lần đo khác (n=50), chỉ trùng giá trị. Mục đích: tránh hội đồng tưởng là cùng một lần đo. Công sức ~5 phút.
- **11-C (tuỳ chọn, phiên (c)): khôi phục nguồn của 9.48 ms.** Lưu bản `latency.json` của `1561ff8` thành tệp có
  ngày, ví dụ `tests/results/latency-2026-11-17.json`, rồi trỏ `acceptance-2026-11-17.json` tới đó. Hoặc ghi
  sha256 vào hồ sơ. Không đổi số in. Là thay đổi trong `system/`, nên phải để phiên hệ thống làm.
- Không khuyến nghị tính lại tỉ số với 9.48 ms. Làm vậy mới đúng là trộn hai cơ sở đo.

**Loại phiên:** (a). Phần 11-C là (c).

### Mục 12 — 221 nhóm / 235 peptide

**Vị trí.** §4.2.4: `report/chapters/sections/evaluation-setup.tex:12-25`; câu liên quan ở dòng 19-23; tr. in 88
(PDF 110). Cùng hai macro còn xuất hiện ở:

- `campaign-methods.tex:7`
- `conclusion.tex:14`
- `introduction.tex:184-185`
- `frontmatter/abstract.tex:12-13` và `abstract-vi.tex:11-12`
- `rq1-coverage.tex:163`

**Generator.** `build_ch4_assets.py:532-534` tạo `\nVthreeNPeptides`=235 và `\nVthreeNGroups`=221, đọc
`research/kaggle-roadmap-2026-10-31/dataset-build.json` (`saturation_peptides`, `saturation_groups`).

**Hiện trạng [ĐO].** PDF tr. 88 đã in: "on this population it merges few peptides: 235 peptides fall into 221
groups, so the group folds and the group bootstrap are close to peptide-level ones here. The held-out source is
grouped more strongly, with 1 410 peptides in 730 groups." Câu này được thêm trong `1e3e113`. Yêu cầu định tính
của hội đồng vì thế đã đáp ứng; chỉ còn thiếu con số tỉ lệ.

**Số liệu bổ sung [ĐO].** Tính từ `data/processed/packages/degron-data-v3-fullpsi.zip` (sha256
`f4a6542f…d00bd872a8`, khớp `dataset-build.json`), tệp `splits/wide-outer.parquet`:

- 221/235 = **0.940** nhóm trên mỗi peptide.
- 212 nhóm chỉ có một peptide. 9 nhóm có nhiều peptide, chứa tổng **23** peptide: 5 nhóm 2 peptide, 3 nhóm
  3 peptide, 1 nhóm 4 peptide (`G-O43167`).
- 233 accession khác nhau.
- Gom nhóm giảm 14 đơn vị (235 − 221). Cách nói "hợp nhất khoảng 14 peptide" của P6 vì thế chưa chính xác: có
  23 peptide dùng chung nhóm, và số đơn vị giảm đi 14.
- T: 1 410 peptide / 730 nhóm = 0.518 (`research/lora-refit-transfer-2026-11-16/PROTOCOL.md` §3; macro `\nTPeptides`/`\nTGroups`).

**Phương án.**

- **12-A (đề xuất): thêm tỉ lệ từ macro sẵn có.** Trong `build_ch4_assets.py`, cạnh dòng 534, thêm
  `M('VthreeGroupRatio', f"{v3data['saturation_groups']/v3data['saturation_peptides']:.2f}")`. Có thể thêm
  `\nTGroupRatio` tương tự trong `build_transfer_assets.py`. Câu ở dòng 21-23 đổi thành "…fall into 221 groups
  (0.94 groups per peptide, against 0.52 for the held-out source), so…".
  - Rủi ro: không đổi số khác; không cần dữ liệu ngoài git.
  - Công sức ~20 phút + build.
- **12-B: thêm phân bố kích thước nhóm** ("212 groups hold one peptide; nine hold the other 23, at most four").
  Generator không nên đọc `data/` vì thư mục này không lên git. Nên cần một phiên (b) tạo tệp nhỏ, ví dụ
  `research/w-group-sizes-2026-12-xx/{audit.py,results.json}`, đọc gói zip đã ghim hash. Sau đó generator đọc
  JSON này.
  - Rủi ro: thấp.
  - Công sức ~1 giờ (b) + 20 phút (a).
- **12-C:** giữ nguyên, vì câu định tính đã đủ cho kết luận "gần mức peptide".

**Loại phiên:** (a). Phần 12-B cần (b) trên WSL, vì gói zip có sẵn tại `data/processed/packages/`.

### Mục 13 — Rò rỉ nhẹ của đối chứng coverage (inner validation toàn dải)

**Vị trí.**

- Đã nêu ở thân bài: `evaluation-setup.tex:29-31` ("Inner validation covers the full range in all three arms;
  therefore the restricted arm is not entirely unexposed to high-PSI labels during model selection"); tr. in 88
  (PDF 110). Câu được thêm trong `1e3e113`.
- `report/appendices/b-supplementary-materials.tex:130` ("validation and test always use the full range").
- **Chưa nêu ở:**
  - Abstract `report/frontmatter/abstract.tex:13-15` (0.4336 → 0.4078) và dòng 19-21 (LoRA-B);
    tr. in xx (PDF 22).
  - Tóm tắt `report/frontmatter/abstract-vi.tex:12-17`; tr. in xix (PDF 21).
  - Kết luận `conclusion.tex:11-16`; tr. in 142 (PDF 164).
  - `04-testing-evaluation.tex:171-172`.
  - `rq1-coverage.tex:127`.

**Nguồn số.** `\nVthreeRidgeB`=0.4336 và `\nVthreeRidgeD`=0.4078 (`report/assets/ch4/numbers.tex:173-174`), tạo bởi
`build_ch4_assets.py:535-547`, đọc `research/kaggle-roadmap-2026-10-31/output-analysis.json` →
`recipes.ordered-w5-{B,D}.ensemble.all.mae`.

**Nguyên nhân gốc [ĐO].** `research/kaggle-roadmap-2026-10-31/EXECUTION-PROTOCOL.md:15-17` ghi: "Inner validation
dùng chung toàn dải cho mọi arm … Vì vậy A/B có dùng nhãn PSI cao để chọn hyperparameter." Đây là thiết kế
có ghi trước, không phải lỗi chạy. Mức phơi nhiễm, tính từ `splits/inner-seed{17,29,43}.parquet` +
`wide-outer.parquet` trong gói zip trên:

| Seed | Lượt peptide-fold vai `validation` | Có PSI_WT > 4 | Tỉ lệ |
| --- | --- | --- | --- |
| 17 | 178 | 41 | 23.0% |
| 29 | 187 | 44 | 23.5% |
| 43 | 185 | 49 | 26.5% |

Theo `EXECUTION-PROTOCOL.md:29-31` và `:35`, inner validation chỉ dùng để chọn α của ridge và epoch của mạng.
Outer-train của arm B vẫn chỉ gồm PSI_WT ≤ 4.

**[DIỄN GIẢI].** Phơi nhiễm này chỉ đi vào lựa chọn siêu tham số. Nếu có thiên lệch, nó nhiều khả năng có lợi
cho arm hạn chế. Khi đó hiệu D − B có xu hướng bị ước lượng thấp đi, tức là bảo thủ. Nhận định này **chưa được
kiểm** và không nên viết như một kết quả.

**Phương án.**

- **13-A (đề xuất): thêm điều kiện ở các câu tóm tắt.**
  - Abstract dòng 13-15: thêm "(model selection in both arms used a full-range validation set)" hoặc câu riêng
    "Hyperparameters of both arms were selected on full-range validation data."
  - Tóm tắt: thêm câu tương ứng, ví dụ "(cả hai nhánh chọn siêu tham số trên tập validation toàn dải)".
  - Kết luận dòng 11-13: thêm mệnh đề tương tự.
  - Tệp: `abstract.tex`, `abstract-vi.tex`, `conclusion.tex`.
  - Rủi ro: Abstract phải vừa một trang, nên cần kiểm sau build. Số không đổi.
  - Công sức ~30 phút + build.
- **13-B: 13-A cộng câu diễn giải về hướng thiên lệch ở §4.3.4** (`rq1-coverage.tex:126-130`), có nhãn là diễn
  giải chưa kiểm. Chỉ nên làm nếu Trọng muốn chủ động trả lời câu hỏi hội đồng. Rủi ro: thêm một claim chưa đo.
- **13-C: phân tích độ nhạy, phiên (b).** Chạy lại ridge W5-B, chọn α trên inner validation đã lọc PSI_WT ≤ 4,
  cùng fold/seed. So MAE với 0.4336 và hiệu D − B.
  - Cần: gói `degron-data-v3-fullpsi.zip` và đặc trưng W5. Ridge chạy CPU, làm được trên WSL. Cần kiểm runner
    v3 có chạy ridge độc lập trên Linux mà không đụng campaign identity không; nên làm trong thư mục research mới.
  - Đây là phân tích post-hoc mới trên development. Nó không thay kết quả chính và phải báo dù ra kết quả nào.
  - LoRA-B không làm lại được rẻ (cần Windows/CUDA), nên 13-C chỉ trả lời cho ridge.
  - Cần Trọng duyệt (d). Công sức ~0,5–1 ngày.

**Loại phiên:** (a). Phần 13-C là (b) + (d).

### Mục 14 — Mốc cố định của việc chọn arm D cho refit

**Vị trí trong báo cáo.**

- `report/chapters/sections/prioritization-methods.tex:14-15`: "The choice of D aligns the full-range training
  arms and was fixed before computing replay utility; it does not assert that D is preferable to B"; tr. in 54
  (PDF 76).
- `report/chapters/03-solution-design.tex:74-88` (§3 "What was fixed before the outcome was seen"): "the recipes …
  were recorded before any prediction on T was produced"; tr. in 53 (PDF 75).
- `transfer-refit.tex:11-16` (§4.7.3 Protocol); tr. in 109 (PDF 131).
- `rq4-adaptation.tex:51-54` ("Arm choice remains a trade-off … D improves the PSI > 5 stratum while B is better
  at PSI ≤ 3"); tr. in 105 (PDF 127).
- Chưa có câu nào nói mốc chọn D so với các phân tích strata.

**Dòng thời gian [ĐO].** Ngày lấy từ nội dung tệp. Giờ là mtime hoặc ngày commit; mtime có thể bị thao tác tệp
làm đổi.

| Thời điểm | Sự kiện | Nguồn |
| --- | --- | --- |
| 01/11 | Protocol v3.1: arm A–E. LoRA chạy cả B và D (matched). | `research/kaggle-roadmap-2026-10-31/EXECUTION-PROTOCOL.md:1,15` |
| 06/11 09:50 | Phân tích OOF W hoàn tất, **có strata**. LoRA-B / LoRA-D MAE: toàn bộ 0.3637 / 0.3650; gt5 0.2863 / **0.2613**; gt4_le5 0.3092 / 0.3033; gt3_le4 0.3812 / 0.3815; le3 **0.3884** / 0.4002 | `research/kaggle-roadmap-2026-10-31/local-output-analysis.json` → `local_recipes.esm2_35m-lora-{B,D}.ensemble` (mtime 06/11; commit `1dd827a` 07/11 12:21) |
| 07/11 | **D được chỉ định làm recipe chính** của replay: "Chọn D làm recipe chính vì mục tiêu là W toàn dải, giữ thống nhất training arm với W5-D … không kết luận D vượt B", khoá trước khi tính utility | `research/oof-prioritization-2026-11-07/PROTOCOL.md:3-4,20-21,132-135` (commit `0cf1c17` 07/11 21:45) |
| 08/11 | Strata **W5-D trên T** (chưa có LoRA trên T): gt5 W5 − zero = +0.0958 [0.0849, 0.1066] | `research/reliability-transfer-2026-11-08/results.json` (`T-rep1-full`, `psi_stratum=gt5`); README dòng 147-157 |
| 08/11 | Thiết kế đánh giá kế tiếp: "Ưu tiên D vì đó là policy full-range đã được chỉ định trong replay 07/11, không chọn lại từ các subgroup/threshold mới của đợt CPU" | `research/reliability-transfer-2026-11-08/NEXT-EVALUATION.md:9-12` |
| 16/11 18:09 | Protocol refit khoá LoRA-D/frozen-D trước mọi prediction T; strata là "exploratory" | `research/lora-refit-transfer-2026-11-16/PROTOCOL.md:1-6,23-24,62-66` |
| 16/11 20:58 | Kết quả T: gt5 MAE zero 0.3470, LoRA-D 0.3622, W5-D 0.4428 | `research/lora-refit-transfer-2026-11-16/results.json` → `metrics.*.strata.gt5.mae` |
| 17/11 | D-4 chọn phương án A; L3 ghi strata gt5 | `research/g2-acceptance-2026-11-07/d4-decision-2026-11-17.md:16,104` |

**Kết luận [ĐO + DIỄN GIẢI].**

- Đối với kết quả T, việc chọn D là **định trước**. D được chỉ định trên giấy tờ (07/11) **trước** mọi phân tích
  strata trên T (08/11 cho W5-D; 16/11 cho LoRA-D). Protocol 08/11 và 16/11 cấm chọn lại recipe theo T.
- Đối với dữ liệu phát triển W, việc chọn D **không phải tiền đăng ký**. Strata OOF của W (06/11) đã được biết khi
  chọn, và ở đó D tốt hơn B tại hai strata PSI cao.
- Lý do ghi lại là thiết kế (thống nhất với W5-D toàn dải), không phải hiệu năng. Về MAE toàn bộ, D còn kém B chút
  ít: +0.0013 (`\nArmDelta`).
- Cách gọi phù hợp: "a design choice fixed before any transfer outcome, made after the development out-of-fold
  results, including their strata, were known". Không gọi là "khám phá trên T", cũng không gọi là "tiền đăng ký".

**Phương án.**

- **14-A (đề xuất): thêm hai câu, không đổi số.**
  - Ở `03-solution-design.tex`, sau dòng 84, thêm: "The full-range arm was designated when the retrospective replay
    was locked: after the development out-of-fold results, including their per-stratum errors, were known, but
    before any stratified result on T. It was chosen to match the full-range ridge reference, not because it had
    the lower development error (LoRA-D minus LoRA-B: +0.0013)."
  - Ở `transfer-refit.tex:13`, thêm vế ngắn dẫn lại câu trên.
  - Theo quy tắc Q-11 (bỏ ngày khỏi thân bài), không ghi ngày; chỉ nêu thứ tự trước/sau.
  - Có thể dùng lại macro `\nArmDelta`.
  - Tệp: hai tệp `.tex`. Rủi ro: không đổi số. Công sức ~20 phút + build.
- **14-B: 14-A cộng thêm một dòng giới hạn L11** vào `tab:transfer-limits` ("arm choice informed by development
  strata").
  - Rủi ro: Abstract, Kết luận và nhiều chỗ khác nói "ten limitations". Biên bản D-4 khoá L1–L10, nên đổi số
    giới hạn phải có Trọng/GVHD. Không khuyến nghị nếu 14-A đã đủ.
- **14-C: refit LoRA-B và chấm T để so.** Cần máy Windows/CUDA và protocol mới. T đã được xem nhiều lần, nên phép
  so này lại là post-hoc. **Không khuyến nghị.**

**Loại phiên:** (d) để Trọng xác nhận cách gọi (và GVHD nếu cần), rồi (a).

### Mục 15 — Làm tròn 4 chữ số cho MAE và hiệu MAE

**Nguyên văn P6** (§B): "MAE và hiệu MAE in 5 chữ số ở 5 chỗ (−0.00639, −0.01335, +0.00133, −0.02069)".

**Hiện trạng [ĐO].**

- `git show 1e3e113` cho thấy ba số −0.01335, +0.00133 và −0.02069 vốn được gõ tay trong `.tex`. Commit này đã
  thay chúng bằng macro, ví dụ `\nArmDelta` ở `rq4-adaptation.tex:51`.
- `\nScanCnnDelta` nay là `−0.0064` (`report/assets/ch4/prose-numbers.tex:39`).
- Quét toàn bộ văn bản PDF bằng regex `[−+-]?0\.\d{5,}`: **không còn MAE hay hiệu MAE nào 5 chữ số.** Các số 5
  chữ số còn lại:
  1. Hiệu Brier LoRA − frozen: `−0.01572`, `−0.01349` và CI `[−0.01986, −0.01152]`, `[−0.01736, −0.00970]`.
     Đây là số **gõ tay** tại `report/chapters/sections/rq6-reliability.tex:72-73`; tr. in 120 (PDF 142).
     Nguồn: `research/kaggle-roadmap-2026-10-31/local-output-analysis.json` →
     `calibration.lora_minus_frozen_{B,D}.{delta,ci95}` (ví dụ B: −0.0157189 [−0.0198619, −0.0115173]).
  2. `\nCalPlattIso` = `+0.00002` (`numbers.tex:130`); tr. in 118 (PDF 140). Làm tròn 4 chữ số sẽ in ra +0.0000.
  3. `report/assets/ch4/tab-v3-comparisons.tex` vẫn in ΔMAE 5 chữ số (`sg(…, 5)` tại `build_ch4_assets.py:565`),
     nhưng **không có `\input` nào** trong `report/`. Đây là bảng mồ côi, không in ra.
- Quy ước B-6 (`report/thesis-review-2026-11-30.md:54`) chỉ áp cho MAE, không áp cho Brier.

**Kết luận.** Mục 15 với MAE **đã xong**. Còn lại hai việc vệ sinh: (i) số Brier gõ tay, trái quy tắc "số phải
trỏ tới JSON qua macro"; (ii) bảng mồ côi có thể đưa số 5 chữ số trở lại nếu sau này bị `\input`.

**Phương án.**

- **15-A (đề xuất):**
  - Thay bốn số Brier gõ tay bằng macro tạo từ `local-output-analysis.json`, làm tròn 4 chữ số. Kết quả:
    `−0.0157 [−0.0199, −0.0115]` và `−0.0135 [−0.0174, −0.0097]`.
  - Giữ `+0.00002`, hoặc viết "below 0.0001".
  - Đổi `sg(…, 5)` → `sg(…, 4)` ở `build_ch4_assets.py:565`, hoặc bỏ hẳn việc sinh `tab-v3-comparisons`.
  - Tệp: `rq6-reliability.tex`, `build_campaign_assets.py` hoặc `build_ch4_assets.py`.
  - Rủi ro: chỉ đổi cách in bốn số Brier; không đổi số khác.
  - Công sức ~30 phút + build + `snapshot_report_state.py --compare`.
- **15-B:** chỉ chuyển số Brier sang macro, giữ 5 chữ số, vì Brier không thuộc B-6. Tránh đổi cách in.
- **15-C:** giữ nguyên.

**Loại phiên:** (a). Không cần Trọng quyết về phương pháp. Ghi chú "đổi generator sẽ đổi số ở nhiều bảng" của P6
nay không còn đúng, vì phần MAE đã đổi xong.

### Mục 16 — Bảng B.7 có dòng trùng; "88 cấu hình"

**Vị trí.**

- Bảng B.7 `tab:campaign-all`: `report/appendices/b-supplementary-materials.tex:124-141`, nội dung
  `report/assets/ch4/tab-campaign-all.tex`. Dòng 47 `ordered-w5-D`, 54 `sat-only-D`, 15 `cnn-transfer-scratch-D`,
  35 `onehot-cnn-D`. Tr. in 162-165 (PDF 184-187).
- Văn bản "88": `evaluation-setup.tex:68` ("41 local-GPU OOF recipes and 47 hosted-GPU recipes") và dòng 75-77
  ("The 88 rows are correlated development estimates … not 88 independently trained model families"); tr. in 89-90
  (PDF 111-112).

**Generator.** `report/assets/ch4/build_campaign_assets.py:146,150` (`tab-campaign-all`, `\nCampaignRecipes`=88)
đọc `research/output-review-2026-11-06/results.json` → `recipes` (88 phần tử).

**Nguyên nhân gốc [ĐO].** Quét cặp có |ΔMAE| < 1e-6 trên 88 recipe tìm ra **hai** cặp, không phải một:

1. `ordered-w5-D` và `sat-only-D`.
   - MAE 0.40780263284 so với 0.40780264056; AUROC+ 0.83193270 so với 0.83193078. Lệch ~1e-8, nên in 4 chữ số
     thì trùng hệt.
   - Hai tệp OOF khác nhau: `tasks/01-…/ordered-w5-D-oof.parquet` và `tasks/06-…/sat-only-D-oof.parquet`.
   - Mã `research/kaggle-roadmap-2026-10-31/degron_v3/stages.py:136-145`: `sat-only-D` = đặc trưng ordered W5 cộng
     **một cột chỉ báo nguồn toàn 0**, arm D, không trọng số, không scan. Về đặc tả, nó tương đương `ordered-w5-D`.
     Nó được chạy lại trong stage06 để làm đối chứng cùng đường mã cho `sat-quality-D` và `scan-*-D`
     (`analyze-output.py:162-163`).
2. `onehot-cnn-D` và `cnn-transfer-scratch-D`.
   - Trùng **từng bit**: MAE 0.3936111059525132 và AUROC+ 0.8291306546066763 ở cả hai.
   - `degron_v3/neural.py:189-207`: nhánh `scratch` (target=None) dùng cùng `ConvHead(0,(5,),96)`, cùng seed và
     dữ liệu với CNN one-hot của stage05. Đây là đối chứng không pretraining cho phép so scanning-transfer
     (`\nScanCnnDelta`).

P6 chỉ thấy cặp 1. Kết quả: **88 hàng OOF đã lưu, nhưng chỉ 86 đặc tả mô hình khác nhau.** Câu ở dòng 75-77
đã nói 88 hàng không phải 88 họ mô hình độc lập. Có điều câu đó không nói có hàng lặp lại.

**[DIỄN GIẢI].** Không có số nào sai. Cả bốn hàng là OOF thật đã lưu. Hai hàng trùng tồn tại có chủ đích, để làm
đối chứng cho phép so trong cùng stage. "88" đúng nếu hiểu là "hàng OOF đã lưu", và lệch 2 nếu hiểu là "cấu
hình khác nhau".

**Phương án.**

- **16-A (đề xuất): giữ 88 hàng và đánh dấu.**
  - Trong `build_campaign_assets.py`, khai báo hai cặp tương đương. Thêm assert |ΔMAE| < 1e-6 để bảng tự kiểm.
    In ký hiệu (ví dụ †) cạnh `sat-only-D` và `cnn-transfer-scratch-D`.
  - Thêm câu vào chú thích B.7: "† Same specification as `ordered-w5-D` / `onehot-cnn-D`, re-run as the
    within-stage control of the scanning comparisons; the metrics agree to within 1e-8 and exactly."
  - Ở `evaluation-setup.tex:75-77`: "The 88 rows (86 distinct specifications; two are within-stage re-runs used
    as controls) are correlated…".
  - Tệp: `build_campaign_assets.py`, `tab-campaign-all.tex` (sinh lại), `evaluation-setup.tex`.
  - Rủi ro: không đổi số; caption longtable dài thêm. Phải kiểm cả caption "(continued)" (P6 #36).
  - Công sức ~45 phút + build.
- **16-B:** bỏ hai hàng trùng khỏi B.7 và đổi thành 86. Nhưng các hàng này là đối chứng của phép so được báo,
  mà B.7 lại tuyên bố "lists every saved configuration", nên bỏ đi sẽ sai tuyên bố đó. `\nCampaignRecipes`, CLAUDE.md
  và các biên bản cũ ghi 88 thì vẫn đúng theo nghĩa "hàng đã lưu". Không khuyến nghị.
- **16-C:** chỉ thêm câu ở §4.2.5, không đánh dấu trong bảng. Ít công hơn (~15 phút), nhưng người đọc B.7 vẫn
  thấy hai cặp trùng mà không có giải thích.

**Loại phiên:** (a).

---

## 3. Phát hiện phụ trong lúc truy nguồn (ngoài tám mục, chưa sửa)

1. **Tóm tắt còn câu đã bị sửa ở bản Anh.** `report/frontmatter/abstract-vi.tex:14`: "Một nghiên cứu có đối chứng
   so sánh chín mô hình ngôn ngữ protein đóng băng và 60 lượt huấn luyện…". In ở tr. xix (PDF 21). P6 #17 đã sửa
   bản Anh thành "not a controlled test of pre-training" (`abstract.tex:17-19`). Như vậy Tóm tắt nay mâu thuẫn với
   Abstract và §3.2.2/§4.4.6. Nên gộp vào phiên sửa mục 13, vì cùng tệp.
2. **"Held-Source" còn trong tiêu đề.** `report/chapters/sections/transfer-refit.tex:4`: `\subsection{Final Refit and
   Held-Source Transfer}`. Tiêu đề này in ở mục lục và tr. 109. Nó trái với P6 #8, vốn đã đổi hết biến thể
   `held-source` thành `held-out source`. Ngoài ra `\caption[Held-source transfer results…]` có ở dòng ~40 của
   cùng tệp.
3. **Tệp đo 9.48 ms đã bị ghi đè**, xem mục 11-C.
4. **Bảng mồ côi** `tab-v3-comparisons.tex`, xem mục 15.

---

## 4. Thứ tự thực hiện đề xuất

| Bước | Mục (phương án) | Loại phiên | Gom chung vì | Phụ thuộc |
| --- | --- | --- | --- | --- |
| 0 | 14 (chốt cách gọi); 13 (có làm 13-C không); 12 (có làm 12-B không) | (d) Trọng/GVHD | Ba câu hỏi phương pháp/phạm vi, trả lời một lần | — |
| 1 | 12-A, 15-A, 16-A, 9 (giữ, hoặc 9-B) | (a) | Cùng generator khối Ch.4/phụ lục (`build_ch4_assets.py`, `build_campaign_assets.py`); một lần sinh lại macro và chạy `snapshot_report_state.py --compare` | Không. Làm được ngay. |
| 2 | 10-A, 11-A (+11-B) | (a) | Cùng `build_app_assets.py`, `04-testing-evaluation.tex` §4.14 và `conclusion.tex` | Không. Nên làm sau bước 1 để tránh xung đột build. |
| 3 | 13-A, 14-A, phát hiện phụ 1 và 2 | (a) | Đụng Abstract/Tóm tắt/Kết luận và câu claim. Phải kiểm Abstract vừa một trang và lại sáu câu giới hạn bắt buộc. | Cần bước 0 cho cách gọi ở mục 14 |
| 4 (tuỳ chọn) | 12-B | (b) WSL, đọc `data/processed/packages/degron-data-v3-fullpsi.zip` | Tạo JSON nhỏ trong `research/` mới, rồi một lượt (a) ngắn thêm câu | Bước 0 đồng ý; bước 1 xong |
| 5 (tuỳ chọn) | 13-C | (b) WSL/CPU, ridge W5-B với inner validation ≤ 4, thư mục research mới, seed 17/29/43 | Phân tích post-hoc mới; báo nguyên kết quả kể cả khi bất lợi | Bước 0 đồng ý; nếu có kết quả, cần một lượt (a) thêm câu |
| 6 (tuỳ chọn) | 11-C | (c) `system/app` | Lưu lại nguồn 9.48 ms; không đổi số in | Độc lập |

Sau mỗi bước (a): `make -C report all`, `make -C report check`, `scripts/check_float_references.py`,
`check_layout.py` và `snapshot_report_state.py --compare`. Phạm vi kiểm và hash PDF ghi vào một biên bản
validation mới, không ghi đè P6. Cần phối hợp với agent đang build song song `report/`, vì build lúc 02/12 00:26
cho thấy có lượt build khác đang chạy.

## Quyết định của Trọng — 02/12/2026

Chốt trong master session, cả ba theo phương án đề xuất; không chạy lại thí nghiệm nào.

| Mục | Quyết định |
| --- | --- |
| 14 | Thêm hai câu về thứ tự thời gian (định trước so với T, có thông tin từ kết quả phát triển trên W); **không** thêm giới hạn L11 |
| 13 | Chỉ thêm mệnh đề điều kiện vào Abstract, Tóm tắt và Kết luận; **không** chạy phân tích độ nhạy |
| 12 | Chỉ thêm tỉ lệ nhóm/peptide bằng macro từ JSON sẵn có; **không** làm phân bố kích thước nhóm |
| 9, 10, 11, 15, 16 | **Chưa chốt riêng.** Master session dự định giao theo phương án đề xuất (A) trong tệp này (mục 9 giữ nguyên); Trọng xem lại trước khi giao |
