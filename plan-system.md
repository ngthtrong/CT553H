# Kế hoạch hoàn thiện hệ thống Degron Footprint

Tạo ngày **18/11/2026** theo yêu cầu của Trọng, từ bản phân tích "tính năng để thành hệ thống hoàn thiện" ngày 17/11.
Đây là **biên bản todo** riêng cho phần mở rộng ứng dụng (`system/app/`), bổ sung cho [plan.md](plan.md) (nhánh 2 phạm vi
v0.2 đã xong). Đánh dấu `[x]` chỉ khi đạt **toàn bộ** tiêu chí nghiệm thu, kèm ngày và đường dẫn bằng chứng; mục bị cắt
ghi `[-]` kèm lý do, không xoá dòng. Thay đổi phạm vi ghi vào [§10 Nhật ký](#10-nhật-ký-thay-đổi).

Nhóm 6 trong bản phân tích (tài khoản/đa người dùng, triển khai công khai, suy luận bệnh hoặc E3 cụ thể, tự train lại)
và tính năng đa đột biến được lưu ở [§9 Hướng phát triển tương lai](#9-hướng-phát-triển-tương-lai); chỉ xem xét **sau
khi** hoàn thành nhóm 1–5.

**Bổ sung 22/11/2026** theo yêu cầu của Trọng: **nhóm 7** rà soát và đánh giá lại giao diện (§6b); **nhóm 8** triển
khai thật trên gói free tier (§6c); **nhóm 9** phân quyền người dùng khi đã triển khai (§6d). Nhóm 8–9 kéo F-1/F-2 ra
khỏi §9 nhưng **chỉ bắt đầu sau quyết định đổi phạm vi D-S1** (Trọng + GVHD) vì SRS §1.3 và CON-8 hiện loại triển
khai công khai và tài khoản.

**Bổ sung 23/11/2026:** **nhóm 10** (§6e) — sáu điểm Trọng nêu sau một lượt tự dùng app. Nằm trong phạm vi v0.2,
không chờ quyết định nào.

---

## 0. Ràng buộc áp dụng cho mọi gói việc

Kế thừa [CLAUDE.md](CLAUDE.md), [plan.md](plan.md), [system/srs.md](system/srs.md); không mục nào dưới đây được vi phạm.

| # | Ràng buộc | Hệ quả khi làm |
| --- | --- | --- |
| R-1 | Trạng thái khoa học giữ `development_not_gate_closure`; không đóng G3; mọi kết quả mang nhãn domain/event/evidence (NFR-15) | Màn hình mới hiển thị số phải có nhãn giới hạn **trước** con số trong DOM |
| R-2 | Thang màu khoa học cố định: Viridis đảo (xác suất), PuOr (raw score), hatch ô WT | Thang mới (phân tán seed, chênh lệch model) phải chốt trong `system/ui-design.md` và kiểm tương phản |
| R-3 | NFR-09: không gửi chuỗi/quan sát ra ngoài; không chuỗi trong log/URL; chỉ lưu khi người dùng chủ động | Truy cập dịch vụ ngoài là **opt-in**, chỉ gửi accession; cache bền phải bật bằng cấu hình |
| R-4 | Contract-first (A-1): sửa `system/openapi.yaml` → `npm run gen:api` → viết code | Mỗi endpoint/trường mới có schema và test contract |
| R-5 | Migration có phiên bản, up/down sạch trên SQLite **và** PostgreSQL 16 | Migration mới đánh số từ `0005`; chạy `make docker-test` cả hai backend |
| R-6 | Dữ liệu mới qua cổng giấy phép ETL (ETL-03), ghim SHA-256 trong `etl/sources.yaml`, ghi `data/README.md` cùng phiên | Nguồn chưa rõ giấy phép thì **không nạp** |
| R-7 | Không tự train lại; dữ liệu nhập không vào benchmark (SRS §1.3) | Tính năng gợi ý chỉ xếp hạng, không cập nhật model |
| R-8 | Đổi model phục vụ mặc định cần biên bản (mục 4.3); không suy ra từ thứ hạng | Không tự đổi `DF_DEFAULT_MODEL_ID` trong code hay test |
| R-9 | Docker là cấu hình chính: mỗi gói việc kết thúc bằng build lại image, `make docker-test` (PG + SQLite), e2e mock, `make docker-e2e` với **cả hai** model mặc định | Ghi số case thực tế, không trích số cũ |
| R-10 | Mỗi lệch khỏi thiết kế ghi `system/app/DEVIATIONS.md`; mỗi đợt kết thúc bằng biên bản **mới** `system/app/acceptance-system-<ngày>.{md,json}` | Không ghi đè biên bản cũ |
| R-11 | *(22/11)* Bản local loopback (CON-8) vẫn là cấu hình chuẩn; triển khai công khai là **profile riêng** bật bằng cấu hình, chỉ sau D-S1 | Mọi thay đổi cho nhóm 8–9 phải giữ bản local chạy như cũ (không bắt đăng nhập ở chế độ local); test chạy cả hai profile |
| R-12 | *(22/11)* Không phát sinh chi phí ngoài free tier khi chưa được Trọng đồng ý; không tạo tài khoản đám mây, không đẩy image/dữ liệu lên dịch vụ ngoài thay Trọng | Claude chuẩn bị cấu hình, script và checklist; Trọng tự tạo tài khoản, khoá truy cập và bấm triển khai |

Quy ước ID test mới (bổ sung `system/test-plan.md` khi làm): `MSEL-` chọn model, `CACHE-`, `UNC-` phân tán seed,
`PERF-`, `VIZ-`, `CMP-`, `DATA-`, `CLI-`, `RPT-`, `OPS-`, `UX-`; `ANN-`, `BATCH-`, `DOM-` tiếp số hiện có.

---

## 1. Tổng quan và thứ tự

| Đợt | Mục | Ước lượng | Mốc | Trạng thái 23/11 |
| --- | --- | --- | --- | --- |
| **Đợt 1 — trước bảo vệ** | 1.1, 1.2, 1.3, 1.5, 1.7, 2.1, 2.3, 3.5, 4.1, 4.3, 4.6 | ≈ 19,5 ngày (~4 tuần) | Ứng dụng đủ để trình bày; ảnh Phụ lục A chụp lại | 10/11 xong; dở 4.6 |
| **Đợt 2** | 1.4, 2.2, 2.6, 3.3, 3.4, 4.2, 4.5, 5.1, 5.4 | ≈ 21 ngày (~4 tuần) | Hiệu năng LoRA-D, so sánh model, công cụ dòng lệnh | 9/9 xong |
| **Đợt 3** | 1.6 (sau quyết định), 2.4, 2.5, 3.1, 3.2, 3.6, 4.4, 5.2, 5.3 | ≈ 28 ngày (~6 tuần) | Chú giải mở rộng, cấu trúc 3D, song ngữ, gói dự án | 8/9 xong (1.6, 2.4, 2.5, 3.1, 3.2, 3.6, 4.4, 5.2); 5.3 `[~]` 29/11 (mã xong, chờ duyệt nhãn) |
| **Đợt UI** *(22/11)* | 7.1–7.5 (§6b) | ≈ 5 ngày | Báo cáo rà giao diện, sửa vấn đề lớn, ảnh trước/sau | 22/11: 7.1–7.4 xong (V-1…V-7), 7.5 còn kiểm tay |
| **Đợt UI — nhóm 10** *(23/11)* | 10.1–10.6 (§6e) | ≈ 4 ngày | Sáu điểm từ lượt dùng thử của Trọng: icon tile, tạo dự án khi lưu, chi tiết ô, tìm/sắp xếp dự án, lớp UniProt, giảm chữ | **6/6 xong 24/11** |
| **Đợt 4 — sau khi hoàn thiện sản phẩm** *(22/11)* | D-S1, 8.1–8.7 (§6c), 9.1–9.7 (§6d) | ≈ 20 ngày | Bản demo công khai có TLS, tài khoản và phân quyền | D-S1 `[x]` 29/11; D0–D10 + D12 (hệ thống) xong 30/11; **D11 tạm hoãn** ([handoff](system/handoff-blockD-2026-11-30.md)) |
| Tích hợp, sửa lỗi, nghiệm thu (≈ 10 %) | — | ≈ 7 ngày | `acceptance-system-<ngày>` mỗi đợt | 13 biên bản: `2026-11-18{,b,c}`, `2026-11-22`, `2026-11-23{,b,c,d}`, `2026-11-23-control-chars`, `2026-11-23-listing-order`, `2026-11-24`, `2026-11-29{,b}` |

**Tổng ≈ 79 ngày làm việc (~16 tuần).** Phụ thuộc D-2 (ngày bảo vệ, [plan.md](plan.md) §1): đợt 1 cạnh tranh thời gian
với nhánh 3 (báo cáo) và nhánh 4 (slide). Nếu deadline gần thì **chỉ làm đợt 1**, đợt 2–3 đưa vào phần "Hướng phát
triển" của Kết luận.

Phụ thuộc chính:

```text
1.1 chọn model ──┬─> 2.2 so sánh model ──> 2.6 gợi ý thí nghiệm
1.3 phân tán seed ┘
2.3 biểu đồ so sánh ──> 4.4 theo dõi đồng thuận
1.2 cache ──> 1.4 tăng tốc (đo trước/sau) ──> 4.5 nhiều worker
4.3 quy trình phục vụ ──> 1.6 cổng miền theo model (chỉ khi được duyệt)
3.5 báo cáo + 4.6 ảnh/kiểm tay ──> Phụ lục A, slide
4.6 kiểm tay ──> 7.1–7.5 rà giao diện ──> ảnh Phụ lục A (plan-report 6.7)
D-S1 đổi phạm vi ──> 9.1–9.4 tài khoản/phân quyền ──> 8.3–8.6 triển khai ──> 9.7 + plan-report P-8 (use case)
```

---

## 2. Nhóm 1 — Lấp khoảng trống của hệ thống hiện tại

### 1.1 Bộ chọn model trên giao diện · 2 ngày · FE+BE · đợt 1 — ✅ xong 18/11

Hiện trạng: API nhận `model_id`, giao diện không gửi; đổi model phải sửa `.env` và khởi động lại.

| Việc | Chi tiết |
| --- | --- |
| BE | `GET /v1/models` thêm `serving` (bool), `not_serving_reason`, `expected_tile_seconds` (trung bình trượt đo trong tiến trình; `null` khi chưa có mẫu) |
| Contract | Sửa `openapi.yaml` (`ModelSummary`), chạy `npm run gen:api` |
| FE | Ô chọn model ở New analysis (cả 3 chế độ) và nút "Chạy lại với model khác" ở trang kết quả — tạo phân tích **mới** (A-5). Lựa chọn giữ trong query `?model=` (chỉ id). Model không phục vụ hiện ra nhưng bị vô hiệu kèm lý do |
| FE | Hộp xác nhận khi model chậm: "≈ N tile × M s ≈ T phút" trước khi gửi job |
| FE | Route `/model/:id` cho model card từng model; `/model` vẫn là model mặc định |
| Test | `MSEL-01` API trả `serving`; `MSEL-02` e2e mock chọn model → provenance đổi; `MSEL-03` model không phục vụ không chọn được; `MSEL-04` e2e real với cả hai model |
| Nghiệm thu | Chạy một tile bằng cả hai model từ giao diện, không sửa `.env`; snapshot lưu đúng model đã chọn |

### 1.2 Cache kết quả dự đoán · 1,5 ngày · BE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| Khoá | `sha256(chuỗi · model_id · weights_sha256 · calibrator · CODE_VERSION)`; **chỉ cache điểm của model**, không cache domain/cảnh báo (phụ thuộc CSDL tham chiếu) |
| Lưu trữ | Mặc định LRU trong RAM mỗi tiến trình (`DF_PREDICTION_CACHE=memory`, có giới hạn số mục). Cache trên đĩa chỉ khi đặt `DF_PREDICTION_CACHE=disk`, ghi rõ trong INSTALL và DEVIATIONS vì nó lưu chuỗi ngầm (R-3, NFR-10) |
| Quan sát | Đếm hit/miss trong log có cấu trúc (không chuỗi) và trong trang quản trị 4.2 |
| Test | `CACHE-01` kết quả cache **bằng bit** kết quả tính mới (NFR-05); `CACHE-02` đổi model/hash/calibrator → miss; `CACHE-03` không chuỗi trong log; `CACHE-04` mặc định không ghi đĩa |
| Nghiệm thu | Mở lại hoặc xuất lại cùng tile LoRA-D lần hai < 1 s; số đo ghi vào `tests/results/` |

### 1.3 Hiển thị độ phân tán giữa 3 seed của LoRA-D · 2 ngày · BE+FE+DB · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `TilePrediction` thêm `score_seed_sd` (độ lệch chuẩn ddof = 0 của 3 điểm thô, ghi rõ định nghĩa); `null` với model không có seed |
| Contract/DB | Trường tuỳ chọn trong `cells`; migration `0005` thêm cột nullable; CSV/JSON export thêm cột, giữ 9 cột gốc (FR-12) đứng trước |
| FE | Chế độ xem thứ ba "Seed spread" (chỉ hiện khi có dữ liệu), thang tuần tự **riêng** (đề xuất đơn sắc xám–xanh; chốt trong `ui-design.md`, R-2); inspector hiện khoảng min–max của 3 seed |
| Nhãn | "Độ phân tán giữa 3 seed huấn luyện — không phải khoảng tin cậy, không phải sai số dự đoán", đặt trước số |
| Test | `UNC-01` SD khớp chính xác `parity-fixture.npz` (mảng per-seed); `UNC-02` npz trả `null` và UI ẩn chế độ; `UNC-03` export có cột; `UNC-04` axe hai theme |
| Nghiệm thu | Snapshot cũ (không có SD) vẫn mở được (FR-22) |

### 1.4 Tăng tốc LoRA-D · 3 ngày · BE · đợt 2 · phụ thuộc 1.2 — ✅ xong 18/11

| Bước | Chi tiết | Quy tắc |
| --- | --- | --- |
| a | Đo từng phần một tile (tokenize, forward, head); thử batch 128/256, số luồng, `torch.inference_mode`, tính WT một lần dùng chung cho các seed | Không đổi số: parity 0,0 với fixture |
| b | Gộp LoRA vào trọng số (`W + α/r·BA`) lúc nạp | Parity ≤ 1e-5 với fixture **và** với CUDA → giữ nguyên model id; vượt ngưỡng → phải là model id mới |
| c | Tuỳ chọn ONNX Runtime FP32 trong `requirements-lora.txt` | Như b; ghi lại kích thước image và RAM |
| d | Tuỳ chọn GPU (image CUDA, chỉ máy có GPU) | Như b; không bắt buộc |
| — | **Không** lượng tử hoá int8 ở kế hoạch này: đó là model khác, phải đánh giá lại trên T | Muốn làm thì chuyển sang §9 |
| Test | `PERF-01` p50/p95 trước–sau trên cùng máy, cùng `measure_latency_lora.py`; `PERF-02` parity sau mỗi bước |
| Nghiệm thu | Ghi số thật kể cả khi không đạt. Mục tiêu **đề xuất** p95 ≤ 15 s/tile (CPU 4 luồng); NFR-01 (300 ms) vẫn ghi là không đạt nếu không đạt |

### 1.5 Cảnh báo `TRAINING_PEPTIDE` cho chuỗi gõ tay với model npz · 0,5 ngày · BE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `RidgePlattModel` nhận `training_sequences` = tập trình tự tile của 176 peptide train (đọc từ CSDL khi nạp registry); `Predictor` đã dùng tập riêng của từng model từ 17/11 |
| Test | Chuỗi gõ tay trùng tile train → có cảnh báo với **cả hai** model; chuỗi ngoài tập → không có |
| Ghi | DEVIATIONS: hành vi cảnh báo thay đổi cho đầu vào gõ tay |

### 1.6 Cổng miền theo từng model · 1 ngày · đợt 3 — ◐ triển khai xong 22/11 (phương án A+B), chờ GVHD ghi nhận

Hiện trạng: LoRA-D huấn luyện trên mọi PSI(WT) (arm D) nhưng vẫn đi qua cổng R3 vốn dành cho miền PSI ≤ 4. Bằng chứng
hiện có **không ủng hộ** việc nới cổng: ở tầng PSI(WT) > 5, dự đoán zero có MAE thấp hơn LoRA-D
(`research/lora-refit-transfer-2026-11-16/results.json`, `metrics.*.strata.gt5`).

| Việc | Chi tiết |
| --- | --- |
| Chuẩn bị | Biên bản đề xuất `research/.../gate-policy-proposal-<ngày>.md`: số liệu theo tầng PSI, hệ quả với người dùng, các phương án (giữ nguyên / cảnh báo mạnh hơn / chính sách riêng theo model) |
| Quyết định | Trọng và GVHD; **không triển khai** khi chưa có biên bản |
| Nếu được duyệt | `gate_policy` gắn theo model trong registry, mặc định là R3 hiện tại; thêm test `DOM-` cho từng chính sách |

### 1.7 Thông báo và ước lượng thời gian job · 1 ngày · FE+BE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | Job trả `eta_seconds` tính từ thời lượng trung bình mỗi item đã xong (worker đã ghi `ms`); `null` khi chưa đủ mẫu |
| FE | Trang Job hiện ETA; tiêu đề tab mang tiến độ; thông báo trình duyệt **opt-in** khi job xong (Notification API cục bộ, không dịch vụ đẩy) |
| Test | `BATCH-` mới: ETA hợp lệ; chỉ thông báo khi người dùng đã cho phép; nội dung thông báo không chứa chuỗi |

---

## 3. Nhóm 2 — Phân tích và trực quan hoá khoa học

### 2.1 Footprint cấp protein · 3 ngày · BE+FE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `GET /v1/jobs/{id}/footprint`: với job protein đã xong, trả giá trị theo vị trí protein (1-based) cho **từng tile riêng** — mỗi vị trí là trung bình 19 thay thế tại đó (cùng định nghĩa với footprint track của tile), kèm trạng thái miền của tile và cờ peptide train |
| Quy tắc | **Không lấy trung bình vùng chồng lấn** (tile bước 23, chồng 5 residue): vẽ thành các làn xen kẽ; vùng không phủ hiện rõ |
| FE | Biểu đồ dọc theo protein trên trang Job: các làn tile, dải trạng thái miền bên dưới, trục toạ độ protein; bấm vào một tile mở phân tích tile đó; có bảng thay thế cho màn hẹp và trình đọc màn hình |
| Nhãn | "Mỗi tile được chấm độc lập trong ngữ cảnh 28 residue; đây không phải kiểu hình của cả protein" (SRS §1.2) |
| Test | `VIZ-01` giá trị bằng tính lại từ ô của từng tile (< 1e-9); `VIZ-02` không có điểm trộn ở vùng chồng lấn; `VIZ-03` e2e + axe; `VIZ-04` ở 360 px không cuộn ngang trang |

### 2.2 So sánh hai phân tích / hai model · 3 ngày · BE+FE · đợt 2 · phụ thuộc 1.1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `POST /v1/analyses/compare` nhận hai phân tích trên cùng chuỗi tile: trả Spearman, Pearson, chênh lệch tuyệt đối trung bình, độ trùng top-k (k = 54, Jaccard) và danh sách ô bất đồng lớn nhất; lưu được thành một bản so sánh trong dự án (bảng mới, migration) |
| FE | Màn so sánh: scatter điểm A–B, heatmap chênh lệch (thang phân kỳ riêng, chốt trong `ui-design.md`), bảng top bất đồng; nút "So sánh với model khác" từ trang kết quả |
| Nhãn | "So sánh mô tả giữa hai model; không cho biết model nào đúng" |
| Test | `CMP-01` chỉ số khớp với tính bằng numpy; `CMP-02` từ chối hai tile khác chuỗi; `CMP-03` export CSV/JSON mang provenance của cả hai |

### 2.3 Biểu đồ cho màn so sánh với dữ liệu nhập · 2 ngày · FE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| FE | Bổ sung cho bảng hiện có: scatter dự đoán–quan sát kèm đường đồng nhất, histogram residual, Bland–Altman, và đường calibration theo bin (chỉ khi endpoint tương thích P(ΔPSI ≥ 1)). Dùng SVG + `d3-scale` sẵn có, **không** thêm thư viện biểu đồ |
| Quy tắc | Chỉ vẽ trên quan sát **ghép được và cùng loại endpoint** (FR-30), luôn hiện n; nhãn "không phải validation độc lập" đứng trước biểu đồ |
| Test | `CMP-04` điểm trên đồ thị khớp bảng matched; `CMP-05` endpoint không tương thích thì không vẽ calibration và nêu lý do; axe |

### 2.4 Lớp chú giải mở rộng · 4 ngày · ETL+BE+FE · đợt 3 — ✅ xong 23/11

| Nguồn | Nội dung | Điều kiện |
| --- | --- | --- |
| UniProt features (release 2026_03, CC BY 4.0) | Modified residue, cross-link (ubiquitin), region/motif | Tải mới, ghim SHA-256, ghi `data/README.md` |
| Motif degron đã biết | Chỉ từ nguồn có giấy phép mở | ELM/MetaDegron **đang bị chặn** (`redistribution_ok: false`) → không dùng |
| Tần suất biến thể quần thể (ví dụ gnomAD) | Allele frequency theo vị trí | **Kiểm giấy phép trước**; không rõ thì không nạp |

| Việc | Chi tiết | Đã làm 23/11 |
| --- | --- | --- |
| ETL+DB | Bảng chú giải mới theo từng nguồn; migration; cổng giấy phép như các nguồn hiện có | Migration `0010` (ba bảng, không sửa bảng cũ); `step_uniprot_features` đi qua cùng cổng hash/giấy phép; `--features auto/yes/no`, `--features-keep-active`, `--features-activate`, `--features-snapshots` |
| BE+FE | Endpoint lớp phủ; toggle kèm ghi công đặt cạnh nút (giống ClinVar); snapshot lưu kèm phiên bản nguồn (A-6) | `GET /v1/proteins/{acc}/tiles/{n}/features`; nút "UniProt features" + ghi công cạnh nút; lane đánh số cạnh ma trận, chú giải dưới ma trận; `annotation_snapshot.features` kèm cả hai release |
| Test | `ANN-` mới: cổng giấy phép, ánh xạ toạ độ, ghi công hiển thị trên giao diện và trong export | ANN-02 (3 ca), ANN-03 (7 ca), ANN-04 (6 ca) ở `tests/test_uniprot_features.py`; 8 ca Vitest; 1 ca Playwright trên backend thật |

**Quyết định hình dạng của mục này.** Feature là release **2026_04**, chuỗi tham chiếu của ứng dụng là **2026_03**.
Toạ độ feature chỉ đúng với protein không đổi chuỗi giữa hai release, nên ETL so **từng chuỗi** và chỉ nạp phần khớp
(20 428/20 431 protein thật), **không bao giờ tự chỉnh lệch**. Ba protein không so sánh được được ghi tên kèm lý do
để giao diện trả `sequence_not_comparable` thay vì một lớp rỗng. 41 feature UniProt đặt trên isoform nằm ngoài chuỗi
phục vụ bị **loại và đếm**, không cắt về residue cuối. Xem DEVIATIONS §26.

### 2.5 Xem cấu trúc 3D · 4 ngày · ETL+FE · đợt 3 — ✅ xong 23/11

| Việc | Chi tiết | Đã làm 23/11 |
| --- | --- | --- |
| Dữ liệu | AlphaFold DB (CC BY 4.0): ETL tải sẵn cho protein đã chọn, **hoặc** nút tải theo yêu cầu (opt-in, chỉ gửi accession, báo rõ cho người dùng — R-3) | **Cả hai** (Trọng chọn): `etl/fetch_alphafold.py` tải sẵn 176 protein có nhãn đo → **164 dùng được, 25,9 MB gz**, ghim SHA-256 từng file + hash chuỗi tham chiếu; đường tải theo yêu cầu phía server tắt mặc định (`DF_ALPHAFOLD_FETCH`) |
| FE | Viewer tự host (Mol\* MIT hoặc 3Dmol.js BSD; chốt sau khi kiểm CSP vì cần WebGL/worker/wasm); tô màu residue theo footprint, hiện pLDDT, chọn residue đồng bộ với ô ma trận | **3Dmol.js 3.0.0** (không có WebAssembly; worker chỉ dùng cho surface, không dùng ở đây). Nạp động. Tô theo footprint (thang của ma trận) hoặc theo pLDDT (bốn dải màu của AlphaFold); bấm residue chọn vị trí trong ma trận |
| Nhãn | "Mô hình dự đoán bằng AlphaFold; vùng pLDDT < 70 là không tin cậy" | Đặt **trên** khung xem, hiện trước cả khi mở. Không phải cảnh báo hình thức: **54/164** model có pLDDT tổng thể dưới 70 |
| Rủi ro | Nếu phải nới CSP (`wasm-unsafe-eval`) thì ghi DEVIATIONS và cân nhắc bỏ tính năng; kích thước bundle tăng đáng kể | **Không phải nới CSP** — giữ nguyên `script-src 'self'`; đã kiểm trong trình duyệt thật với policy thật, 0 vi phạm và 0 lỗi trang. Thư viện tách thành chunk riêng, trang kết quả không tải |
| Test | `VIZ-05` tô màu khớp giá trị footprint; `VIZ-06` không có request ra ngoài khi chưa opt-in; CSP không có `unsafe-inline`/`unsafe-eval` cho script | `VIZ-05` 19 ca backend + 4 ca Vitest (màu đối chiếu đúng `footprint()` theo toạ độ protein); `VIZ-06` 5 ca Vitest + 6 ca backend + 1 ca e2e thật dựng model 2 MB dưới CSP thật |

**Quy tắc khoa học, giống 2.4.** Chỉ phục vụ model phủ **toàn bộ** protein và có chuỗi trùng byte-for-byte với chuỗi
đang phục vụ; manifest lưu SHA-256 của chuỗi đó và API kiểm lại **tại thời điểm trả lời**, nên nạp lại tham chiếu
không thể âm thầm làm model lệch residue. Năm trạng thái được giữ tách bạch (chưa chuẩn bị / AlphaFold không có /
chỉ có fragment / khác chuỗi / bản triển khai không có kho). **Không chỉnh lệch, không ghép fragment.**

### 2.6 Gợi ý đột biến nên đo · 2 ngày · BE+FE · đợt 2 · phụ thuộc 1.3, 2.2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | Xếp hạng ứng viên trong một tile theo: (a) điểm cao nhưng phân tán seed lớn, (b) hai model bất đồng mạnh, (c) có biến thể ClinVar ở vị trí đó. Trả kèm lý do từng ứng viên |
| FE | Panel "Ứng viên để kiểm chứng", xuất CSV để đưa vào hồ sơ thí nghiệm |
| Nhãn | "Danh sách ưu tiên hồi cứu, mang tính development; không phải thiết kế thí nghiệm đã được kiểm chứng" đứng trước danh sách |
| Quy tắc | Chỉ xếp hạng; **không** dùng kết quả đo quay lại cập nhật model (R-7) |
| Test | Thứ hạng tái lập được với cùng đầu vào; mỗi ứng viên có lý do; không có ứng viên nào từ tile ngoài miền trừ khi override |

---

## 4. Nhóm 3 — Dữ liệu và tích hợp

### 3.1 Nhập trực tiếp từ MaveDB theo URN · 3 ngày · BE+FE · đợt 3 — ✅ xong 23/11

| Việc | Chi tiết |
| --- | --- |
| BE | Ô nhập URN → tải score set (opt-in, chỉ gửi URN — R-3), ánh xạ sang schema import hiện có, giữ nguyên quy trình kiểm tra và xác nhận trước khi lưu (FR-28) |
| Dữ liệu | 26 score set CC0 đã có trong `data/raw/mavedb` dùng làm fixture offline cho test |
| Quy tắc | Ghi lại URN, phiên bản, ngày tải, hash tệp; dữ liệu đặt trong dự án, không trộn vào dữ liệu tham chiếu (NFR-13) |
| Test | `DATA-01` fixture offline ánh xạ đúng; `DATA-02` không có request khi chưa opt-in; `DATA-03` endpoint không tương thích bị tách riêng (FR-30) |

### 3.2 Cập nhật dữ liệu tham chiếu có phiên bản · 3 ngày · ETL+BE+FE · đợt 3 — ✅ xong 23/11

| Việc | Chi tiết |
| --- | --- |
| ETL | Nạp được snapshot ClinVar mới bên cạnh bản cũ, giữ `clinvar_file_date`; báo cáo khác biệt (thêm/bớt/đổi phân loại) trong vùng tile |
| Quy tắc | Snapshot phân tích cũ **không đổi** (A-6): vẫn đọc đúng phiên bản chú giải tại thời điểm chạy |
| FE | Trang Data & sources hiện phiên bản đang dùng và bản mới có sẵn, kèm tóm tắt khác biệt |
| Test | `DATA-04` mở lại phân tích cũ sau khi cập nhật → chú giải không đổi; `DATA-05` báo cáo khác biệt khớp với đếm trực tiếp trên dữ liệu |

### 3.3 FASTA nhiều bản ghi / nhiều protein trong một job · 2 ngày · BE+FE · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | Chế độ job nhận nhiều bản ghi FASTA hoặc nhiều accession; mỗi protein là một nhóm item, giữ nguyên giới hạn tổng (NFR-07) và báo trước khối lượng |
| FE | Xem trước theo từng protein (số tile, vùng không phủ, trạng thái miền), kết quả nhóm theo protein |
| Test | `BATCH-` mới: giới hạn tổng được áp dụng; một protein lỗi không làm hỏng các protein khác; manifest xuất ra có cột protein |

### 3.4 CLI và client Python kèm notebook mẫu · 3 ngày · BE · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| CLI | `python -m api.cli predict|job|export|compare` dùng **chung** gói `degron_footprint`, gọi API local hoặc chạy trực tiếp (chế độ offline) |
| Client | Module Python mỏng + notebook mẫu: chấm một tile, gửi job, lấy kết quả kèm provenance |
| Quy tắc | Không thêm đường chấm điểm song song (D-9/RG-01): CLI gọi lại đúng mã của service |
| Test | `CLI-01` kết quả CLI bằng kết quả API (< 1e-9); `CLI-02` CLI không in chuỗi vào log; `CLI-03` notebook chạy được từ đầu đến cuối trên fixture |

### 3.5 Báo cáo PDF/HTML cho một phân tích · 2,5 ngày · BE+FE · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `GET /v1/analyses/{id}/report?format=html` dựng HTML tự chứa: ma trận (SVG nội tuyến), footprint track, bảng top-k, provenance đầy đủ, nhãn giới hạn, ghi công nguồn |
| PDF | Người dùng in từ trình duyệt (có CSS in). **Không** thêm trình dựng PDF phía server để giữ cài đặt gọn; ghi DEVIATIONS |
| Quy tắc | Báo cáo mang cùng nhãn và cảnh báo như trên màn hình, cảnh báo đứng trước số; có hash model và phiên bản nguồn |
| Test | `RPT-01` số trong báo cáo khớp API; `RPT-02` có đủ cảnh báo và ghi công; `RPT-03` HTML không gọi tài nguyên ngoài |

### 3.6 Gói dự án xuất/nhập · 3 ngày · BE+FE · đợt 3 — ✅ xong 22/11

| Việc | Chi tiết |
| --- | --- |
| BE | Xuất `.zip` gồm: metadata dự án, snapshot phân tích, job, dataset nhập (kèm tệp gốc), manifest SHA-256 và phiên bản schema |
| BE | Nhập: kiểm manifest, kiểm tương thích schema, **luôn tạo dự án mới** (không ghi đè), báo rõ mục nào không nhập được |
| Quy tắc | Không chứa trọng số model (có thể dựng lại); ghi rõ model id + hash để máy nhận kiểm tra |
| Test | `DATA-06` xuất rồi nhập trên máy sạch cho cùng số; `DATA-07` manifest hỏng bị từ chối; `DATA-08` schema cũ hơn báo lỗi rõ ràng |

---

## 5. Nhóm 4 — Vận hành, quản trị và chất lượng

### 4.1 Sao lưu và khôi phục một lệnh · 1,5 ngày · Ops · đợt 1 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| Script | `make backup` → một thư mục/tệp nén gồm: dump CSDL (`pg_dump` hoặc bản sao SQLite ở trạng thái nhất quán) + volume `workspace` + manifest SHA-256 + phiên bản schema và model id |
| Script | `make restore BACKUP=...` → kiểm manifest trước, từ chối khi schema không khớp, báo rõ cái gì sẽ bị ghi đè và **hỏi xác nhận** |
| Quy tắc | Không sao lưu trọng số model (dựng lại bằng ETL); bản sao lưu chứa chuỗi và dữ liệu nhập nên tài liệu phải nói rõ cách bảo quản |
| Test | `OPS-01` sao lưu → xoá volume → khôi phục → dữ liệu và số liệu khớp; `OPS-02` manifest hỏng bị từ chối; `OPS-03` không ghi đè khi chưa xác nhận |
| Nghiệm thu | Thực hiện trọn vòng trên Docker, ghi thời gian và dung lượng vào `tests/results/` |

### 4.2 Trang quản trị local · 2 ngày · BE+FE · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | `GET /v1/admin/status` (chỉ loopback): lần chạy ETL gần nhất và kết quả, model đã nạp + lý do model không nạp được, tình trạng worker và hàng đợi, số liệu cache, dung lượng CSDL/workspace, phiên bản migration |
| FE | Trang Admin hiển thị các mục trên kèm hành động an toàn: làm mới registry, chạy lại kiểm hash. **Không** có nút chạy ETL hay xoá dữ liệu từ giao diện |
| Quy tắc | Không hiển thị chuỗi, không hiển thị dữ liệu nhập; chỉ đếm và trạng thái |
| Test | `OPS-04` phản ánh đúng trạng thái sau khi dừng worker; `OPS-05` không có payload sinh học; `OPS-06` chặn truy cập không phải loopback |

### 4.3 Quy trình đưa model lên phục vụ có biên bản · 1,5 ngày · Tài liệu+BE · đợt 1 — ✅ xong 18/11

Đây là khoảng trống hiện tại: LoRA-D đang là model mặc định trên máy Trọng theo `.env`, nhưng chưa có biên bản.

| Việc | Chi tiết |
| --- | --- |
| Tài liệu | `system/serving-policy.md`: các bước candidate → kiểm parity → đo latency/RAM → đối chiếu giới hạn claim → **chữ ký/ghi nhận của Trọng và GVHD** → đổi mặc định. Nêu rõ: thứ hạng development không tự cho phép đổi model phục vụ (R-8) |
| BE | Khi khởi động, ghi log một dòng: model mặc định, nguồn (registry hay `DF_DEFAULT_MODEL_ID`), hash; `/healthz` hoặc trang Admin hiện thông tin này |
| Biên bản | Mẫu `system/app/serving-decision-<ngày>.md` (model, bằng chứng, giới hạn, người quyết định, ngày) |
| Nghiệm thu | Cấu hình hiện tại (LoRA-D mặc định) có **một** biên bản tương ứng, hoặc quay về npz; không để trạng thái không khớp hồ sơ |

### 4.4 Theo dõi mức đồng thuận với dữ liệu nhập · 2,5 ngày · BE+FE · đợt 3 · phụ thuộc 2.3 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | Với mỗi bản so sánh đã lưu, ghi lại MAE/Spearman/n và thời điểm; endpoint trả chuỗi thời gian theo dự án |
| FE | Biểu đồ theo thời gian kèm n từng điểm; cảnh báo khi chỉ số xấu đi đáng kể so với các lần trước |
| Quy tắc | **Chỉ cảnh báo**; không tự đổi model, không tự train lại (R-7, R-8). Cảnh báo ghi rõ "có thể do assay/điều kiện khác, không nhất thiết là model sai" |
| Test | `CMP-06` chuỗi thời gian khớp các bản so sánh đã lưu; `CMP-07` không có hành động tự động nào được kích hoạt |

### 4.5 Nhiều worker và ưu tiên job · 2 ngày · BE+Ops · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| BE | Hàng đợi hiện đã hỗ trợ nhiều worker (lease, `SKIP LOCKED` trên PG; `BEGIN IMMEDIATE` trên SQLite) — kiểm bằng chạy thật nhiều container worker |
| BE | Thêm `priority` cho job (tile đơn trước job dài), giới hạn số item đang chạy mỗi job để một job lớn không chiếm hết |
| Ops | `docker compose up -d --scale worker=N`; tài liệu nêu rõ RAM mỗi worker khi dùng LoRA-D (~500 MiB) |
| Test | `BATCH-` mới: 3 worker không xử lý trùng item; huỷ job vẫn đúng khi nhiều worker; ưu tiên được tôn trọng |

### 4.6 Kiểm accessibility thủ công và hồi quy giao diện bằng ảnh · 2 ngày · T · đợt 1 — ◐ một phần

| Việc | Chi tiết |
| --- | --- |
| A11Y | Kiểm tay toàn bộ UC-01…10: chỉ dùng bàn phím, kiểm với trình đọc màn hình (NVDA hoặc Orca), kiểm tín hiệu không dựa màu; ghi biên bản `system/app/a11y-manual-<ngày>.md` (A11Y-01…04) |
| Ảnh | Playwright snapshot ảnh cho các màn chính (light/dark, 1440/360) với ngưỡng sai khác nhỏ, dùng mock API để ổn định |
| Chụp lại | `e2e/screenshots.spec.ts` chụp lại bộ ảnh Phụ lục A sau khi đổi font Roboto (ảnh hiện tại là bản Fira) |
| Test | `UX-01` ảnh hồi quy; `UX-02` biên bản A11Y đầy đủ các mục đã kiểm, nêu rõ ai kiểm và ngày |

---

## 6. Nhóm 5 — Trải nghiệm người dùng

### 5.1 Hướng dẫn lần đầu và chú giải thuật ngữ · 2 ngày · FE · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| FE | Bảng chú giải tại chỗ cho PSI, ΔPSI, tile, cổng miền, calibration, top 10 % (nút "?" mở popover, có thể đóng bằng bàn phím) |
| FE | Hướng dẫn 4 bước khi mở lần đầu (tạo dự án → chọn protein → chấm tile → lưu), bỏ qua được, nhớ bằng `localStorage` |
| Quy tắc | Nội dung lấy từ `srs.md` §1.4 để không lệch định nghĩa; không thay cho nhãn giới hạn (R-1) |
| Test | `UX-03` popover đóng/mở bằng bàn phím, có `aria-describedby`; `UX-04` hướng dẫn chỉ hiện lần đầu; axe |

### 5.2 Phím tắt, nhớ bộ lọc và ghim shortlist · 2 ngày · FE · đợt 3 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| FE | Phím tắt: di chuyển trong ma trận bằng phím mũi tên (đã có), thêm chuyển chế độ xem, mở bảng, tìm kiếm; bảng phím tắt mở bằng `?` |
| FE | Nhớ bộ lọc bảng xếp hạng và shortlist theo từng phân tích (`localStorage`, chỉ id và tuỳ chọn hiển thị — **không** lưu chuỗi, NFR-09) |
| Test | `UX-05` phím tắt không xung đột với trình đọc màn hình; `UX-06` không có chuỗi trong `localStorage` |

### 5.3 Song ngữ Anh–Việt · 4 ngày · FE · đợt 3 — ◐ mã xong 29/11, chờ Trọng duyệt nhãn khoa học

| Việc | Chi tiết |
| --- | --- |
| FE | Lớp i18n nhẹ (từ điển JSON, không thêm thư viện nặng), bộ chọn ngôn ngữ, `lang` trên `html` |
| Quy tắc | **Nhãn khoa học và cảnh báo**: dịch phải giữ nguyên ý nghĩa và mức độ; mỗi nhãn giới hạn có bản dịch được duyệt, không rút gọn. Thuật ngữ bám `srs.md` §1.4. Export và provenance giữ tiếng Anh để khớp hồ sơ |
| Test | `UX-07` không còn chuỗi cứng tiếng Anh trong giao diện chính; `UX-08` nhãn cảnh báo có đủ hai ngôn ngữ; `UX-09` axe ở cả hai ngôn ngữ |
| Rủi ro | Công sức lớn, dễ lệch nghĩa ở nhãn khoa học. Cắt trước tiên nếu thiếu thời gian |

### 5.4 Chế độ trình bày cho buổi bảo vệ · 1 ngày · FE · đợt 2 — ✅ xong 18/11

| Việc | Chi tiết |
| --- | --- |
| FE | Bật/tắt bằng phím tắt: ma trận và footprint phóng to, ẩn bảng phụ, chữ lớn hơn; **giữ nguyên** nhãn giới hạn và cảnh báo (R-1) |
| Test | `UX-10` ở chế độ trình bày vẫn còn banner miền, cảnh báo và nhãn bằng chứng; axe |

---

## 6b. Nhóm 7 — Rà soát và đánh giá lại giao diện front-end · đợt UI — ☐ chưa làm

Thêm ngày 22/11/2026, cho trường hợp **UI đã có** (Workspace UI v2, `frontend/src/styles/tokens.css`). Bằng chứng
từ trình duyệt bằng **Playwright + axe** làm nền; phê bình heuristic bằng `ui-ux-pro-max` + `design-system`.

| # | Việc | Chi tiết | Tiêu chí nghiệm thu | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| 7.1 | Chốt tác vụ và phạm vi rà | Ba luồng thật: (a) chọn ô trên ma trận → đọc inspector → thêm shortlist; (b) gửi job protein → theo dõi → mở footprint; (c) nhập dữ liệu → xem so sánh. Màn: New analysis, Analysis, Job, Import/Compare, Model card, Admin | Danh sách màn và luồng ghi ở đầu biên bản | 0,25 ngày | [x] 22/11 — [ui-review-2026-11-22.md](system/app/ui-review-2026-11-22.md) §1 |
| 7.2 | Chụp hiện trạng | Playwright trên **bản sao** `dev.db` hoặc mock: 1440 px và 390 px, light/dark, trạng thái loading/empty/error và dữ liệu dài; chạy axe từng màn | Bộ ảnh "trước" + báo cáo axe lưu ở `system/app/docs/ui-review-<ngày>/` | 0,5 ngày | [x] 22/11 — 40 ảnh "trước" + `axe.json`, và lượt 2 đủ phạm vi: 68 tệp ở `after-round2/` gồm dark 390 px, luồng job/import/so sánh có dữ liệu, trạng thái loading và error; axe 0 vi phạm |
| 7.3 | Phê bình và xếp hạng | `ui-ux-pro-max` + `design-system` đối chiếu với Workspace UI v2 và tokens: phân cấp thị giác, mật độ, typography, khoảng cách, responsive, bàn phím/focus, trạng thái rỗng/lỗi. Mỗi vấn đề: màn, mức nghiêm trọng, ảnh bằng chứng, đề xuất sửa bằng component/token sẵn có | Biên bản `system/app/ui-review-<ngày>.md` có bảng vấn đề xếp hạng; nêu rõ vấn đề nào chạm R-1/R-2 (không được đổi) | 1 ngày | [x] 22/11 — [ui-review-2026-11-22.md](system/app/ui-review-2026-11-22.md): 26/40 Nielsen, V-1…V-5 (2 × P1, 3 × P2); chạy một ngữ cảnh, không subagent |
| 7.4 | Sửa nhóm vấn đề lớn nhất | Sửa tối đa khoảng 5–8 vấn đề ảnh hưởng lớn nhất; **không đổi** thang màu khoa học, nhãn giới hạn đứng trước số, banner miền (R-1, R-2); không thêm thư viện UI | Ảnh trước/sau cùng đường dẫn; axe không tăng lỗi; ghi DEVIATIONS nếu lệch thiết kế | 2 ngày | [x] 22/11 — **V-1…V-5 xong**, cộng V-6/V-7 (hai lỗi tương phản serious có từ trước) tìm thêm khi mở rộng phạm vi axe. DEVIATIONS §18, §20; ảnh trước/sau ở `docs/ui-review-2026-11-22/{,after,after-round2}/` |
| 7.5 | Kiểm lại và cập nhật chuẩn | Cập nhật có chủ đích ảnh chuẩn UX-01 (`visual.spec.ts`); chạy Vitest, Playwright mock (gồm axe, 360 px), `make docker-e2e` hai model; kiểm tay bàn phím trên luồng (a)–(c) (gộp với 4.6 nếu được) | Biên bản `acceptance-system-<ngày>` mới; bộ ảnh mới chuyển sang plan-report 6.7 | 1 ngày | [~] 22/11 — cổng §8 chạy lại đủ: PG **353**/19 skip, SQLite **372**, Vitest **223/223**, Playwright mock **41/41**, e2e thật npz **15/15** và LoRA-D **14**+1 skip; biên bản [acceptance-system-2026-11-22](system/app/acceptance-system-2026-11-22.md) §3c. **Còn kiểm tay bàn phím/trình đọc màn hình** (gộp 4.6) |

Test mới: `UX-11` ảnh trước/sau cho mỗi vấn đề đã sửa; `UX-12` axe không có lỗi mức serious/critical trên các màn
trong 7.1.

**Công cụ (22/11/2026):** `impeccable`, `frontend-design`, `webapp-testing` đã cài ở `.claude/skills/`
(chỉ skill, không hook, telemetry tắt); Playwright 1.64.1 + `@axe-core/playwright` và ba browser đã sẵn.
Ba skill này chưa theo dõi trong git (Q-10: không tự commit).

---

## 6c. Nhóm 8 — Triển khai thật trên gói free tier · đợt 4 · ◐ 30/11: 8.1–8.4 xong, 8.5/8.7 chờ Trọng, 8.6 (D11) **tạm hoãn**

Thêm ngày 22/11/2026. Chỉ làm **sau khi** sản phẩm hoàn thiện (nhóm 1–5, đợt UI) và có **D-S1**. Mục tiêu là một bản
**demo công khai có giới hạn**, không phải dịch vụ có SLA. Phân quyền (§6d, ít nhất 9.1–9.4) phải xong **trước** khi mở
cổng ra Internet.

| # | Việc | Chi tiết | Tiêu chí nghiệm thu | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| D-S1 | Quyết định đổi phạm vi | Biên bản `system/scope-change-<ngày>.md`: mục đích bản công khai (demo bảo vệ/cho nhóm nghiên cứu), ai được dùng, dữ liệu người dùng gửi lên được lưu bao lâu, model nào phục vụ, thời gian chạy dự kiến. Cập nhật SRS §1.3, CON-8, NFR-09 cho profile công khai | Trọng ký; GVHD ghi nhận riêng (có hoặc "chưa có") | 0,5 ngày | [x] 29/11 — [scope-change-2026-11-29.md](system/scope-change-2026-11-29.md): Trọng chốt Q1–Q10; GVHD đã ghi nhận (theo Trọng) |
| 8.1 | Chọn nhà cung cấp | So sánh trên **điều khoản tại thời điểm triển khai** (free tier thay đổi thường xuyên; phải kiểm lại trang chính thức, không dựa vào số trong file này). Ứng viên: AWS EC2 free tier/credit cho tài khoản mới; Oracle Cloud Always Free (máy ARM nhiều RAM, cần image arm64); Google Cloud e2-micro; nền tảng container có gói miễn phí (Hugging Face Spaces CPU, Render, Fly.io). Tiêu chí: RAM/CPU đủ cho API + worker + PostgreSQL, ổ đĩa cho dữ liệu tham chiếu, có IP/tên miền và TLS, thời hạn miễn phí, rủi ro bị tính tiền | Bảng so sánh có link điều khoản và ngày kiểm; Trọng chọn | 0,5 ngày | [x] 30/11 — [deploy-options-2026-11-30.md](system/deploy-options-2026-11-30.md): 6 ứng viên có link điều khoản và ngày kiểm; chọn **Oracle Always Free A1 2 OCPU/12 GB** theo đề xuất (Trọng uỷ quyền 30/11) |
| 8.2 | Ngân sách tài nguyên | Đo trên máy tương đương gói đã chọn: RAM/CPU khi chạy npz và LoRA-D. Bằng chứng hiện có: LoRA-D p95 ≈ 28,1 s/tile với 6 luồng (`latency-lora-after.json`), ~500 MiB RAM mỗi worker. Gói 1 vCPU/1 GiB **nhiều khả năng không phục vụ được LoRA-D** → đề xuất npz mặc định, LoRA-D tắt hoặc chỉ cho job có giới hạn | Tệp đo `tests/results/deploy-sizing-<gói>.json`; quyết định model phục vụ theo `serving-policy.md` (biên bản mới cho profile công khai) | 1 ngày | [x] 30/11 — `tests/results/deploy-sizing-oracle-a1.json` (mô phỏng 2 nhân/12 GB trên x86): npz p95 20,2 ms, LoRA-D p95 46,1 s; RAM tổng ≈ 1,3 GB; [biên bản phục vụ public](system/app/serving-decision-2026-11-30-public.md) npz mặc định, LoRA-D tắt (chờ Trọng ký) |
| 8.3 | Profile `public` | Từ profile `vps` hiện có (**chưa kiểm**): reverse proxy có TLS tự động (ví dụ Caddy/Let's Encrypt), chỉ mở 80/443; DB, worker, API không lộ ra ngoài; secrets qua biến môi trường/secret store, không trong image; CSP, CORS theo tên miền; giới hạn kích thước request và tần suất theo người dùng/IP; image arm64 nếu chọn ARM | `docker compose --profile public` chạy được trên máy sạch; quét cổng chỉ thấy 80/443 | 2 ngày | [x] 30/11 — `compose.public.yml` + `deploy/Caddyfile` (bỏ profile `vps`); chạy trên máy local với bản sao dữ liệu: HTTPS, header, admin 403 ở biên, chỉ 80/443 (+8080 loopback) — `tests/results/public-profile-local-2026-11-30.json`; image arm64 build được; SEC-07; DEVIATIONS §39 |
| 8.4 | Quyền riêng tư và dữ liệu tham chiếu | Trang điều khoản/quyền riêng tư: chuỗi và dữ liệu nhập được lưu ở đâu, bao lâu, ai xem được, cách xoá. Thời hạn lưu cho tài khoản không hoạt động. Kiểm lại giấy phép **phân phối công khai** của từng nguồn tham chiếu (ClinVar, UniProt, dữ liệu GPS) qua cổng ETL-03; nguồn `redistribution_ok: false` không phục vụ | Trang hiển thị trước khi đăng ký; bảng giấy phép theo nguồn | 1 ngày | [x] 30/11 — `/privacy`, `/terms` hiện trước form đăng ký (D5); `/v1/sources` ở `accounts` chỉ nêu nguồn có giấy phép phân phối công khai (PUB-01); sổ `data/README.md` 30/11 |
| 8.5 | Vận hành tối thiểu | Sao lưu định kỳ (dùng lại 4.1) ra nơi riêng; healthcheck và tự khởi động lại; log không chứa chuỗi; cảnh báo chi phí/billing alarm ở mức 0 đồng; quy trình cập nhật (build → test → deploy) và rollback | Thử khôi phục từ bản sao lưu trên máy mới; billing alarm đã bật (ảnh chụp do Trọng cung cấp) | 1 ngày | [~] 30/11 — sao lưu mã hoá `ops/public-backup.sh` + timer systemd, healthcheck/`restart`, quy trình cập nhật/rollback trong `DEPLOY.md`, quét tài khoản 30 ngày (AUTH-11). **Chờ Trọng:** bật budget alarm (ảnh chụp), cài `age`, thử khôi phục trên máy mới |
| 8.6 | Kiểm thử trên môi trường thật | Smoke + e2e trên tên miền thật; kiểm TLS, header bảo mật, giới hạn tần suất, phân quyền (ma trận 9.6) từ bên ngoài; đo latency thực tế | Biên bản `acceptance-deploy-<ngày>.{md,json}` | 1 ngày | [ ] **tạm hoãn 30/11/2026** (Trọng) — chưa tạo tài khoản đám mây/tên miền/SMTP; khi tiếp tục: làm theo `system/DEPLOY.md` §1–§9 rồi Claude chạy e2e qua HTTPS và lập `acceptance-deploy-<ngày>` |
| 8.7 | Tài liệu | `system/DEPLOY.md`: chọn gói, tạo máy, DNS, biến môi trường, triển khai, cập nhật, gỡ bỏ hoàn toàn (để không bị tính tiền) | Người khác làm theo được trên tài khoản mới | 0,5 ngày | [~] 30/11 — [system/DEPLOY.md](system/DEPLOY.md) đủ các bước tới gỡ bỏ hoàn toàn; tiêu chí "người khác làm theo được" chỉ kiểm được khi Trọng làm D11 |

Đưa vào luận văn: nếu xong trước hạn nộp → Ch.3 thêm góc nhìn triển khai công khai, Ch.4B thêm kết quả 8.6, Phụ lục A
thêm hướng dẫn triển khai; nếu không → một đoạn ở Future Work (plan-report P-7/P-8). Không viết "đã triển khai" khi
chưa có biên bản 8.6.

---

## 6d. Nhóm 9 — Tài khoản và phân quyền người dùng · đợt 4 · ◐ 30/11: 9.1–9.6 xong, 9.7 phần luận văn chờ P-8

Thêm ngày 22/11/2026. Bắt buộc khi có bản công khai (§6c). Ở profile local, chế độ một người vận hành tin cậy giữ
nguyên (R-11).

**Actor đề xuất** (chốt ở 9.1):

| Actor | Ai | Được làm | Không được làm |
| --- | --- | --- | --- |
| Khách (Guest) | Người chưa đăng nhập | Xem trang giới thiệu, model card, nguồn dữ liệu, điều khoản; (tuỳ D-S1) chạy **demo** trên tile mẫu có sẵn, không lưu | Gửi chuỗi tự do, tạo dự án, chạy job, nhập dữ liệu, xuất |
| Nhà nghiên cứu (Researcher) | Người dùng đã đăng ký và được kích hoạt | Mọi UC-01…UC-10 trên **dự án của mình**; chạy phân tích/job trong hạn mức; nhập, so sánh, xuất; xoá dữ liệu và tài khoản của mình | Xem dự án người khác; đổi model mặc định; xem trang quản trị |
| Quản trị viên (Administrator) | Trọng hoặc người được giao | Kích hoạt/khoá tài khoản, đặt hạn mức, xem trạng thái hệ thống (4.2), làm mới registry, đổi model mặc định **theo** `serving-policy.md`, xem nhật ký kiểm toán | Xem chuỗi, dữ liệu nhập hay kết quả của người dùng (chỉ đếm và trạng thái, như 4.2); chạy ETL/train từ giao diện |
| *(tuỳ chọn)* Thành viên dự án: Chủ/Biên tập/Xem | Nhà nghiên cứu được mời vào dự án | Theo vai trò trong dự án | — chỉ làm nếu D-S1 chọn chia sẻ dự án; nếu không, mỗi dự án chỉ có chủ |

| # | Việc | Chi tiết | Tiêu chí nghiệm thu | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| 9.1 | Chốt mô hình quyền | Bảng actor × quyền × tài nguyên (dự án, phân tích, job, dataset, model, admin); quyết định có chia sẻ dự án và demo cho Khách không. Cập nhật `system/srs.md` (actor, UC mới: Đăng ký/Đăng nhập, Quản lý tài khoản, Quản trị người dùng, Quản lý hạn mức) | Trọng duyệt bảng quyền | 0,5 ngày | [x] 29/11 — bảng "Access model" + UC-14…19 + FR-71…89 trong `system/srs.md`, AUTH-/RBAC- trong test-plan §6.3, db-design §10j; **Trọng duyệt bảng 29/11** (gồm 5 điểm Claude đặt, biên bản D-S1 §7) |
| 9.2 | Xác thực | Đăng ký/đăng nhập/đăng xuất, mật khẩu băm Argon2id hoặc bcrypt, phiên qua cookie `HttpOnly`/`Secure`/`SameSite` (hoặc OIDC nếu chọn), chống dò mật khẩu (giới hạn tần suất), đặt lại mật khẩu; kích hoạt do admin duyệt hoặc mã mời để tránh lạm dụng | Contract-first (R-4); test `AUTH-` | 2 ngày | [x] 30/11 — `/v1/auth/*` (contract-first), Argon2id, phiên cookie, xác minh + đặt lại qua email (outbox/SMTP nền), khoá sau 5 lần sai, xoá tài khoản chuyển/xoá dự án, `admin_cli create-admin`; AUTH-01…10, 12…14 (`tests/test_auth.py`, 18 ca); PG 523/20 skip, SQLite 542/1 skip; host `local` và `accounts` 526/1 skip; DEVIATIONS §35. AUTH-11 → D10, mã đặt lại của admin → D4 |
| 9.3 | Phân quyền | Kiểm quyền ở **tầng API** cho mọi endpoint (không chỉ ẩn nút ở giao diện); mọi truy vấn lọc theo chủ sở hữu để chống IDOR; worker kiểm chủ sở hữu khi ghi kết quả; endpoint admin chỉ cho Administrator | Ma trận test endpoint × actor (9.6) pass | 2 ngày | [x] 30/11 — `api/access.py` (quy tắc cho mọi route, kiểm lúc khởi động), lọc theo thành viên trong CSDL, 403/404 theo bảng D1, hạn mức `api/quota.py`, worker kiểm người gửi, route chia sẻ/lời mời/quản trị người dùng; RBAC-01…12 (`tests/test_rbac.py`, ma trận 78 route × 7 actor); DEVIATIONS §36 |
| 9.4 | CSDL | Migration mới: `app_user`, `role`/cột vai trò, `owner_id` trên dự án (và `project_member` nếu chia sẻ), `audit_log`, hạn mức; dữ liệu local hiện có gán cho một tài khoản chủ khi chuyển profile; up/down sạch trên SQLite và PG 16 (R-5) | `make docker-test` hai backend | 1 ngày | [x] 30/11 — migration `0012` + ORM, `api.admin_cli assign-owner`, backup đếm bảng mới; up/down sạch PG + SQLite (Docker PG 496/20 skip, SQLite 515/1 skip); **CSDL Docker thật đã nâng lên `0012` ngày 30/11** sau `make backup` (`backup-20261130T030147Z`), build lại `backend:1` và `web`, e2e thật 17 pass + 1 skip (xem §10); DEVIATIONS §34 |
| 9.5 | Giao diện | Màn đăng nhập/đăng ký, hồ sơ, xoá tài khoản; trang quản trị người dùng; thông báo khi vượt hạn mức; ẩn chức năng theo vai trò (bổ sung, không thay kiểm quyền ở API) | e2e + axe; giữ nhãn giới hạn (R-1) | 1,5 ngày | [x] 30/11 — Đăng nhập/Đăng ký/Xác minh/Quên–đặt lại/Tài khoản, thành viên dự án, quản trị người dùng, trang Khách, quyền riêng tư/điều khoản; Vitest 319, Playwright mock 50/50 (gồm axe hai theme, 360 px); i18n `account.json`; DEVIATIONS §37 |
| 9.6 | Kiểm thử bảo mật | `RBAC-` ma trận endpoint × actor (cho phép/từ chối); thử truy cập chéo dự án; CSRF, phiên hết hạn; nhật ký kiểm toán không chứa chuỗi; dò mật khẩu bị chặn | Toàn bộ ma trận pass; kết quả trong `acceptance-system-<ngày>` | 1 ngày | [x] 30/11 — `/security-review` + lọc; 2 lỗi bảo mật sửa + 1 lỗi do e2e thật bắt; ma trận RBAC pass PG + SQLite + `accounts`; biên bản [acceptance-system-2026-11-30](system/app/acceptance-system-2026-11-30.md); DEVIATIONS §38 |
| 9.7 | Đồng bộ luận văn | Cập nhật Ch.1 (sơ đồ use case tổng thể, đặc tả UC có actor Khách/Nhà nghiên cứu/Quản trị viên, NFR bảo mật), Ch.3 (kiến trúc, PDM có bảng người dùng/vai trò), Ch.4B (test `AUTH-`/`RBAC-`) → plan-report P-8, 6.1, 6.3, 6.4, 6.5 | Thông tin actor trong báo cáo khớp bảng 9.1 và SRS | 1 ngày | [~] 30/11 — phần hệ thống đồng bộ (srs, test-plan, db-design, ui-design, api-spec, INSTALL, DEVIATIONS, remaining-work); danh sách thay đổi cho Ch.1/Ch.3/Ch.4B/Phụ lục A ở [handoff-blockD-2026-11-30.md](system/handoff-blockD-2026-11-30.md); `report/` chưa sửa |

---

## 6e. Nhóm 10 — Sửa theo lượt dùng thử của Trọng · đợt UI — ✅ xong 24/11/2026

Thêm ngày **23/11/2026**, từ một lượt Trọng tự dùng app sau khi 2.4 và 2.5 xong. Khác nhóm 7 ở chỗ nguồn vấn đề là
**người dùng thật thao tác**, không phải phê bình heuristic. Bốn phương án đã được Trọng chốt trong cùng phiên
(xem nhật ký §10); hai mục còn lại không có phương án thay thế đáng kể nên lấy mặc định ghi ở đây.

**Ràng buộc chung cho cả nhóm:** không đổi thang màu khoa học, không bỏ nhãn giới hạn đứng trước số (R-1, R-2);
không bỏ ghi công nguồn (W-6, FR-18/FR-66/FR-67) — chỉ được đổi **chỗ đặt** và **độ dài hiển thị mặc định**, không
được xoá nội dung khỏi giao diện lẫn khỏi export.

| # | Việc | Phương án đã chốt | Tiêu chí nghiệm thu | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| 10.1 | Icon trên bản đồ tile (`/protein/`) | **Vẽ glyph vào từng ô.** Hiện `●` `▨` `◌` `○` ngay trong ô tile cạnh số thứ tự, đúng như legend đang hứa. Hiện legend liệt kê glyph nhưng ô chỉ vẽ pattern CSS, nên người đọc không đối chiếu được | Mỗi ô có glyph khớp `domain_status`; legend và ô nói cùng một thứ; phân biệt được không chỉ bằng màu (ui-design §5); axe không tăng lỗi; glyph không lọt vào tên có thể đọc được của nút (tránh đọc hai lần) | 0,25 ngày | [x] 24/11 — glyph trong ô (`.tile__glyph`), `aria-hidden` vì nhãn nút đã nói trạng thái; `UX-14` |
| 10.2 | Tạo dự án ngay khi lưu phân tích | Thêm lối tạo dự án **trong** hộp thoại "Save to project". Hiện khi chưa có dự án nào, hộp thoại chỉ báo "Create a project first" và người dùng phải rời trang, tạo dự án, quay lại | Lưu được từ trạng thái chưa có dự án nào mà không rời hộp thoại; dự án mới được chọn sẵn; tên trùng/rỗng báo lỗi tại chỗ; không đổi `POST /v1/projects` | 0,5 ngày | [x] 24/11 — `ProjectPicker` tạo dự án tại chỗ, chọn sẵn dự án mới; focus quản lý bằng ref (không `autoFocus`); `HIST-04` 2 ca |
| 10.3 | Chi tiết một ô ma trận | Thêm **ba** thứ: (a) vị trí trong protein (ví dụ `K19M · residue 640`), (b) ClinVar và UniProt feature của ô đó **kể cả khi lớp phủ đang tắt**, (c) percentile và so sánh với trung bình 19 thay thế cùng vị trí. **Không** thêm trạng thái training (đã có cảnh báo ở đầu trang) | Ba thông tin trên đúng với số của ma trận và của API; (b) không tự gọi thêm request khi lớp tắt — dùng dữ liệu đã có hoặc nêu rõ "bật lớp để xem"; mô tả cho trình đọc màn hình cập nhật cùng | 0,75 ngày | [x] 24/11 — residue trong protein, percentile + so trung bình vị trí, ClinVar/UniProt kể cả khi tắt lớp (không gọi thêm request); `UX-15` 4 ca |
| 10.4 | Tìm kiếm và sắp xếp dự án | Thêm ô tìm theo tên và chọn thứ tự (mới nhất / tên / số phân tích). **Cần sửa contract trước (R-4)**: `GET /v1/projects` hiện chỉ có `offset`/`limit` | Tìm và sắp xếp chạy ở **backend** (không lọc trên một trang đã tải); tham số mới có trong `openapi.yaml` và `schema.d.ts`; chuỗi tìm kiếm được khử ký tự điều khiển; trang rỗng có thông báo riêng | 0,75 ngày | [x] 24/11 — `q` + `sort` trong `openapi.yaml`, lọc/sắp xếp **ở CSDL**, khớp chữ theo nghĩa đen; `HIST-05` 5 ca backend + 3 ca Vitest |
| 10.5 | Lớp UniProt: tách bối cảnh khỏi vị trí | **Tóm tắt + band cục bộ.** Feature phủ **trọn** 28 residue chuyển xuống một dòng "bối cảnh của tile này" (liệt kê tên); chỉ vẽ band cho feature chiếm **một phần** tile. Lý do: band chỉ có nghĩa khi nó chỉ ra được vị trí — tile 10 của `P04637` trả 5 feature thì cả 5 đều là Region phủ trọn tile, vẽ ra 5 dải full-height chồng nhau và lấn át Modified residue / Cross-link / Motif | Tile chỉ có feature phủ trọn thì **không** vẽ band, chỉ có dòng tóm tắt, và vẫn **không** phải trạng thái `no_match`; tile hỗn hợp hiện cả hai; thứ tự lane không đổi giữa các tile; ANN-03/04 cũ vẫn pass | 0,75 ngày | [x] 24/11 — feature phủ trọn tile đưa xuống dòng tóm tắt, chỉ vẽ band cho feature cục bộ; thật: `P04637` t11 còn 3 band thay vì 7; `ANN-05` 3 ca |
| 10.6 | Giảm chữ trên giao diện | **Gấp vào sau "?".** Giữ một dòng ngắn tại chỗ, đẩy phần giải thích dài vào popover `?` sẵn có; gộp **bốn** khối đang nói lặp ý "không phải validation / không chẩn đoán" (nhãn evidence, banner Top 10, gạch đầu dòng disclaimer, footer) thành một chỗ. Kèm sửa lỗi **lớp `.label` không có luật CSS nào** trong `ui.css`/`tokens.css`, nên mọi nhãn banner dính liền chữ phía sau: "WarningThis tile is…", "ErrorSomething went wrong", "Not scored…", "Override…" — **12 chỗ ở 7 tệp** | Trang kết quả giảm ít nhất một phần ba số dòng mô tả ở trạng thái mặc định (**đạt 30 %**, xem ghi chú dưới bảng); **mọi câu bị gấp vẫn đọc được** bằng bàn phím và trình đọc màn hình; không câu nào biến mất khỏi export/snapshot; UX-13 và các test ghi công hiện có vẫn pass | 1 ngày | [x] 24/11 — `Explain` gấp 4 khối dài; gộp 2 dòng ghi công; sửa lớp `.label` (CSS + khoảng trắng DOM, 12 chỗ); `UX-16` 10 ca. Chữ mặc định **1358 → 947 ký tự (−30 %)** |

**Ghi chú 10.6 (24/11):** mức giảm đo được là **30 %** (1358 → 947 ký tự văn mô tả ở trạng thái mặc định của trang
kết quả), không phải 33 % như tiêu chí ban đầu. Lý do: phần còn lại **là chữ bắt buộc** — cảnh báo W-2 (111), nhãn
evidence W-5/R-1 (141), nghĩa vụ ghi công ClinVar + UniProt W-6 (144), disclaimer trong khối provenance mà
`ui-design.md` §200 ghi là "always visible" (108), và dòng chân trang toàn ứng dụng (123); cộng 627/947 ký tự.
Phần **được phép** rút đã giảm từ ~645 xuống ~234 ký tự, tức **−64 %**. Ép thêm chỉ còn cách bỏ một câu bắt buộc,
nên dừng ở đây và ghi lại con số thật thay vì sửa cho khớp tiêu chí.

**Tổng ước lượng: ~4 ngày.** Thứ tự đề xuất: 10.6 → 10.5 (hai mục ảnh hưởng tới đọc hiểu kết quả) → 10.3 → 10.1 →
10.2 → 10.4.

Test mới: `UX-14` glyph trong ô khớp trạng thái và legend; `UX-15` chi tiết ô có ba thông tin mới và khớp số của
ma trận; `UX-16` số dòng mô tả mặc định giảm và mọi câu bị gấp vẫn truy cập được; `HIST-04` tạo dự án trong hộp
thoại lưu; `HIST-05` tìm kiếm/sắp xếp chạy ở backend; `ANN-05` feature phủ trọn tile đi vào dòng tóm tắt chứ không
thành band.

---

## 7. Rủi ro và phương án cắt

| Rủi ro | Dấu hiệu | Phương án |
| --- | --- | --- |
| Deadline bảo vệ (D-2) đến sớm | Chưa xong đợt 1 trước tuần cuối | Cắt theo thứ tự: 2.3 → 3.5 → 1.3 → 2.1; giữ 1.1, 1.2, 4.3, 4.6 vì liên quan tính đúng đắn hồ sơ |
| LoRA-D vẫn chậm sau 1.4 | p95 > 15 s/tile | Ghi số thật; giữ npz làm mặc định; quét protein dài coi là ngoài phạm vi thực dụng |
| Tối ưu làm đổi số | Parity > 1e-5 | Bắt buộc model id mới và đánh giá lại; không im lặng đổi hành vi (R-8) |
| Nguồn dữ liệu mới không rõ giấy phép | gnomAD/ELM | Không nạp; ghi lý do vào `data/README.md` và DEVIATIONS |
| ~~Viewer 3D xung đột CSP~~ **đã loại 23/11** | Cần `wasm-unsafe-eval` | Không xảy ra: 3Dmol.js không có WebAssembly, CSP giữ nguyên `script-src 'self'`; đã kiểm trong trình duyệt thật, 0 vi phạm (DEVIATIONS §27) |
| Test hồi quy ảnh hay báo động giả | Khác biệt do font/antialias | Ngưỡng sai khác theo từng màn, chỉ chạy trên Chromium |
| Cache đĩa làm lộ chuỗi | Bật nhầm trong bản cài của người khác | Mặc định tắt, có cảnh báo trong INSTALL, test `CACHE-04` |
| i18n làm lệch nghĩa nhãn khoa học | Bản dịch rút gọn | Duyệt từng nhãn giới hạn; cắt 5.3 nếu không đủ thời gian |
| Rà giao diện làm đổi quy tắc khoa học | Đề xuất đổi thang màu, bỏ nhãn trước số | Ghi là "không áp dụng" trong biên bản 7.3 (R-1, R-2) |
| Free tier không đủ tài nguyên | OOM, latency rất cao | npz mặc định, tắt LoRA-D ở profile công khai; hoặc chỉ demo trong thời gian bảo vệ |
| Bị tính tiền ngoài ý muốn | Hết hạn free tier, vượt băng thông/ổ đĩa | Billing alarm mức 0; ghi ngày hết hạn; 8.7 có hướng dẫn gỡ bỏ hoàn toàn |
| Lộ dữ liệu người dùng khi công khai | IDOR, cấu hình sai CORS/cổng | Không mở cổng khi 9.3/9.6 chưa pass; quét cổng ở 8.3 |

---

## 8. Mốc nghiệm thu từng đợt

Mỗi đợt kết thúc bằng:

1. `make docker-test` (PostgreSQL) và `make docker-test DF_TEST_BACKEND=sqlite` — ghi số case thực tế.
2. `npx vitest run`, `npx playwright test` (mock, gồm axe và ma trận trình duyệt).
3. `make docker-e2e` với **cả hai** model mặc định (npz và LoRA-D).
4. `npx tsc --noEmit`, `npx eslint .`, `ruff`, `mypy`.
5. Cập nhật `system/openapi.yaml`, `system/test-plan.md`, `system/db-design.md`, `system/ui-design.md`, `DEVIATIONS.md`,
   `INSTALL.md` cho phần đã đổi.
6. Biên bản `system/app/acceptance-system-<ngày>.{md,json}`: số case thực tế, số đo hiệu năng, những gì **chưa** kiểm.
7. Cập nhật §10 nhật ký của tệp này và mục liên quan trong [plan.md](plan.md).

Không đợt nào được phép đổi `scientific_status`, đóng G3 hay đổi model phục vụ mặc định nếu thiếu biên bản 4.3.

---

## 9. Hướng phát triển tương lai

**Chỉ xem xét sau khi hoàn thành nhóm 1–5.** Mỗi mục dưới đây **vượt phạm vi** đã chốt trong
[system/srs.md](system/srs.md) §1.3, nên trước khi làm phải có quyết định đổi phạm vi của Trọng và GVHD, ghi thành
biên bản riêng. Ghi vào phần "Hướng phát triển" của Kết luận luận văn, **không** ghi là tính năng đã có.

| # | Hướng | Vì sao hấp dẫn | Vì sao hiện bị loại | Điều kiện tiên quyết |
| --- | --- | --- | --- | --- |
| F-1 | Tài khoản, nhiều người dùng, chia sẻ dự án trong nhóm | Nhiều người cùng dùng một bản cài | SRS §1.3 loại; cần xác thực, phân quyền, cách ly dữ liệu, kiểm toán | **22/11: đã lập kế hoạch ở §6d (nhóm 9)**, chờ D-S1 |
| F-2 | Triển khai công khai (VPS/TLS/SLA), giới hạn tần suất theo người dùng | Người ngoài dùng thử | SRS §1.3 loại; app là local-first, NFR-09 dựa trên giả định loopback | **22/11: đã lập kế hoạch ở §6c (nhóm 8)** dạng demo free tier, không SLA; chờ D-S1 |
| F-3 | Suy luận bệnh, hoặc xác định E3 ligase cụ thể | Giá trị sinh học cao | **Model không có bằng chứng cho kết luận này**; vi phạm NFR-15 nếu trình bày như kết quả | Nghiên cứu và nhãn thực nghiệm mới; không phải việc của phần mềm |
| F-4 | Tự động train lại / đưa dữ liệu người dùng vào benchmark | Model "tự cải thiện" | R-7, SRS §1.3; phá tách biệt benchmark ↔ dữ liệu người dùng, làm mất khả năng tái lập | Quy trình MLOps riêng, bộ test giữ nguyên benchmark, biên bản khoa học |
| F-5 | Đa đột biến và thiết kế ngược (tổ hợp làm tăng/giảm độ ổn định) | Ứng dụng thiết kế protein | Model chỉ được đánh giá cho **một** thay thế; chưa có nhãn đa đột biến | Dữ liệu đa đột biến; đánh giá riêng; nhiều khả năng cần kiến trúc khác |
| F-6 | Lượng tử hoá int8 cho LoRA-D | Nhanh và nhẹ hơn | Là **model khác** về mặt số học, phải đánh giá lại trên T | Chạy lại đánh giá, model id mới, biên bản phục vụ (4.3) |
| F-7 | Nguồn dữ liệu bị chặn giấy phép (ELM, MetaDegron, Koren S4) | Chú giải phong phú hơn | `redistribution_ok: false`; R-6 cấm nạp | Giấy phép rõ ràng bằng văn bản từ chủ sở hữu |

Nguyên tắc chung cho §9: một hướng chỉ rời khỏi mục này khi có (a) quyết định đổi phạm vi, (b) kế hoạch đánh giá
riêng nếu nó đụng tới khoa học, (c) biên bản tương ứng. Không hướng nào được "làm thử rồi tính sau" trong mã nguồn
chính.

---

## 10. Nhật ký thay đổi

| Ngày | Thay đổi | Người |
| --- | --- | --- |
| 18/11/2026 | Tạo biên bản từ bản phân tích 17/11. Nhóm 1–5 chia thành 3 đợt (≈ 75 ngày); nhóm 6 và đa đột biến chuyển sang §9 "Hướng phát triển tương lai", chỉ xem xét sau khi xong nhóm 1–5 | Trọng + Claude |
| 18/11/2026 | Bắt đầu đợt 1: code + test cho 1.1, 1.2, 1.3, 1.5, 1.7 và phần BE/tài liệu của 4.3; migration `0005`. Trọng đồng ý chạy Docker: dựng lại image, sao lưu rồi nâng CSDL PG + `dev.db` lên `0005`; 1.1/1.2/1.3/1.5/1.7 đạt. Trọng chọn soạn biên bản phục vụ LoRA-D (nháp chờ xác nhận) | Trọng + Claude |
| 18/11/2026 | Đợt 1, lượt 2: đạt 2.1, 2.3, 3.5, 4.1 (Docker PG/SQLite + e2e). Vòng sao lưu Docker làm trên project tạm, không ghi đè CSDL thật. Còn 4.3 (chờ Trọng ký) và 4.6 (kiểm tay a11y) | Claude |
| 18/11/2026 | Đóng đợt 1 (4.3 có hiệu lực; 4.6 phần tự động, chờ kiểm tay). Đợt 2 xong cả 9 mục (1.4 không đạt mục tiêu 15 s, ghi số thật). Đợt 3 bắt đầu: 4.4, 5.2 xong; 1.6 có biên bản đề xuất chờ quyết định. Migration 0006–0008. Biên bản `system/app/acceptance-system-2026-11-18c.md` | Trọng + Claude |
| 19/11/2026 | Cập nhật trạng thái: §11 sắp theo đợt, đủ 29 mục (đợt 1: 10/11, đợt 2: 9/9, đợt 3: 2/9), thêm bảng việc chờ người; cột trạng thái ở §1; dấu trạng thái ở tiêu đề từng mục | Claude |
| 22/11/2026 | Thêm R-11, R-12; nhóm 7 rà giao diện (§6b: Playwright + axe làm bằng chứng, `ui-ux-pro-max` + `design-system` để phê bình; Impeccable chỉ khi Trọng đồng ý cài); nhóm 8 triển khai free tier (§6c, chờ D-S1); nhóm 9 tài khoản/phân quyền với actor Khách/Nhà nghiên cứu/Quản trị viên (§6d), đồng bộ use case luận văn qua plan-report P-8. F-1/F-2 ở §9 trỏ sang §6c/§6d. Chưa sửa mã | Trọng + Claude |
| 22/11/2026 | Chuẩn bị công cụ cho nhóm 7: tải và đọc `impeccable` (b49177d), `frontend-design` và `webapp-testing` (anthropics/skills e4bb5d9); cài vào `.claude/skills/` (bản cài trùng bản đã đọc); không cài hook Impeccable; telemetry tắt. Xác nhận Playwright/axe/browser sẵn sàng. Chưa chạy rà giao diện | Trọng + Claude |
| 22/11/2026 | Rà giao diện 7.1–7.3 trên mock API: 40 ảnh (1440 sáng/tối, 390), axe 0 vi phạm, Impeccable detect 18 lượt/4 luật; biên bản `system/app/ui-review-2026-11-22.md`: 26/40, V-1 inspector/footprint dưới ma trận (P1), V-2 share link retired vẫn hiện (P1), V-3…V-5 (P2). TeXtidote 0.9 tải về vùng tạm, khớp SHA-256. Chưa sửa mã | Trọng + Claude |
| 22/11/2026 | 7.4 một phần: sửa V-2 (ẩn share link retired, sửa câu quyền riêng tư; link cũ vẫn mở) và V-1 (footprint thẳng hàng ma trận, inspector cột phải dính ở ≥ 1400 px). tsc/eslint sạch, Vitest 212/212, Playwright mock 37/37 + UX-01 4/4 sau khi cập nhật 12 ảnh chuẩn, axe 0. Ghi DEVIATIONS. Chưa chạy `real.spec`, Docker; chưa commit | Trọng + Claude |
| 22/11/2026 | Đóng nợ kiểm chứng của lượt sửa UI: Docker PG **344 pass/19 skip**, SQLite **363 pass**, e2e thật LoRA-D **14 pass/1 skip**, npz **15/15** (mặc định đổi bằng biến môi trường, `.env` không sửa, đã trả về LoRA-D); ruff, mypy 58 tệp, contract, `tsc`, ESLint, `check:api` sạch. Liệt kê công việc còn lại ở [system/remaining-work-2026-11-22.md](system/remaining-work-2026-11-22.md) kèm §L phân loại làm ngay / chờ quyết định | Trọng + Claude |
| 22/11/2026 | **Trọng đồng ý tải dữ liệu ngoài cho 2.4 và 2.5**: UniProt features (CC BY 4.0) và AlphaFold DB (CC BY 4.0). Mở mục 2.4 và 2.5 khỏi trạng thái chờ. Vẫn giữ: nguồn tần suất biến thể quần thể (gnomAD) **chưa được nạp** khi chưa rõ giấy phép (R-6), ELM/MetaDegron vẫn bị chặn; mọi tải về ghim SHA-256 và ghi `data/README.md` cùng phiên | Trọng |
| 22/11/2026 | **Quyết định 1.6: phương án A + B** (Trọng; GVHD chưa ghi nhận). Cổng R3 giữ nguyên cho mọi model, **không** có `gate_policy` theo model; thêm cảnh báo `TRANSFER_WEAK_OUTSIDE_DOMAIN` cho model trong `HIGH_PSI_TRANSFER_CAVEAT_MODELS` khi cổng **không** xếp tile vào miền huấn luyện — không ngưỡng mới, không đổi điểm. Test `DOM-03`; DEVIATIONS §19; biên bản §5/§5.1 đã điền | Trọng + Claude |
| 22/11/2026 | 7.4 tiếp: **V-4** (nhãn khoa học hiển thị `P(ΔPSI ≥ 1)` / "out-of-fold" qua `lib/labels.ts`, chuỗi lưu trong snapshot/export **không đổi**; "Score anyway" trong thông báo từ chối; "domain gate" + "?" thay "R3 gate"), **7.4b** (ghim từ inspector dùng chung shortlist; bấm ô không kéo trang xuống bảng Ranking), **7.4c** (chú giải thang theo hướng thay vì "darker"; hàng Ranking dày hơn từ 900 px; hai nút sidebar nhẹ đi nhưng giữ 44 px; `text-wrap: balance`; ngày ClinVar vào provenance). Test mới `UX-11`, `UX-13`; cập nhật `test-plan.md`, `ui-design.md` §12.4h, DEVIATIONS §18 | Trọng + Claude |
| 22/11/2026 | Trọng trả lời ba câu hỏi §7 của biên bản rà (giữ cả Top 10 và Ranking nhưng bỏ trùng; dải evidence và footer provenance giữ cả hai nhưng không trùng nội dung; màn 360–390 px chỉ cần không vỡ) và cho phép ba thay đổi môi trường (hook, Hypothesis, ONNX). **V-3** `EvidenceStrip` gộp bốn banner thành một dải có thứ bậc, xoá `DomainBanner`/`WarningList`/`EvidenceLabel`; **V-5** segmented control trong một thẻ, cảnh báo một dòng, Predict trong khung nhìn đầu, danh sách model không phục vụ gấp lại. DEVIATIONS §20; ui-design §12.4h; ui-review §11 | Trọng + Claude |
| 22/11/2026 | Đóng cổng §8 sau cả ba lượt sửa (mục 7.5 phần tự động): dựng lại image, PG **353 pass**/19 skip, SQLite **372 pass** (+9 mỗi bên do `DOM-03`), Vitest **223/223**, Playwright mock **41/41**, e2e thật npz **15/15** và LoRA-D **14**+1 skip. Sửa một ca `real.spec` chỉ hỏng với npz (so nhãn hiển thị với dạng lưu đọc từ API) và thêm khẳng định CSV giữ nguyên dạng lưu — bằng chứng UX-13 trên backend thật. `testTimeout` Vitest 20 s → 40 s có ghi lý do. Mặc định phục vụ đã trả về LoRA-D, `.env` không sửa. Biên bản [acceptance-system-2026-11-22](system/app/acceptance-system-2026-11-22.md) §3c | Trọng + Claude |
| 22/11/2026 | **`srs.md` lên v0.3** (mốc cũ 07/11): UC-11 chọn/so sánh model, UC-12 báo cáo và danh sách ứng viên, UC-13 vận hành bản local; FR-37…FR-57 (nhãn **V3**) cho toàn bộ tính năng 18–22/11; NFR-21…NFR-24 (cache, sao lưu, nhiều worker, hồi quy giao diện); CON-9…CON-11 (đổi model phục vụ cần biên bản, ngưỡng parity 1e-5, truy cập ngoài là opt-in); R-7…R-10; §1.2 nói rõ registry có hai model và mặc định do biên bản quyết định; §2.3 cập nhật cổng R3 đã tích hợp. Bổ sung `DOM-03`, `UX-01`, `UX-02` vào `test-plan.md`; đối chiếu truy vết hai chiều: **không còn ID nào lệch**. Tài khoản/triển khai công khai vẫn ngoài phạm vi | Trọng + Claude |
| 22/11/2026 | **Pha 0 (H-1, H-2).** `/security-review` chạy lần đầu: một lỗ **phân quyền** ở profile `vps` — sau một proxy công khai, mọi địa chỉ ứng dụng thấy được đều là địa chỉ riêng, nên allow-list của trang quản trị nhận mọi request từ Internet. Sửa bằng cách chặn `/v1/admin*` tại biên Caddy (403 trước `reverse_proxy`), kèm 4 ca `SEC-06` đọc compose; phép sửa "dùng peer thật thay vì `X-Forwarded-For`" đã **thử và hoàn tác** vì không phân biệt được và làm hỏng ý định của `OPS-06`. Mọi mục khác trong rà soát sạch (đường dẫn UUID, `allow_pickle=False`, `weights_only=True`, `yaml.safe_load`, báo cáo HTML escape + CSP `default-src 'none'`, CORS, `safe_cell`). DEVIATIONS §21. **H-2**: hook `.claude/settings.json` chặn sửa `data/raw/`, `output/official/`, `.env` và phép gán `DF_DEFAULT_MODEL_ID` từ code/test; `ruff`/`tsc` chạy sau mỗi lần sửa | Trọng + Claude |
| 23/11/2026 | **Pha 1: mục 3.6 xong** — gói dự án xuất/nhập. Contract trước (`openapi.yaml` + `npm run gen:api`), rồi `api/package.py`, router, client, hai nút giao diện và mock. Không migration (head vẫn `0008`). Phát hiện khi làm: môi trường jsdom + undici gửi phần file **rỗng**, nên luồng round trip thành công phải là test Playwright, không phải Vitest — đã ghi rõ trong cả hai tệp test. Test truy vết `TRACE-05` bắt được chính tôi quên cập nhật phạm vi FR ở header `test-plan.md` | Trọng + Claude |
| 23/11/2026 | Đóng cổng §8 cho pha 0 + mục 3.6: PG **387 pass**/19 skip, SQLite **406 pass** (cả hai **+34**), host nhanh **390**, Vitest **227/227**, Playwright mock **42/42**, e2e thật LoRA-D **14**+1 skip và npz **15/15**; tĩnh sạch (mypy 59 tệp). Mặc định đã trả về LoRA-D, `.env` không sửa. Biên bản [acceptance-system-2026-11-23](system/app/acceptance-system-2026-11-23.md). Hai lỗi do test mới bắt: `TRACE-05` (phạm vi FR ở header test-plan) và test contract (`INVALID_PACKAGE` chưa khai báo trong enum) | Trọng + Claude |
| 23/11/2026 | **Mục 3.2 xong** — dữ liệu tham chiếu có phiên bản. Migration `0009` (head cũ `0008`): hai snapshot ClinVar cùng tồn tại, kích hoạt chỉ là đổi cờ nên không chép 2,3 triệu hàng. Hai lỗi do test cũ bắt: ETL mất tính luỹ đẳng (`ETL-02`) vì lượt đầu tôi xoá rồi chèn lại snapshot — sửa thành refresh tại chỗ; và nghĩa của "ClinVar chưa nạp" đổi (trước là bảng rỗng, nay là không có snapshot active) nên tách test cũ thành hai ca rõ nghĩa. Cập nhật có chủ đích 4 ảnh chuẩn UX-01 của trang About | Trọng + Claude |
| 23/11/2026 | Đóng cổng §8 cho mục 3.2: PG **394 pass**/19 skip, SQLite **413 pass** (cả hai **+7**), host nhanh **397**, Vitest **230/230**, Playwright **42/42**, e2e thật npz **15/15** và LoRA-D **14**+1 skip. Migration `0009` **đã chạy trên PostgreSQL thật**: 2.338.863 hàng ClinVar, tạo một snapshot `active` ngày 2026-10-12 với `scope = unknown`. Một lượt cổng phải bỏ vì hạ tầng (PostgreSQL phục hồi fsync > 110 s làm healthcheck `api` hết giờ; `MSEL-04` hỏng một lần trong lượt đó) — chạy lại sạch. Biên bản [acceptance-system-2026-11-23b](system/app/acceptance-system-2026-11-23b.md) | Trọng + Claude |
| 23/11/2026 | **Mục 3.1 xong** — nhập MaveDB theo URN. Bộ ánh xạ chỉ *ánh xạ*: rows đi qua nguyên `importer.validate` và đường staged-preview của tệp tải tay, commit vẫn là bước tường minh của người dùng. Khai báo `compatibility: other` nên so sánh báo riêng, không gộp MAE/Spearman. Đọc đĩa trước (26 bộ CC0 có sẵn), `DF_MAVEDB_FETCH` mặc định **tắt** và chỉ gửi URN; `DATA-02` làm mọi lời gọi mạng thành lỗi test nên chứng minh được việc từ chối xảy ra **trước** khi có request. Một ca chạy trên file MaveDB thật: 4112 missense đơn / 4409 khai báo, tổng khớp | Trọng + Claude |
| 23/11/2026 | Đóng cổng §8 cho 3.2 + 3.1: PG **414 pass**/20 skip, SQLite **433 pass**/1 skip (cả hai +27 so với sáng), host nhanh **417**, Vitest **234/234**, Playwright **42/42**, e2e thật npz **15/15** và LoRA-D **14**+1 skip; tĩnh sạch (mypy 60 tệp). Lượt 3.1 không đổi ảnh chuẩn nào. Một lỗi do test contract bắt: endpoint MaveDB trả 415 cho body không phải JSON mà `openapi.yaml` chưa khai. Biên bản [acceptance-system-2026-11-23b](system/app/acceptance-system-2026-11-23b.md) | Trọng + Claude |
| 24/11/2026 | Xong **nhóm 10 (10.1–10.5)**. **10.1** glyph `● ▨ ◌ ○` vẽ trong từng ô tile, `aria-hidden` vì nhãn nút đã nói trạng thái. **10.2** `ProjectPicker` tạo dự án ngay trong hộp thoại lưu và chọn sẵn dự án mới; focus đặt bằng ref thay vì `autoFocus` (quy tắc a11y của repo từ chối prop này). **10.3** thẻ chi tiết ô thêm residue trong protein, percentile + so với trung bình vị trí, và ClinVar/UniProt **kể cả khi tắt lớp** — tách "cái đang vẽ" khỏi "cái đã biết", không phát sinh request nào. **10.4** thêm `q`/`sort` vào contract, lọc và sắp xếp **ở CSDL** (khớp chữ theo nghĩa đen, `%`/`_` không phải ký tự đại diện), từ chối `sort` lạ / `q` quá dài / ký tự điều khiển. **10.5** feature phủ trọn 28 residue chuyển thành dòng tóm tắt và bị loại khỏi mô tả từng ô; trên dữ liệu thật `P04637` tile 11 còn **3 band thay vì 7**. Test mới `UX-14`, `UX-15`, `ANN-05`, `HIST-04`, `HIST-05`. Cổng: backend host **461**, PG **458**/20 skip, SQLite **477**/1 skip, Vitest **274/274**, Playwright mock **42/42**, e2e thật **16**+1 skip; **20/24 ảnh chuẩn** UX-01 làm mới bằng `--update-snapshots=all` (ngưỡng 0,002 che mất thay đổi nhỏ ở 1440 px nên bản cũ đã lệch so với mã) | Trọng + Claude |
| 24/11/2026 | Xong **10.6 giảm chữ trên giao diện**. Thêm component `Explain` (cùng cơ chế a11y với `Term`) và gấp 4 giải thích dài vào "?": thang màu, export, khung cấu trúc, banner Top 10. Gộp hai dòng ghi công lớp phủ thành một; rút ngắn chú thích footprint và dòng gợi ý inspector; xoá `ClinvarNotice` không còn ai dùng. **Sửa lỗi lớp `.label`**: không có luật CSS nào **và** không có khoảng trắng trong DOM, nên 12 banner đọc là "WarningThis tile…" — nay thêm cả luật CSS lẫn `{' '}` để trình đọc màn hình không ghép hai từ. Chữ mặc định trang kết quả **1358 → 947 ký tự (−30 %)**; phần được phép rút giảm **−64 %**. Test `UX-16` (10 ca) kiểm cả hai chiều: đã gấp thì **không thấy**, nhưng mở được bằng bàn phím và Escape trả focus; những câu bắt buộc **vẫn hiện**. Vitest **261/261**, Playwright mock **42/42**, e2e thật **16**+1 skip; **14 ảnh chuẩn** UX-01 cập nhật có chủ đích | Trọng + Claude |
| 23/11/2026 | **Trọng dùng thử app và nêu 6 điểm**, lập thành **nhóm 10 (§6e)**, ~4 ngày. Bốn phương án Trọng chốt trong phiên: icon tile **vẽ glyph vào ô**; lớp UniProt **tóm tắt feature phủ trọn tile + chỉ vẽ band cho feature cục bộ**; chữ trên UI **gấp vào sau "?" và gộp bốn khối trùng**; chi tiết ô thêm **vị trí trong protein, ClinVar/UniProt kể cả khi tắt lớp, percentile + so với trung bình vị trí** (không thêm trạng thái training). Hai mục lấy mặc định: tạo dự án ngay trong hộp thoại lưu, và tìm kiếm/sắp xếp dự án (mục sau cần sửa contract trước). **Hai phát hiện khi rà:** (a) lớp UniProt đúng dữ liệu nhưng **hiển thị chưa đúng mục đích** — tile 10 của `P04637` trả 5 feature thì cả 5 là Region phủ trọn tile, và toàn kho có Region 37 656 + Compositional bias 37 587 + Domain 20 924 so với Cross-link 7 063 + Motif 3 915; (b) lớp CSS `.label` **không được định nghĩa ở đâu cả**, nên mọi nhãn banner dính liền chữ phía sau ("WarningThis tile is…", "ErrorSomething went wrong") — 12 chỗ ở 7 tệp, một luật CSS sửa hết. Chưa sửa gì trong lượt này | Trọng + Claude |
| 23/11/2026 | Xong **2.5 xem cấu trúc 3D**. Viewer **3Dmol.js 3.0.0 (BSD-3)** tự host và nạp động — chọn sau khi kiểm CSP: 3Dmol không có WebAssembly, Mol\* có (`WebAssembly.instantiateStreaming` trong bundle viewer, gói 99 MB), nên **không phải nới CSP** và điều khoản rủi ro của mục này không kích hoạt; đã kiểm trong trình duyệt thật với policy thật (0 vi phạm). `etl/fetch_alphafold.py` tải **164/176** model AlphaFold v6 (**25,9 MB** gz) sau `make backup`, ghim SHA-256 từng file và hash chuỗi tham chiếu; đăng ký nguồn `alphafold-2026-11-23` nên ETL kiểm giấy phép + hash manifest. `GET /v1/proteins/{acc}/structure` và `/structure/file`; tô màu theo footprint hoặc pLDDT; **không có bảng mới** (db-design §10h). Cổng Docker: PG **452 pass**/20 skip, SQLite **471 pass**/1 skip, Vitest **251/251**, Playwright mock **42/42**, e2e thật **16**+1 skip (LoRA-D). Thêm FR-67, FR-68 và VIZ-05/06; DEVIATIONS §27. **Hai lỗi chỉ phát hiện khi nhìn ảnh dựng thật** (effect tô màu đọc ref nên không chạy lại; dải pLDDT chọn B-factor sai cách) — test không bắt được vì jsdom không có WebGL. **Lỗi có sẵn, không thuộc mục này:** tên dự án chứa ký tự NUL làm PostgreSQL lỗi và trả 503 thay vì 422; đã tách thành việc riêng | Trọng + Claude |
| 23/11/2026 | Xong **2.4 lớp chú giải mở rộng**. Migration `0010` (`feature_snapshot`, `uniprot_feature`, `feature_protein_excluded`; up/down sạch trên SQLite và PG 16), ETL `step_uniprot_features` so chuỗi 2026_04 ↔ 2026_03 và chỉ nạp phần khớp, `GET /v1/proteins/{acc}/tiles/{n}/features`, lớp phủ + ghi công cạnh nút + lưu vào `annotation_snapshot` và export. Nạp dữ liệu thật vào CSDL Docker sau `make backup`: **163 440 feature / 20 428 protein**, 3 protein không so sánh được, 41 feature isoform bị loại và đếm; chạy `--clinvar-scope none` nên snapshot ClinVar không đổi. Cổng Docker: PG **431 pass**/20 skip, SQLite **450 pass**/1 skip, Vitest **242/242**, Playwright mock **42/42**, e2e thật **15**+1 skip (LoRA-D) và **16/16** (npz). Thêm FR-65, FR-66 và ANN-02…04; DEVIATIONS §26, db-design §10g. Một thay đổi bố cục ngoài phạm vi: cột inspector chuyển từ 1400 px/16 rem sang 1440 px/14 rem để hai track vẫn nằm cạnh ma trận (24 ảnh chuẩn UX-01: 12 ảnh đổi). **Chưa nạp** gnomAD và ELM/MetaDegron (R-6) | Trọng + Claude |
| 23/11/2026 | Bắt đầu **2.4**: tải feature UniProt (GFF, release **2026_04**, 12,7 MB gz) cùng FASTA 2026_04 để đối chiếu; ghim SHA-256, viết `manifest.json`, đăng ký nguồn `uniprot-features-2026_04` trong `sources.yaml` và ghi dòng 8 trong `data/README.md` (R-6 xong trong cùng phiên). **Phát hiện quyết định hình dạng 2.4:** chuỗi tham chiếu của ứng dụng là 2026_03 nên toạ độ feature 2026_04 chỉ đúng với protein không đổi chuỗi — ETL sẽ so từng chuỗi và chỉ nạp phần khớp, **không tự chỉnh lệch**. Chưa viết migration/ETL/endpoint. Bàn giao: [system/handoff-2026-11-23.md](system/handoff-2026-11-23.md) | Trọng + Claude |
| 29/11/2026 | **Gộp hai bản sửa ngày 23/11 vào `main`** (làm trong hai worktree, chưa từng gộp): (a) từ chối ký tự điều khiển trong text client gửi — lỗi NUL làm PostgreSQL trả 503 ghi ở dòng 2.5 ngày 23/11, nay trả 422 (`REG-01`); (b) cột `seq` giữ thứ tự chèn cho danh sách job và lịch sử, **migration đổi số `0009` → `0011`** vì `main` đã có `0009`/`0010`. Biên bản nhánh (a) đổi tên thành `acceptance-system-2026-11-23-control-chars` để không đè biên bản cùng ngày; gỡ hai gitlink worktree lỡ commit, thêm `.claude/worktrees/` vào `.gitignore`. Cổng: PG **477 pass**/20 skip, SQLite **496 pass**/1 skip (+19 mỗi backend), ruff/mypy/contract sạch. Cùng ngày: `make backup` (`backup-20261129T013508Z`, schema `0010`), build lại image, CSDL ứng dụng lên **`0011`** (84 dự án, 15/15 job và 256/256 phân tích có `seq`). E2E thật npz **17/17**; LoRA-D lượt 3 **16 pass**/1 skip (như 24/11). Lượt 1 có **1 fail MSEL-04** (hết 180 s khi chấm tile lạnh, chạy riêng pass 59 s; nguyên nhân chưa xác định); lượt 2 không tính vì Docker/WSL ngừng phản hồi khoảng 10:05 tới khi máy khởi động lại. Biên bản [acceptance-system-2026-11-29](system/app/acceptance-system-2026-11-29.md) | Trọng + Claude |
| 29/11/2026 | **Lượt b theo [plan-ui-blockB-C-2026-11-29.md](system/plan-ui-blockB-C-2026-11-29.md)** (Trọng duyệt kế hoạch, chốt bốn phương án trong phiên). **Phase 1 — sửa giao diện theo nhận xét của Trọng:** `/model` gấp `source_file` khỏi bảng chỉ số; lưới hai cột Pin + Top k / Ranking; bấm danh sách thì cuộn và focus ô ma trận; chi tiết ô dạng nhãn–giá trị có ΔPSI đo, Top 10 %, giữ ô đã chọn khi rê chuột, và **tự tra ClinVar/UniProt/đo khi chọn ô** (đảo quy tắc 10.3); giảm chữ mặc định 2428 → 1347 ký tự (mock, 1440 px). **Phase 2 — H-4** mục DOME trên model card (FR-69, DOME-01…04, contract `ModelCard.dome`). **Phase 3 — H-5** test tính chất PROP-01…06, **tìm ra lỗi viết hoa ký tự không phải ASCII** (`ı`→`I`, `ß`→`SS` làm lệch tile) ở 3 đường nhập backend, đã sửa. **Phase 4 — khối C** kiểm bàn phím + axe bằng skill `webapp-testing`, 18/18, phần người còn mở. **Phase 5 — 5.3** song ngữ Anh–Việt mọi màn (FR-70, UX-07…09), sửa thêm cùng lỗi viết hoa ở client; 174 nhãn khoa học chờ duyệt. Cổng: PG **489**/20 skip, SQLite **508**/1 skip, Vitest 301 (1 ca chập chờn), Playwright mock 42/42, e2e thật LoRA-D 17+1 skip, npz 18/18; build lại image, **không migrate**. DEVIATIONS §29–§33; biên bản [acceptance-system-2026-11-29b](system/app/acceptance-system-2026-11-29b.md) | Trọng + Claude |
| 29/11/2026 | **Khối D, Phase D0 — biên bản D-S1** [scope-change-2026-11-29.md](system/scope-change-2026-11-29.md) theo [plan-blockD-2026-11-29.md](system/plan-blockD-2026-11-29.md) §2. Trọng chốt Q1–Q8 và hai câu phát sinh: Q1 demo bảo vệ + nhóm nhỏ có hạn; **Q2 đăng ký tự do** (khác đề xuất) với **Q9 xác minh email + trần tổng số tài khoản + rate-limit theo IP**; Q3 Khách chỉ chấm tile mẫu; **Q4 có chia sẻ dự án Chủ/Biên tập/Xem** (khác đề xuất) với **Q10 mời bằng email tài khoản có sẵn, phải chấp nhận**; Q5 npz mặc định, LoRA-D tắt ở `public`; **Q6 xoá sau 30 ngày không hoạt động, báo trước 5 ngày** (khác đề xuất); Q7 mật khẩu Argon2id + cookie; **Q8 dịch vụ email** (khác đề xuất, Trọng tạo tài khoản theo R-12); chạy đến khi hết free tier; GVHD đã ghi nhận (theo Trọng). Hệ quả: bỏ `invite_code`, thêm `email_token`, `project_member`, `email_outbox`; ước lượng khối D ≈ 16 → **≈ 19,5 ngày**. Cập nhật `srs.md` (đầu tệp, §1.3, §2.2, CON-8, CON-11, mở đầu §3, NFR-09; bỏ câu cũ "bilingual/3D planned but not required" vì FR-67/68/70 đã có) và dòng phạm vi `test-plan.md`. Chưa viết mã, chưa migration | Trọng + Claude |
| 29/11/2026 | **Khối D, Phase D1 — mô hình quyền (9.1).** `srs.md`: UC-14…19 (đăng ký/đăng nhập, tài khoản, quản trị người dùng, hạn mức, chia sẻ dự án, demo cho Khách), bảng "Access model" (Khách / người ngoài / Xem / Biên tập / Chủ / Admin), FR-71…89 mức **P**, NFR-25 (local không đổi), NFR-26 (phơi ra Internet); `test-plan.md` §6.3: AUTH-01…15, RBAC-01…13, SEC-07, dòng phạm vi UC-01…19 / FR-01…89 / NFR-01…26; `db-design.md` §10j thiết kế `0012` (`owner_id` là Chủ duy nhất, `project_member` chỉ Biên tập/Xem, `email_token`, `email_outbox`, `app_setting`, `analysis_job.submitted_by`). Trọng chốt thêm 4 điểm (biên bản D-S1 §7): admin qua SSH tunnel, Khách chỉ đọc tham chiếu của tile mẫu, `/v1/runs*` tắt ở `accounts`, **Chủ xoá tài khoản thì chuyển dự án cho Biên tập lâu nhất**. TRACE pass. Chưa có mã, chưa migration; chờ Trọng duyệt bảng | Trọng + Claude |
| 29/11/2026 | **Khối D, Phase D2 — CSDL (9.4).** Trọng duyệt bảng quyền D1 (9.1 `[x]`). Migration `0012_accounts`: `app_user`, `user_session`, `email_token` (`verify`/`reset`; bỏ `project_invite` vì lời mời chấp nhận sau khi đăng nhập), `email_outbox`, `audit_log`, `user_quota` (chỉ ghi đè; mặc định ở `app_setting`), `app_setting`, `project_member` (chỉ Biên tập/Xem), `project.owner_id` (nullable, **không** ON DELETE), `analysis_job.submitted_by`. SQLite dựng lại `project`/`analysis_job` ở cả hai chiều (không thêm FK có tên/không bỏ cột FK được bằng ALTER); test so cấu trúc sau up/down với đúng 0011. Lệnh `python -m api.admin_cli assign-owner [--dry-run]` thay `ops.assign_owner` (image không có `ops/`). Head `0011` → `0012` trong `test_admin`/`test_backup`/`test_workspace_schema`. Cổng: ruff, mypy 64 tệp, contract, TRACE, `tsc`/ESLint/`check:api` sạch; host nhanh **499**/1 skip; Docker PG **496**/20 skip; SQLite lượt 1 **514 pass, 1 fail** (`test_cmp06`, thứ tự chuỗi đồng thuận — chạy lại riêng 5/5 trong container, 8/8 trên host; nghi đồng hồ lùi vì `comparison` vẫn sắp theo `created_at`, tách việc riêng), lượt 2 **515**/1 skip. Chỉ chạy chế độ `local` (chế độ `accounts` có từ D3). **Chưa** `make backup`, chưa build lại image, CSDL thật vẫn `0011`. DEVIATIONS §34, db-design §10j | Trọng + Claude |
| 29/11/2026 | **Khối D, Phase D3 — xác thực (9.2), DỞ DANG (hết hạn mức phiên).** Đã làm: contract `/v1/auth/*` (me, register, verify, login, logout, password, password-reset, password-reset/confirm, DELETE me) + 6 mã lỗi, `gen:api`; `argon2-cffi==25.1.0` ghim (MIT); `api/passwords.py` (Argon2id, ≥12 ký tự, 123 mật khẩu phổ biến tự biên soạn + luật), `api/mail.py` (outbox/SMTP nền), `api/auth.py`, `api/routers/auth.py`, cấu hình `DF_AUTH_MODE` mặc định `local`, `admin_cli create-admin`, tách `delete_project_now`. Kiểm: ruff, mypy sạch; contract API-50 pass ở **cả** `local` và `accounts`; workspace/CLI pass ở local. **Chưa làm:** `tests/test_auth.py` (AUTH-01…10, 12…14), biến `DF_AUTH_MODE` cho service test trong compose.dev.yml, `make test-fast` hai chế độ, `make docker-test` PG/SQLite (image dev cần build lại vì thêm argon2), DEVIATIONS §35, cập nhật srs/test-plan; AUTH-11 (quét 30 ngày) để D10, mã đặt lại của admin để D4 | Claude |
| 30/11/2026 | **Khối D, Phase D3 — xác thực (9.2), xong.** Bổ sung phần còn dở của dòng trên: `tests/test_auth.py` 18 ca (AUTH-01…10, 12…14; một ca sửa vì chính giới hạn đăng ký 5/phút chặn vòng thử mật khẩu yếu); `DF_AUTH_MODE` cho service test trong `compose.dev.yml`; test-plan §6.3 ghi ca nào đã có; DEVIATIONS §35. Cổng: ruff, mypy 68 tệp, contract, TRACE, `tsc`/ESLint/`check:api` sạch; host `make test-fast` **526**/1 skip ở **cả** `local` và `accounts` (+27 = 18 AUTH + 9 thao tác mới trong API-50); Docker dựng lại image dev (thêm argon2), PG **523**/20 skip, SQLite **542**/1 skip, PG ở `accounts` (auth + contract + schema) 112/3 skip. Docker Desktop tắt giữa phiên, Trọng bật lại. Stack thật vẫn dừng, CSDL thật vẫn `0011`, không migrate; các route cũ ở `accounts` vẫn mở tới D4 | Trọng + Claude |
| 30/11/2026 | **Khối D, Phase D4 — phân quyền ở tầng API (9.3).** Contract trước: 13 thao tác mới (thành viên, lời mời, hạn mức của mình, quản trị người dùng/hạn mức/mã đặt lại/nhật ký/cài đặt), thêm 401/403/404 vào mọi thao tác cũ không công khai và 409 `QUOTA_EXCEEDED`. `api/access.py` một bảng quy tắc + dependency toàn ứng dụng; route thiếu quy tắc thì app không khởi động. **Phát hiện:** FastAPI 0.159 không làm phẳng `app.routes` (`_IncludedRouter`), lượt đầu ma trận RBAC pass rỗng — đã sửa và khẳng định thấy > 50 route. Conftest đăng nhập sẵn một người vận hành thử khi `DF_AUTH_MODE=accounts` để chạy lại toàn bộ test cũ sau lớp kiểm quyền; 20 ca link chia sẻ/CLI đánh dấu `local_only` (CLI chưa có đăng nhập — giới hạn ghi DEVIATIONS §36). Cổng: ruff, mypy 71 tệp, contract, TRACE, `tsc`/ESLint/`check:api` sạch; host `local` **554**/1 skip, `accounts` **534**/21 skip; Docker PG **551**/20 skip, SQLite **570**/1 skip; PG `accounts` 530 pass + **1 fail** (ca chậm job cả protein vượt hạn mức mặc định 100 mục — hạn mức đúng, test cần hạn mức rộng), sau sửa chạy lại `test_jobs`+`test_rbac` trên PG `accounts` **57/57**. Trọng cho phép tự chạy tiếp hết khối D theo phương án đề xuất | Trọng + Claude |
| 30/11/2026 | **Khối D, Phase D5 — giao diện (9.5).** `GET /v1/demo` (contract trước); `useMe()`, chuyển Khách về đăng nhập với đường quay lại chỉ nội bộ; màn Đăng nhập, Đăng ký (tóm tắt quyền riêng tư **trước** form, ô đồng ý bắt buộc), Xác minh, Quên/Đặt lại mật khẩu (token ở fragment, xoá khỏi thanh địa chỉ), Tài khoản (hạn mức, lời mời, đổi mật khẩu, xoá hai bước); panel Thành viên; Admin thêm Tài khoản/Cài đặt/Nhật ký; trang chủ Khách và trang kết quả không có Lưu/Xuất; `/privacy`, `/terms` làm sớm (D9). Mock có chế độ `accounts`. Lỗi tìm được: chặn lần vẽ đầu làm hỏng 15 ca cũ (đã bỏ), ô email/mật khẩu thiếu CSS (thấy trên ảnh chụp). Cổng: `tsc`, ESLint, `check:api` sạch; Vitest **319/319** (+18 AUTH-15/RBAC-13); Playwright mock **50/50** (+4 tài khoản, +4 ảnh chuẩn Đăng nhập; 24 ảnh cũ không đổi); i18n 6/6. 23 câu giới hạn mới vào danh sách chờ duyệt dịch | Claude |
| 30/11/2026 | **Khối D, Phase D6 — kiểm thử bảo mật (9.6).** `/security-review` + một lượt lọc riêng mỗi phát hiện; ở ngưỡng ≥ 8 của skill không có phát hiện, nhưng hai lỗi thật (6–8) được sửa: **chiếm tài khoản bằng đăng ký trước** (link xác minh nay mang mật khẩu của chính lần đăng ký đó; cột mới trong `0012` chưa áp đâu) và **IDOR qua `?compare_with=`**. E2E thật chạy trên **bản sao** volume (project `degron-d6`, tag image riêng; CSDL thật vẫn `0011`, 103 dự án lên `0012` nguyên vẹn) bắt thêm lỗi thứ ba: `GET /v1/auth/me` tiêu bucket giới hạn chung → 429 ngẫu nhiên; đã sửa. Cổng: host `local` **557**/1, `accounts` **537**/21; Docker PG **554**/20, SQLite **573**/1, PG `accounts` **534**/40; e2e thật LoRA-D **17**+1 skip, npz **18/18**. Biên bản [acceptance-system-2026-11-30](system/app/acceptance-system-2026-11-30.md) | Claude |
| 30/11/2026 | **Khối D, Phase D7 — nơi chạy và tài nguyên (8.1, 8.2).** Đọc điều khoản chính thức 6 ứng viên (Oracle A1 giảm còn 2 OCPU/12 GB từ 8/2026; AWS Free plan 6 tháng; GCP e2-micro 1 GB; HF Spaces Docker cần gói trả phí; Render Postgres 1 GB/30 ngày; Fly.io vượt $5 tính cả tháng). Chọn Oracle A1 theo đề xuất. Đo trên bản sao với 2 nhân ghim, RAM ≤ 12 GB: npz p95 **20,2 ms/tile**, LoRA-D p95 **46,1 s/tile**; RAM đỉnh API ≈ 0,5 GB, worker 0,2 GB, PG 0,5 GB; CSDL 5,1 GB; image không torch 399 MB. Biên bản phục vụ `public`: npz mặc định, image `WITH_LORA=0`. **Chưa đo trên ARM thật** | Claude |
| 30/11/2026 | **Khối D, D8–D10 — profile `public`, giấy phép, vận hành.** Bỏ profile `vps` (bật được Caddy trước chế độ một người vận hành); thêm `compose.public.yml` ghi cứng chế độ `accounts`, cookie `Secure`, SMTP, image không torch; `deploy/Caddyfile` (admin 403 trước proxy, HSTS…, không access log); nginx lấy IP thật từ mạng Docker. Chạy thật trên máy local với bản sao dữ liệu (`public-profile-local-2026-11-30.json`): HTTPS, header, admin chỉ qua loopback, Khách đúng phạm vi, đăng ký–xác minh–đăng nhập, không token/địa chỉ trong log. Image arm64 build được (QEMU). PUB-01 lọc nguồn công khai; sổ `data/README.md`. AUTH-11 quét tài khoản 30 ngày (admin được miễn). `ops/public-backup.sh` + timer (bước `age` chưa chạy: tải binary bị chặn). `system/DEPLOY.md`. DEVIATIONS §39. **Chờ Trọng:** tạo tài khoản Oracle/tên miền/SMTP, budget alarm, triển khai theo DEPLOY.md (D11) | Claude |
| 30/11/2026 | **Khối D, D12 (phần hệ thống) và bàn giao.** Đồng bộ `api-spec.md` §8b, `INSTALL.md` (bản local không đổi; nâng `0012` khi image mới khởi động, sao lưu trước), `remaining-work` H-7 (skill triển khai chỉ sau hai lần triển khai tay); ghi chú [handoff-blockD-2026-11-30.md](system/handoff-blockD-2026-11-30.md): việc Trọng cần làm/duyệt cho D11 và danh sách thay đổi luận văn. Không sửa `report/`, không commit | Claude |
| 30/11/2026 | **Cổng cuối khối D (sau D8–D10).** ruff, mypy 71 tệp, contract, TRACE, `tsc`/ESLint/`check:api` sạch; Vitest **319/319**; host `local` **566**/1 skip, `accounts` **546**/21 skip; Docker PG **563**/20 skip, SQLite **582**/1 skip, PG `accounts` **543**/40 skip. Playwright mock không chạy lại sau D5 (frontend chỉ đổi `nginx.conf`, mock không dùng). Đã xoá project thử `degron-d6` (bản sao volume) và image thử. CSDL thật vẫn `0011`, image thật không đổi, không commit | Claude |
| 30/11/2026 | **Trọng tạm hoãn D11** (triển khai thật). Trạng thái giữ nguyên: mã khối D xong và kiểm sạch, chưa triển khai, CSDL ứng dụng thật vẫn `0011`, image backend thật chưa build lại (image `web` đã build lại ở D8), không commit. Việc tiếp theo chuyển sang báo cáo: cập nhật `plan-report.md` §6c (khối D) và prompt cho Sonnet 5.5 ở `report/prompt-blockD-report-2026-11-30.md`. Không được viết "đã triển khai" trong luận văn | Trọng + Claude |
| 30/11/2026 | **Nâng cấp bản local thật theo yêu cầu của Trọng.** `make backup` → `backup-20261130T030147Z` (78,1 MB, schema `0011`) — lượt đầu hỏng vì script sao lưu mới đếm bảng `app_user` chưa có ở `0011`; sửa `ops/backup.py` chỉ đếm bảng đang tồn tại (`test_backup` 4/4). `make docker-up` build lại `backend:1` và `web`; CSDL thật **`0011` → `0012`**: 103 dự án, 313 phân tích giữ nguyên, 0 tài khoản; `/healthz` LoRA-D mặc định, hash khớp; `/v1/auth/me` = local operator, `/v1/auth/register` 404. E2E thật **17 pass**, 1 skip (6,2 phút). Không commit | Trọng + Claude |
| 30/11/2026 | **Bản local chuyển sang chế độ `accounts` theo yêu cầu của Trọng.** `docker-compose.yml` nhận `DF_AUTH_MODE` (mặc định `local`), `DF_PUBLIC_ORIGIN`, `DF_DEMO_TILES`; thêm `make docker-up-accounts` (thư nằm ở hộp thư ra, cookie không `Secure` vì http loopback); `make docker-up` đưa về chế độ local. Trọng chọn admin `admin@localhost`, mật khẩu ngẫu nhiên (đổi ở trang Tài khoản), gán dự án cũ: `assign-owner` chạy thử rồi thật — **106** dự án (103 + 3 do e2e) về admin; đăng nhập thử thấy đủ 106. SEC-06/07 vẫn pass. Không commit | Trọng + Claude |
| 30/11/2026 | **Rà và sửa giao diện trang kết quả + trang Model** theo yêu cầu của Trọng (critique `impeccable` + Playwright trên stack thật): ô chi tiết bị kéo dài khi bật lớp UniProt (224 px × 2 083 px → 308 × 856), thẻ Evaluation kéo dài (DOME 2 × 2), bảng metric rút số và nhóm khoá, ô chi tiết thêm `p.` / đổi nhóm chuỗi bên / hạng tại vị trí / lọc theo vị trí, dấu ghim trên ma trận, giảm chữ lặp, ghi công nguồn dạng ngắn + nguyên văn sau "?" (**W-6 chờ Trọng duyệt**). Vitest 324/324, Playwright mock 48/48, Firefox/WebKit 2/2; ảnh chuẩn UX-01 cập nhật. Chưa build lại image `web`, chưa e2e thật. DEVIATIONS §40. Không commit | Trọng + Claude |
| 02/12/2026 | **Nâng CSDL Docker thật `0012` → `0013`** (giao từ phiên master; Trọng xác nhận trực tiếp trước khi migrate). `[ĐO]` Mã `main` = `40f28bc`. Trước: `0012`, 106 dự án, 432 phân tích, 2 tài khoản, 1 dataset, 0 so sánh. `make backup` → `backup-20261201T160600Z` (81,9 MB, 25,5 s, schema `0012`). `make docker-up-accounts` build lại `backend:1`, `api` tự nâng lên **`0013`**; số đếm giữ nguyên; `/healthz` LoRA-D mặc định, hash `d6729faf…303f` khớp. Container `web` chưa được tạo lại theo image mới nên `--force-recreate web`. E2E thật chạy ở chế độ local (như 30/11, `real.spec` không đăng nhập): **17 pass**, 1 skip (5,3 phút); sau đó đưa stack về `accounts`. E2E tạo 3 dự án mới **chưa có chủ** (109 dự án, 3 không chủ — ẩn ở `accounts` cho tới khi `assign-owner`). Không commit, không đổi code | Trọng + Claude |
| 02/12/2026 | `[ĐO]` Theo Trọng: `assign-owner` (chạy thử rồi thật) gán **3** dự án do e2e tạo cho `admin@localhost`; còn **0** dự án không chủ trên tổng **109** (truy vấn CSDL: 109/109 thuộc `admin@localhost`). Ba dự án: `bb2fd370…` "CMP 1796141663327" (2026-12-01 16:14:23Z), `a9ac6385…` "RPT 1796141662807" (16:14:22Z), `e2d77a25…` "MSEL-04 1796141622706" (16:13:42Z) — đều do e2e thật ngày 02/12 tạo; `audit_log` ghi một sự kiện `projects_assigned` count 3, không dự án nào khác bị đổi. Kiểm qua API bằng phiên admin **không làm được**: mật khẩu admin Claude sinh ngày 30/11 trả 401 (Trọng đã đổi) | Trọng + Claude |
| 02/12/2026 | **Stack Docker local chạy chuẩn ở `accounts`** (đề nghị của phiên master; Trọng chốt trực tiếp: chỉ stack Docker, tài khoản e2e riêng, sửa dòng CLAUDE.md). `make docker-up` → accounts, `make docker-up-local` giữ chế độ không đăng nhập; mặc định code/pytest vẫn `local`; e2e thật đăng nhập qua `E2E_EMAIL`/`E2E_PASSWORD` (file ngoài repo `~/.config/degron-footprint/e2e.env`); tài khoản `e2e@localhost` tạo sau sao lưu `backup-20261201T163038Z`. DEVIATIONS §42; câu luận văn cần sửa: handoff khối D §5. `[ĐO]` 02/12: host pytest `DF_AUTH_MODE=local` **585 pass / 3 skip**, `accounts` **565 pass / 23 skip**, 0 fail; `test_deploy_config.py` 10/10 (thêm test mặc định stack); `tsc`/ESLint sạch. Vitest toàn bộ khi máy bị tải nặng bởi tiến trình khác (load ~70): 14–16 ca **hết thời gian chờ**; chạy lại riêng 6 tệp có ca hỏng: **77/77 pass** (thay đổi không đụng `src/` hay `tests/`). E2E thật trên stack Docker ở **accounts** (đăng nhập `e2e@localhost`, LoRA-D mặc định): lượt 1 bị gián đoạn vì stack bị dừng từ bên ngoài lúc ~16:48Z (9 pass, không phải lỗi chức năng); lượt 2 **16 pass + 2 skip** (share link: `/v1/runs` tắt ở accounts; NF-06: mặc định LoRA-D), 4,8 phút. Sau lượt chạy: 109 dự án thuộc `admin@localhost`, 4 thuộc `e2e@localhost` (MSEL-04, RPT, CMP và "E2E real 1796143558104" còn lại từ lượt 1 bị gián đoạn), 0 không chủ; schema `0013`. | Trọng + Claude |
| 05/12/2026 | **Việc hệ thống giao từ phiên master** (Trọng đã duyệt giao; không sửa code ứng dụng/migration/CSDL thật, không commit). `[ĐO]` (1) Stack đã dừng ~40 giờ (api exit 137): `make docker-up` (không migrate) → 4 container healthy, `/healthz` `model_loaded: true`, mặc định `esm2-35m-lora-d-aa4fc2b7` (`d6729faf…303f`), log api **và** worker có dòng `default model: …`, không có `MODEL_NOT_FOUND`; alembic `0013`; 113 dự án = 109 `admin@localhost` + 4 `e2e@localhost` + 0 không chủ. (2) Hồ sơ [acceptance-system-2026-12-02](system/app/acceptance-system-2026-12-02.md) (ghi lại số 02/12 + đo lại riêng 05/12). (3) [manual-checks-2026-12-05](system/app/manual-checks-2026-12-05.md): a11y các màn tài khoản/quản trị — axe 0 vi phạm ở 15 lượt, 2 điểm P2 (nút trùng tên trong bảng Accounts; mất focus sau khi đóng hộp thoại Limits bằng Escape) và 3 điểm P3, **chưa dùng trình đọc màn hình thật**; hiệu năng danh sách dự án trên bản sao cô lập (compose `dfperf`, đã `down -v`, dump đã xoá, CSDL thật vẫn 113): ≈ 100 ms/trang gần hết là đếm theo từng dòng (75 câu/trang), `sort=analyses` 110 → 146 → 396 ms ở 1 000/5 000/20 000 dự án, đề xuất gộp câu đếm (không cần migration) và chỉ mục `(owner_id, lower(name), project_id)` **chỉ là đề xuất 0014, chưa tạo**; xem 3D AlphaFold P04040/O15050: 20/20 kiểm đạt, 0 vi phạm CSP. (4) Rà bảo mật `1e3e113..HEAD`: **kỹ năng `security-review` không còn trong danh mục phiên này nên là rà thủ công**, không có lỗi cao/nghiêm trọng; F1 (tệp phiên admin e2e quyền 0644) đã sửa tối thiểu ở `e2e/real-auth.ts` + `chmod` (chưa commit), F2 (Makefile nạp tệp env qua shell) chưa sửa. Việc cần Trọng: duyệt/không duyệt migration 0014, W-6, sửa A-1/A-2 | Claude (phiên hệ thống) |
| 05–06/12/2026 | **Sửa A-1, A-2 và gộp câu đếm danh sách dự án** (Trọng quyết qua phiên master: duyệt W-6, không tạo migration 0014, ba điểm P3 để nguyên; không đổi schema, không ghi CSDL thật). Mã đã nằm trong commit `9003cf2`. A-1: `aria-label` `{chữ hiển thị}: {email}` cho nút ở bảng Accounts (có bản vi); A-2: `Dialog` trả focus về nút đã mở (test hỏng khi bỏ bản sửa); `workspace_store.project_counts_many`. `[ĐO]` bản sao cô lập (đã `down -v`, dump đã xoá, CSDL thật vẫn 113): 77 → **5** câu lệnh/trang; `sort=updated` 113 dự án 108 → 12 ms, 5 000: 111 → 14 ms, 20 000: 162 → 30 ms; `sort=analyses` 20 000: 220 → 128 ms (`tests/results/projects-listing-perf-2026-12-05b.json`). `[ĐO]` 06/12 host pytest tuần tự `local` **587 pass / 3 skip**, `accounts` **567 pass / 23 skip**, 0 fail (hai lượt chạy chồng nhau cùng lúc cho ca `test_batch11` hỏng — tranh tài nguyên, không lặp lại khi chạy tuần tự); `prop04` hỏng thật do test ('ds' ⊂ "amino acids" trong thông báo lỗi) → sửa ngưỡng kiểm echo `len(raw) < 8`. Vitest: các tệp A-1/A-2/auth 20/20; lượt toàn bộ 05/12 còn 1–3 ca hết 60 s ở `a11y.test.tsx` khi máy tải (ca nặng nhất 34 s trên máy rảnh). `[ĐO]` 06/12 trình duyệt thật trên stack `accounts` (Docker bật lại; `web` build từ bản xuất sạch của HEAD `9003cf2`, không kèm thay đổi giao diện dang dở của phiên khác; db/api/worker khởi động không migrate, model LoRA-D nạp đúng): `/admin` axe **0 vi phạm** ở theme sáng và tối; 9 nút hành động tên duy nhất, chữ hiển thị nằm trong tên; focus về đúng nút `Limits: e2e@localhost` sau **Escape, Cancel và Close dialog** — **12/12 kiểm đạt**. **Chưa làm:** Playwright và Vitest toàn bộ (cây làm việc đang có thay đổi giao diện của phiên khác: `AppShell.tsx` v.v.) | Claude (phiên hệ thống) |
| 06/12/2026 | **Kiểm lại giao diện sau khi Trọng sửa navbar** (thanh trên cùng, phiên khác), sửa lỗi lộ ra, build lại `web` và commit theo yêu cầu của Trọng. Xem DEVIATIONS §44. `[ĐO]` lượt đầu: Vitest 331/331 nhưng Playwright mock **22 ca hỏng** vì nút ngôn ngữ mới có chữ hiển thị "EN" không nằm trong tên truy cập (axe `label-content-name-mismatch`); sửa `aria-label` còn 8 ca ảnh UX-01 → cập nhật ảnh chuẩn có chủ đích. Trên stack thật ở 360 px còn 2 lỗi: `scrollable-region-focusable` ở 4 bảng `/admin` (thêm `TableScroll`) và trang Model rộng 423 px do chuỗi không ngắt trong thẻ model card (`overflow-wrap`). Kết quả cuối: Vitest **332/332**, Playwright mock **48/48**, Firefox/WebKit 2/2, stack thật axe 0 vi phạm ở 1440 và 360 px (sáng/tối), A-1/A-2 12/12; `a11y.test.tsx` nâng hạn ba ca nặng lên 180 s. **Kiểm cuối phiên:** quét 360 px 14 trang thật tìm thêm lỗi ở trang so sánh model (bản đồ nhiệt và bảng chênh lệch không focus được) → sửa, 14/14 sạch; ca `auth.test.tsx` chập chờn do `waitFor` 1 s khi tải máy → 15 s; Vitest cuối 332/332 (cả `--maxWorkers=4`), Playwright mock 50/50 bốn project. Các lượt Vitest lúc máy bị tải 20–48 (phiên khác build LaTeX) hỏng 12–13 ca do hết giờ, chạy lại sạch. **Chưa làm:** không còn mục mở của riêng lượt này | Claude (phiên hệ thống) |

---

## 11. Trạng thái thực hiện

Cập nhật **19/11/2026**. `[x]` đạt toàn bộ tiêu chí nghiệm thu (kèm bằng chứng); `[~]` đã làm một phần, nêu phần còn
thiếu; `[ ]` chưa bắt đầu. Biên bản nghiệm thu (không ghi đè nhau):
[acceptance-system-2026-11-18.md](system/app/acceptance-system-2026-11-18.md) (đợt 1, lượt 1),
[acceptance-system-2026-11-18b.md](system/app/acceptance-system-2026-11-18b.md) (đợt 1, lượt 2),
[acceptance-system-2026-11-18c.md](system/app/acceptance-system-2026-11-18c.md) (đóng đợt 1, đợt 2, đầu đợt 3).

| Đợt | Xong `[x]` | Một phần `[~]` | Chưa `[ ]` |
| --- | --- | --- | --- |
| Đợt 1 — trước bảo vệ | 10/11 | 4.6 | — |
| Đợt 2 | 9/9 | — | — |
| Đợt 3 | 8/9 | 5.3 (chờ duyệt nhãn) | — |
| Đợt UI — nhóm 7 (§6b) | 4/5 | 7.5 (còn kiểm tay) | — |
| Đợt UI — nhóm 10 (§6e) | 6/6 | — | — |
| Đợt 4 — khối D (§6c, §6d) | D-S1, 8.1–8.4, 9.1–9.6 | 8.5, 8.7, 9.7 | 8.6 (D11, **tạm hoãn 30/11**) |

Lần chạy kiểm cuối (**30/11, khối D**): backend host `local` **566**/1 skip, `accounts` **546**/21 skip; Docker PG **563**/20 skip, SQLite **582**/1 skip, PG `accounts` **543**/40 skip; Vitest **319**; Playwright mock **50/50** (D5); e2e thật trên bản sao CSDL ở `0012`: LoRA-D **17**+1 skip, npz **18/18**. Biên bản [acceptance-system-2026-11-30](system/app/acceptance-system-2026-11-30.md).

Lần chạy kiểm cuối (**29/11 lượt b**, Docker, head `0011`, sau sửa giao diện, DOME, test tính chất, song ngữ):
backend PostgreSQL **489** pass / 20 skip, SQLite **508** pass / 1 skip; ruff, mypy, contract, truy vết sạch; Vitest
**301** ca (300 pass ở lượt đầy đủ, ca E2E-04 hỏng một lần rồi pass khi chạy lại cả tệp); Playwright mock **42/42**;
kiểm a11y bằng máy **18/18**; e2e thật LoRA-D **17** + 1 skip, npz **18/18**. Chi tiết ở
[acceptance-system-2026-11-29b.json](system/app/acceptance-system-2026-11-29b.json).

Lượt trước cùng ngày (**29/11**, Docker, head `0011`, sau khi gộp hai bản sửa ngày 23/11): backend PostgreSQL
**477** pass / 20 skip, SQLite **496** pass / 1 skip; ruff, mypy, contract sạch; CSDL ứng dụng đã nâng lên `0011`
sau sao lưu. E2E thật npz **17/17**; e2e thật LoRA-D **16** + 1 skip ở lượt
3 — lượt 1 có một ca MSEL-04 hết 180 s chưa rõ nguyên nhân, lượt 2 bị gián đoạn do môi trường. Vitest và
Playwright mock không chạy lại (không đổi frontend). Chi tiết ở
[acceptance-system-2026-11-29.json](system/app/acceptance-system-2026-11-29.json). Lần chạy đủ frontend gần nhất là
**24/11** (head `0010`): Vitest **274/274**, Playwright mock **42/42**, e2e thật LoRA-D **16** + 1 skip —
[acceptance-system-2026-11-24.json](system/app/acceptance-system-2026-11-24.json); các lượt trước ở `-23`, `-23b`,
`-23c`, `-23d`, `-23-control-chars`, `-23-listing-order`.

### Đợt 1 — trước bảo vệ

| Mục | Trạng thái | Bằng chứng | Còn thiếu |
| --- | --- | --- | --- |
| 1.1 | [x] 18/11 | `/v1/models` thêm `serving`, `not_serving_reason`, `expected_tile_seconds`; `ModelSelect`, `?model=`, hộp xác nhận model chậm, "Run with another model", `/model/:id`. MSEL-01…04; MSEL-04 pass trên Docker với cả hai model mặc định | — |
| 1.2 | [x] 18/11 | `degron_footprint/cache.py`; CACHE-01…04; `system/app/tests/results/cache-lora.json`: lần hai ≤ 30,2 ms (lần đầu ≥ 33,1 s) | Số hit/miss trên trang quản trị làm cùng 4.2 |
| 1.3 | [x] 18/11 | Migration `0005`; `Cell.score_seed_sd/min/max`; chế độ "Seed spread", thang chốt ở `ui-design.md` §5; UNC-01…04; snapshot 17/11 mở/xuất được | — |
| 1.5 | [x] 18/11 | DOM-02 pass trên PG và SQLite (container) | — |
| 1.7 | [x] 18/11 | `job_item.duration_ms`, `Job.eta_seconds`; ETA, tiến độ trên tiêu đề tab, thông báo opt-in; BATCH-08/09 | ETA giả định một worker (xem lại ở 4.5) |
| 2.1 | [x] 18/11 | `GET /v1/jobs/{id}/footprint`; `ProteinFootprint` trên trang Job (làn xen kẽ, dải miền, bảng thay thế). VIZ-01…04 | — |
| 2.3 | [x] 18/11 | `ComparisonCharts`: scatter + đường đồng nhất, histogram residual, Bland–Altman, calibration theo bin (chỉ endpoint tương thích). CMP-04/05; axe trong e2e UC-09 | — |
| 3.5 | [x] 18/11 | `GET /v1/analyses/{id}/report?format=html` (`api/report.py`), nút "Report" ở thẻ Export; PDF qua hộp in của trình duyệt. RPT-01…03 | — |
| 4.1 | [x] 18/11 | `ops/backup.py`, `make backup` / `make restore BACKUP=`; OPS-01…03 `tests/test_backup.py`; vòng Docker có xoá volume `tests/results/backup-roundtrip.json` (sao lưu 15 s / khôi phục 29 s, ≈ 63 MB) | Hướng dẫn bảo quản bản sao lưu đã ghi ở INSTALL §6 |
| 4.3 | [x] 18/11 | `system/serving-policy.md`; log khởi động + `/healthz` (OPS-07); [serving-decision-2026-11-18.md](system/app/serving-decision-2026-11-18.md) có hiệu lực: Trọng xác nhận 18/11, GVHD đã ghi nhận (theo Trọng) | — |
| 4.6 | [~] | UX-01 hồi quy ảnh `frontend/e2e/visual.spec.ts` (24 ảnh chuẩn: 6 màn × 2 theme × 1440/360, Chromium); chụp lại bộ ảnh `system/app/docs/screenshots/` (thêm footprint protein, báo cáo, biểu đồ so sánh; trên bản sao `dev.db`); mẫu [a11y-manual-2026-11-18.md](system/app/a11y-manual-2026-11-18.md). **29/11:** phần máy kiểm được đã kiểm, 18/18 ([a11y-manual-2026-11-29.md](system/app/a11y-manual-2026-11-29.md)) | **Người** kiểm S1–S6 (trình đọc màn hình), K8–K10, K12, độ rõ focus, giả lập mù màu (UX-02); chép ảnh mới vào `report/assets/screenshots/` nếu muốn Phụ lục A có các màn mới (việc của nhánh 3) |

### Đợt 2

| Mục | Trạng thái | Bằng chứng | Còn thiếu |
| --- | --- | --- | --- |
| 1.4 | [x] 18/11 | Bước a–b: đo từng phần (forward backbone ≈ toàn bộ), batch không có tác dụng, 6 luồng, gộp LoRA (`DF_LORA_MERGE`, sai khác 5,0e-6 ≤ 1e-5 → giữ model id). PERF-01 Docker `measure_latency_lora.py`: p95 39,1 s → **28,1 s/tile** (`tests/results/latency-lora.json`, `latency-lora-after.json`); `lora-speed.json` | Mục tiêu đề xuất ≤ 15 s **không đạt** (ghi nhận, theo tiêu chí). Bước c (ONNX), d (GPU) tuỳ chọn chưa làm; mặc định `.env` chưa đổi |
| 2.2 | [x] 18/11 | `POST /v1/analyses/compare`, `/v1/model-comparisons/*`, bảng `model_comparison` (migration 0006); tab "Other model" + trang so sánh (BrBG, scatter, bất đồng lớn nhất, export). CMP-01…03; e2e mock + axe + 360 px; e2e thật CMP real | — |
| 2.6 | [x] 18/11 | `GET /v1/analyses/{id}/suggestions` (+CSV); tab "Candidates". SUG-01…03 | — |
| 3.3 | [x] 18/11 | `JobRequest.proteins` (1–20), giới hạn tổng residue, protein lỗi thành một item refused; xem trước từng protein; coverage và footprint theo protein. BATCH-10 | — |
| 3.4 | [x] 18/11 | `python -m api.cli`, `api/client.py`, `docs/notebooks/degron-footprint-client.ipynb`. CLI-01…03 | — |
| 4.2 | [x] 18/11 | `/v1/admin/status`, reload registry, trang Admin; heartbeat worker (migration 0007). OPS-04…06 | — |
| 4.5 | [x] 18/11 | `analysis_job.priority` (migration 0008), tối đa 2 item đang chạy mỗi job, ETA theo số worker sống; BATCH-11; chạy thật `--scale worker=3`: 36 item, 15/13/8 mỗi worker, không trùng (`tests/results/workers-scale.json`) | — |
| 5.1 | [x] 18/11 | Hàng thuật ngữ + popover "?", hướng dẫn 4 bước lần đầu. UX-03/04 | — |
| 5.4 | [x] 18/11 | Chế độ trình bày (nút, Alt+Shift+P). UX-10 | — |

### Đợt 3

| Mục | Trạng thái | Bằng chứng | Còn thiếu |
| --- | --- | --- | --- |
| 1.6 | [x] 22/11 | Trọng chọn **A + B** ([biên bản §5](research/lora-refit-transfer-2026-11-16/gate-policy-proposal-2026-11-18.md)): cổng R3 không đổi; cảnh báo `TRANSFER_WEAK_OUTSIDE_DOMAIN` cho `esm2-35m-lora-d-aa4fc2b7` khi tile không ở trong miền. `DOM-03` (9 ca) pass; DEVIATIONS §19 | GVHD chưa ghi nhận (ghi rõ trong biên bản) |
| 2.4 | [x] 23/11 | Migration `0010`: `feature_snapshot` + `uniprot_feature` + `feature_protein_excluded`, một snapshot `active`. ETL `step_uniprot_features` so từng chuỗi FASTA 2026_04 ↔ 2026_03 và **chỉ nạp phần khớp** (thật: 20 428/20 431 protein, 163 440 feature, 41 feature isoform bị loại và đếm, không chỉnh lệch). `GET /v1/proteins/{acc}/tiles/{n}/features`; lớp phủ + ghi công cạnh nút, lưu vào `annotation_snapshot` và vào export. ANN-02…04 (16 ca backend + 8 ca Vitest + 1 ca e2e thật). DEVIATIONS §26, db-design §10g, FR-65/66 | gnomAD chưa nạp (giấy phép chưa rõ, R-6); ELM/MetaDegron vẫn bị chặn |
| 2.5 | [x] 23/11 | Viewer **3Dmol.js 3.0.0 (BSD-3)** tự host, nạp động; **không nới CSP** (`script-src 'self'`, không `wasm-unsafe-eval`) — đã kiểm trong trình duyệt thật, 0 vi phạm. `etl/fetch_alphafold.py` tải **164/176** model (25,9 MB gz) và ghim hash; `GET /v1/proteins/{acc}/structure` + `/structure/file`; tô màu theo footprint và theo pLDDT. VIZ-05/VIZ-06 (19 ca backend + 9 ca Vitest + 1 ca e2e thật). DEVIATIONS §27, db-design §10h, FR-67/68 | 12 protein không có model dùng được (9 AlphaFold không có, 3 chỉ có fragment); chưa kiểm tay accessibility cho khung xem |
| 3.1 | [x] 23/11 | `api/mavedb.py` + `POST /v1/projects/{id}/datasets/mavedb`: ánh xạ score set lên tile của protein tham chiếu rồi đưa qua **nguyên** pipeline import (validate → staged → commit tường minh). `compatibility: other` nên so sánh không gộp chỉ số (FR-30). Đọc đĩa trước, mạng tắt mặc định và chỉ gửi URN. DATA-01…03 (20 ca backend, trong đó 1 ca trên file thật, + 4 ca Vitest); ô nhập URN trên trang Import. DEVIATIONS §25 | Chưa tải score set mới qua mạng (mặc định tắt) |
| 3.2 | [x] 23/11 | Migration `0009`: bảng `clinvar_snapshot` + `clinvar_variant.snapshot_id`, khoá chính `(snapshot_id, variation_id)`, chỉ một snapshot `active` (partial unique index). ETL nạp file mới **bên cạnh** bản đang dùng (`--clinvar-keep-active`), `--clinvar-activate` chỉ đổi cờ, `--clinvar-snapshots` liệt kê kèm khác biệt. `GET /v1/sources/clinvar`; mục ClinVar trên trang About. DATA-04, DATA-05 (5 ca backend + 3 ca Vitest). DEVIATIONS §24, db-design §10e | — |
| 3.6 | [x] 22/11 | `GET /v1/projects/{id}/package`, `POST /v1/projects/package` (`api/package.py`); manifest hash từng mục + schema revision + model id/hash, **không mang trọng số**; nhập luôn tạo dự án mới và sinh lại mọi id. DATA-06…08 (13 ca backend), 4 ca Vitest, một ca Playwright round trip; nút Export/Import project trên giao diện. DEVIATIONS §23, db-design §10e | — |
| 4.4 | [x] 18/11 | `GET /v1/projects/{id}/agreement` từ các bản so sánh đã lưu; tab "Agreement over time". CMP-06/07 | — |
| 5.2 | [x] 18/11 | Phím tắt v/t/'/'/? có công tắc tắt (WCAG 2.1.4); ghim trong bảng xếp hạng; nhớ bộ lọc/sắp xếp/ghim theo id. UX-05/06 | — |
| 5.3 | [~] 29/11 | `src/i18n/` (câu tiếng Anh làm khoá, `tx()`/`useT()`), 1 045 mục ở `src/i18n/vi/*.json`, bộ chọn ngôn ngữ ở thanh bên, mọi màn trừ Styleguide; UX-07…09 (quét mã nguồn, câu cảnh báo backend, màn tiếng Việt, R-1, axe); FR-70; DEVIATIONS §33. Biên bản [acceptance-system-2026-11-29b](system/app/acceptance-system-2026-11-29b.md) | Trọng duyệt **174** nhãn khoa học/cảnh báo ở [i18n-review-2026-11-29.md](system/app/i18n-review-2026-11-29.md); export, bản ghi, lời nhà cung cấp và câu lỗi server có số giữ tiếng Anh có chủ đích |

### Việc chờ người

| Việc | Ai | Ghi chú |
| --- | --- | --- |
| Kiểm tay accessibility (4.6, UX-02) | Người kiểm | Điền [a11y-manual-2026-11-18.md](system/app/a11y-manual-2026-11-18.md): bàn phím K1–K12, trình đọc màn hình S1–S6, màu C1–C4 |
| Quyết định chính sách cổng miền (1.6) | Trọng + GVHD | Chọn A / A + B / C trong [gate-policy-proposal-2026-11-18.md](research/lora-refit-transfer-2026-11-16/gate-policy-proposal-2026-11-18.md); khuyến nghị A |
| Bật 6 luồng + gộp LoRA trong `.env` (1.4) | Trọng | p95 28,1 s thay vì 39,1 s; điểm lệch ≤ 5e-6 so với số trong biên bản phục vụ — nên ghi một dòng vào biên bản nếu bật |
| Tải dữ liệu ngoài cho 2.4, 2.5, 3.1 | Trọng | Đồng ý trước khi tải UniProt features, AlphaFold DB, MaveDB |
| Chép ảnh mới vào `report/assets/screenshots/` | Nhánh 3 | Ảnh ở `system/app/docs/screenshots/` (thêm 06b, 07b, 08b) |
| Đồng ý cài Impeccable cho 7.3 (tuỳ chọn) | Trọng | **Đã cài 22/11** (chỉ skill, không hook, telemetry tắt); xem bảng công cụ ở §6b |
| Commit ba skill mới và `.impeccable/config.json` (tuỳ chọn) | Trọng | Hiện chưa theo dõi trong git |
| ~~Quyết định D-S1 (triển khai công khai + phân quyền)~~ | Trọng + GVHD | **Xong 29/11** — [scope-change-2026-11-29.md](system/scope-change-2026-11-29.md) |
| Tạo tài khoản dịch vụ email (SMTP) và khoá cho profile `public` (D-S1 Q8) | Trọng | R-12; Claude viết cấu hình và checklist ở D8/D10 |
| Tạo tài khoản đám mây, tên miền, billing alarm | Trọng | R-12: Claude không tạo tài khoản hay triển khai thay |
