# Công việc còn lại để hoàn thiện hệ thống Degron Footprint — 22/11/2026

Tổng hợp theo yêu cầu của Trọng, đọc [plan-system.md](../plan-system.md) (§11 trạng thái 19/11 + nhật ký 22/11),
[tip-system.md](../tip-system.md), [plan-report.md](../plan-report.md) §6 và mã nguồn/hồ sơ thực tế trong
[system/](.) ngày 22/11/2026.

Phân loại "làm ngay được / chờ quyết định" ở [§L](#l-phân-loại-làm-ngay-được--chờ-quyết-định).

Đây là **bản liệt kê**, không phải quyết định đổi phạm vi. Nguồn sự thật cho trạng thái từng mục vẫn là
`plan-system.md` §11; tệp này gom thêm **nợ kiểm chứng**, **đồng bộ tài liệu** và **việc chưa nằm trong plan-system**
mà một sản phẩm hoàn thiện cần. Không mục nào dưới đây được phép đổi `scientific_status`, đóng G3, hay đổi model phục
vụ mặc định mà thiếu biên bản theo [serving-policy.md](serving-policy.md).

## 0. Trạng thái đang có (để biết còn lại là gì)

| Khối | Xong | Một phần | Chưa |
| --- | --- | --- | --- |
| Nhóm 1–5 (29 mục) | 21 | 1.6, 4.6 | 2.4, 2.5, 3.1, 3.2, 3.6, 5.3 |
| Nhóm 7 — rà giao diện (5 mục) | 7.1, 7.3 | 7.2, 7.4 | 7.5 |
| Nhóm 8 — triển khai (D-S1 + 7 mục) | — | — | tất cả, chờ D-S1 |
| Nhóm 9 — tài khoản/phân quyền (7 mục) | — | — | tất cả, chờ D-S1 |

Lần chạy kiểm đầy đủ gần nhất là **18/11** (Docker PG 344 pass/19 skip, SQLite 363 pass, Vitest 211, Playwright mock
40/41, e2e thật 14+1 skip và 15/15) — ghi ở `app/acceptance-system-2026-11-18c.json`. Lượt sửa UI 22/11 **chỉ chạy
trên máy, chưa chạy Docker**, nên con số nghiệm thu hiện hành vẫn là của 18/11.

---

## A. Nợ kiểm chứng của lượt 22/11 — làm trước mọi việc mới · ≈ 1 ngày

Lượt sửa V-1/V-2 đã sửa 25 tệp trong cây làm việc nhưng chưa đóng vòng kiểm theo plan-system §8. Việc mới chồng lên
đây sẽ làm không biết lỗi từ đâu.

| # | Việc | Tiêu chí xong |
| --- | --- | --- |
| A-1 | Chạy `real.spec.ts` (backend thật) — gồm ca share link legacy đã viết lại nhưng chưa chạy | Toàn bộ pass, hoặc ghi rõ ca hỏng và lý do |
| A-2 | `make docker-test` (PostgreSQL) **và** `make docker-test DF_TEST_BACKEND=sqlite` sau khi dựng lại image | Số case thực tế, không trích số 18/11 |
| A-3 | `make docker-e2e` với **cả hai** model mặc định (npz và LoRA-D) | Pass cả hai lượt |
| A-4 | `ruff`, `mypy` (phía backend — lượt 22/11 chỉ chạy `tsc`/`eslint`) | Sạch |
| A-5 | Biên bản `app/acceptance-system-2026-11-22.{md,json}` | Số case thực tế + danh sách **chưa** kiểm; không ghi đè biên bản cũ |
| A-6 | Quyết định commit: 25 tệp đang sửa + 3 skill mới (`.claude/skills/frontend-design`, `impeccable`, `webapp-testing`), `.impeccable/`, `system/app/docs/ui-review-2026-11-22/`, `ui-review-2026-11-22.md`, `tip-*.md` | Trọng chọn commit hay giữ; hiện chưa theo dõi trong git |

---

## B. Nhóm 7 — rà soát giao diện, phần còn lại · ≈ 2,75 ngày

| # | Việc | Còn thiếu cụ thể | Ước lượng |
| --- | --- | --- | --- |
| 7.2 | Chụp hiện trạng (đang `[~]`) | 40 ảnh + axe đã có, nhưng **chưa chụp luồng job protein, import và so sánh có dữ liệu**, chưa chụp trạng thái loading/error, chưa chụp 390 px theme tối | 0,25 ngày |
| 7.4 | Sửa nhóm vấn đề lớn (đang `[~]`) — V-3, V-4, V-5 | **V-4** (0,5 ngày, rủi ro thấp): bỏ "Set override_domain to true", viết `P(ΔPSI ≥ 1)` thay ASCII, "out-of-fold (development) benchmark", "domain gate" kèm "?" · **V-3** (0,75 ngày): gộp banner domain/warning/evidence thành một dải có thứ bậc, bỏ câu lặp ở tile 7, banner không lồng trong panel — **phải giữ nhãn trước số trong DOM (R-1)** · **V-5** (0,5 ngày): gộp nguồn chuỗi vào thẻ Single peptide, chuyển ghi chú model retired sang tooltip/model card, giữ nút Predict trong khung nhìn đầu ở 1440×900 | 1,75 ngày |
| 7.4b | Hai việc theo dõi từ §9 biên bản rà | Bấm một ô vẫn cuộn trang xuống bảng Ranking (kéo người dùng khỏi ma trận); nút "Add to shortlist" chưa có trong inspector | gộp vào trên |
| 7.4c | Quan sát nhỏ §6 biên bản rà | Chú giải "Darker is more likely" → "Higher probability →" (không đổi thang màu); giảm padding hàng Ranking; `text-wrap: balance` cho tiêu đề từ chối ở 390 px; ngày tệp ClinVar chuyển vào provenance; thu gọn hai nút sidebar | 0,25 ngày |
| 7.5 | Kiểm lại và cập nhật chuẩn | Cập nhật **có chủ đích** ảnh UX-01; Vitest + Playwright mock (axe, 360 px) + `make docker-e2e` hai model; kiểm tay bàn phím trên luồng (a)–(c); thêm `UX-11` (ảnh trước/sau) và `UX-12` (axe không serious/critical) vào `test-plan.md` — **hai ID này hiện chưa có trong test-plan** | 1 ngày |

Ba câu hỏi §7 của biên bản rà cần Trọng trả lời trước khi làm V-3/V-5: giữ Top 10 hay Ranking; dải evidence có lặp ở
cuối trang không; màn 360–390 px có phải nơi thật sự xem ma trận.

---

## C. Nhóm 1–5, phần còn lại · ≈ 22 ngày + việc của người

### C.1 Mục dở

| # | Việc | Còn thiếu | Ước lượng |
| --- | --- | --- | --- |
| 1.6 | Cổng miền theo model | Biên bản đề xuất đã có; **mục 5 "Quyết định" còn trống** (`research/lora-refit-transfer-2026-11-16/gate-policy-proposal-2026-11-18.md`). Nếu chọn B: thêm mã cảnh báo, `gate_policy` theo model trong registry, test `DOM-` từng chính sách, ghi DEVIATIONS. Nếu chọn A (khuyến nghị): chỉ ghi quyết định, **không sửa mã** | 0 hoặc 1 ngày |
| 4.6 | A11Y + hồi quy ảnh | Phần tự động xong. Còn: **người** điền `app/a11y-manual-2026-11-18.md` (bàn phím K1–K12, trình đọc màn hình S1–S6, màu C1–C4 — ba bảng hiện **trống**); UX-02 chỉ đạt khi biên bản có người kiểm và ngày. Phải kiểm **lại** sau V-1 vì inspector đã dời chỗ (thứ tự focus đổi) | 1 ngày (người) |
| 1.4 | Tăng tốc LoRA-D | Bước a–b xong, p95 28,1 s (mục tiêu 15 s **không đạt**, đã ghi). Bước **c (ONNX Runtime FP32)** và **d (GPU)** là tuỳ chọn, chưa làm — parity ≤ 1e-5 bắt buộc, vượt ngưỡng là model id mới. Riêng: `.env` hiện vẫn `DF_LORA_THREADS=4`, **chưa bật** `DF_LORA_MERGE` | c: 1 ngày, d: 1 ngày (tuỳ chọn) |

### C.2 Mục chưa bắt đầu (đợt 3)

| # | Việc | Chặn bởi | Ước lượng |
| --- | --- | --- | --- |
| 2.4 | Lớp chú giải mở rộng (UniProt features CC BY 4.0, motif, tần suất biến thể) | **Trọng đồng ý tải** UniProt features + kiểm giấy phép nguồn biến thể quần thể (gnomAD chưa rõ → không nạp). ELM/MetaDegron đã bị chặn (`redistribution_ok: false`) | 4 ngày |
| 2.5 | Xem cấu trúc 3D (AlphaFold DB) | **Trọng đồng ý tải**; chọn viewer tự host (Mol\* MIT / 3Dmol.js BSD) **sau khi kiểm CSP**; nếu cần `wasm-unsafe-eval` thì cân nhắc bỏ tính năng | 4 ngày |
| 3.1 | Nhập trực tiếp từ MaveDB theo URN | Truy cập opt-in (chỉ gửi URN — R-3); fixture offline từ 26 score set CC0 đã có | 3 ngày |
| 3.2 | Cập nhật dữ liệu tham chiếu có phiên bản | Nạp snapshot ClinVar mới song song bản cũ + báo cáo khác biệt; snapshot cũ **không đổi** | 3 ngày |
| 3.6 | Gói dự án xuất/nhập `.zip` | Manifest SHA-256, kiểm tương thích schema, luôn tạo dự án mới | 3 ngày |
| 5.3 | Song ngữ Anh–Việt | Rủi ro lệch nghĩa nhãn khoa học; **mục cắt trước tiên** nếu thiếu thời gian | 4 ngày |

---

## D. Nhóm 8 — triển khai thật trên free tier · ≈ 7,5 ngày · **chờ D-S1**

Chỉ bắt đầu sau khi nhóm 1–5 và đợt UI xong, có **D-S1** (Trọng + GVHD), và nhóm 9 (ít nhất 9.1–9.4) xong trước khi
mở cổng ra Internet. R-12: Claude chuẩn bị cấu hình/script/checklist, **Trọng** tạo tài khoản, khoá truy cập, bấm
triển khai.

| # | Việc | Ước lượng |
| --- | --- | --- |
| D-S1 | Biên bản đổi phạm vi `system/scope-change-<ngày>.md`; cập nhật SRS §1.3, CON-8, NFR-09 cho profile công khai | 0,5 ngày |
| 8.1 | So sánh nhà cung cấp trên **điều khoản tại thời điểm triển khai** (AWS/Oracle Always Free/GCP e2-micro/HF Spaces/Render/Fly.io) | 0,5 ngày |
| 8.2 | Ngân sách tài nguyên: đo RAM/CPU npz và LoRA-D trên máy tương đương. Dự kiến gói 1 vCPU/1 GiB **không phục vụ được LoRA-D** → npz mặc định, cần biên bản phục vụ mới cho profile công khai | 1 ngày |
| 8.3 | Profile `public`: TLS tự động, chỉ mở 80/443, secrets ngoài image, CSP/CORS theo tên miền, rate limit, image arm64 nếu chọn ARM. Lưu ý profile `vps` hiện có **chưa được kiểm** | 2 ngày |
| 8.4 | Quyền riêng tư + kiểm lại giấy phép **phân phối công khai** từng nguồn qua cổng ETL-03 | 1 ngày |
| 8.5 | Vận hành tối thiểu: sao lưu định kỳ (dùng lại 4.1), healthcheck, log không chuỗi, **billing alarm mức 0**, quy trình cập nhật/rollback | 1 ngày |
| 8.6 | Kiểm thử trên môi trường thật → `acceptance-deploy-<ngày>.{md,json}` | 1 ngày |
| 8.7 | `system/DEPLOY.md` gồm **hướng dẫn gỡ bỏ hoàn toàn** để không bị tính tiền | 0,5 ngày |

---

## E. Nhóm 9 — tài khoản và phân quyền · ≈ 9 ngày · **chờ D-S1**

Ở profile local, chế độ một người vận hành tin cậy giữ nguyên (R-11): bản local **không được** bắt đăng nhập.

| # | Việc | Ước lượng |
| --- | --- | --- |
| 9.1 | Chốt bảng actor × quyền × tài nguyên (Khách / Nhà nghiên cứu / Quản trị viên; có chia sẻ dự án không; có demo cho Khách không); cập nhật SRS với UC mới | 0,5 ngày |
| 9.2 | Xác thực: Argon2id/bcrypt, cookie `HttpOnly`/`Secure`/`SameSite`, giới hạn dò mật khẩu, đặt lại mật khẩu, kích hoạt bằng duyệt hoặc mã mời; contract-first (R-4), test `AUTH-` | 2 ngày |
| 9.3 | Phân quyền ở **tầng API** cho mọi endpoint, lọc theo chủ sở hữu (chống IDOR), worker kiểm chủ sở hữu, endpoint admin chỉ Administrator | 2 ngày |
| 9.4 | Migration: `app_user`, vai trò, `owner_id`, `project_member` (nếu chia sẻ), `audit_log`, hạn mức; dữ liệu local gán cho một tài khoản chủ; up/down sạch SQLite + PG 16. **Migration mới đánh số từ `0009`** (hiện có 0001–0008) | 1 ngày |
| 9.5 | Giao diện: đăng nhập/đăng ký, hồ sơ, xoá tài khoản, quản trị người dùng, thông báo vượt hạn mức; ẩn chức năng theo vai trò (bổ sung, không thay kiểm quyền API) | 1,5 ngày |
| 9.6 | Kiểm thử bảo mật: ma trận `RBAC-` endpoint × actor, truy cập chéo dự án, CSRF, phiên hết hạn, audit log không chuỗi, chặn dò mật khẩu | 1 ngày |
| 9.7 | Đồng bộ luận văn: Ch.1 use case + actor, Ch.3 kiến trúc/PDM, Ch.4B test `AUTH-`/`RBAC-` → plan-report P-8 | 1 ngày |

Test ID `AUTH-` và `RBAC-` **chưa có** trong `test-plan.md`.

---

## F. Việc chờ người — chặn tiến độ, không tự làm được

| # | Việc | Ai | Chặn mục nào |
| --- | --- | --- | --- |
| F-a | Điền biên bản kiểm tay a11y (UX-02) — ba bảng hiện trống, và phải kiểm lại sau V-1 | Người kiểm | 4.6, 7.5 |
| F-b | Quyết định chính sách cổng miền: A / A+B / C (khuyến nghị **A**) | Trọng + GVHD | 1.6 |
| F-c | Bật 6 luồng + `DF_LORA_MERGE` trong `.env` (p95 28,1 s thay vì 39,1 s; lệch ≤ 5e-6) — nếu bật, ghi một dòng vào biên bản phục vụ | Trọng | 1.4 |
| F-d | Đồng ý tải UniProt features, AlphaFold DB, MaveDB | Trọng | 2.4, 2.5, 3.1 |
| F-e | Trả lời ba câu hỏi §7 của biên bản rà giao diện | Trọng | 7.4 (V-3, V-5) |
| F-f | **Quyết định D-S1** (triển khai công khai + tài khoản) | Trọng + GVHD | toàn bộ nhóm 8, 9 |
| F-g | Tạo tài khoản đám mây, tên miền, billing alarm | Trọng | 8.3–8.6 |
| F-h | Chốt **phiên bản hệ thống đưa vào luận văn** (plan-report P-7) | Trọng | plan-report 6.1–6.7 |
| F-i | Quyết định commit 3 skill mới + `.impeccable/` | Trọng | A-6 |

---

## G. Đồng bộ tài liệu và luận văn

### G.1 Tài liệu hệ thống lệch so với mã (theo plan-system §8 bước 5)

Các tệp dưới đây cập nhật lần cuối **19/11**, trước lượt sửa UI 22/11:

| Tệp | Cần cập nhật |
| --- | --- |
| `test-plan.md` | Thêm `UX-11`, `UX-12`, `E2E-11`; sau này `AUTH-`, `RBAC-`, `DATA-06…08`, `ANN-`, `DOM-` mới |
| `ui-design.md` | Bố cục trang kết quả mới (footprint trong khối ma trận, inspector cột phải dính ở ≥ 1400 px); chú giải thang theo 7.4c |
| `srs.md` | Cập nhật lần cuối **07/11** — lệch xa nhất. FR-20 retired đã khớp UI sau V-2, nhưng các tính năng từ 18/11 (chọn model, so sánh model, báo cáo, gợi ý, footprint protein, phân tán seed) chưa phản ánh. Nhóm 9 sẽ thêm actor và UC mới |
| `openapi.yaml`, `db-design.md`, `app/INSTALL.md` | Kiểm lại sau mỗi gói việc mới (hiện khớp tới 19/11) |
| `app/DEVIATIONS.md` | Đã có mục cho V-1/V-2; thêm cho V-3…V-5 khi làm |

### G.2 Phía luận văn (plan-report §6, cổng G-SYS)

Cổng G-SYS mở khi có `app/acceptance-system-<ngày>.json` của đợt được chọn đưa vào luận văn. Sau đó:

| # | Việc |
| --- | --- |
| 6.1 | Vẽ lại use case tổng thể từ SRS mới (thêm chọn model, so sánh, báo cáo…) |
| 6.2 | Kiến trúc và triển khai từ `docker-compose.yml` thực tế |
| 6.3 | CDM/LDM/PDM: chạy lại `dump_app_schema.py` → `build_app_assets.py` cho migration 0005–0008 (và 0009+ nếu làm nhóm 9) |
| 6.4 | Chương 1: use case/FR/NFR theo SRS mới; FR-20 giữ retired |
| 6.5 | Ch.4B: generator đọc biên bản `acceptance-system-<ngày>.json` mới |
| 6.6 | Thêm vào Ch.3B chỉ các tính năng chính (1.3 phân tán seed, 2.1 footprint protein) |
| 6.7 | Phụ lục A: chụp lại ảnh bằng `e2e/screenshots.spec.ts` trên **bản sao** DB. Hiện `report/assets/screenshots/` **thiếu 06b/07b/08b** đã có ở `app/docs/screenshots/light/`; và toàn bộ ảnh cần chụp lại sau V-1/V-3 |
| RS-6 | Bỏ ngày nghiệm thu khỏi văn xuôi; actor theo P-8 |

Phần nào chưa xong khi tới hạn nộp → viết vào **Future Work**, không mô tả như tính năng đã có.

---

## H. Việc chưa nằm trong plan-system nhưng cần cho "sản phẩm hoàn thiện"

Từ [tip-system.md](../tip-system.md). Mỗi mục là **đề xuất**, chưa được duyệt.

| # | Việc | Vì sao | Ước lượng |
| --- | --- | --- | --- |
| H-1 | **Rà bảo mật trước khi công khai**: `/security-review` trên diff, cộng Semgrep/CodeQL. Bắt buộc theo tip §2.4 trước nhóm 8–9 (IDOR, CSRF, CORS, secrets, header) | Hiện chưa chạy lần nào; là điều kiện của 8.3/9.6 | 0,5 ngày |
| H-2 | **Hook thay vì chỉ ghi trong CLAUDE.md** (tip A-4): chặn sửa `data/raw/`, chặn sửa `output/official/`, chặn đổi `DF_DEFAULT_MODEL_ID` trong mã/test (R-8), chạy `ruff`/`tsc` sau khi sửa tệp | CLAUDE.md là lời khuyên, hook chạy chắc chắn | 0,5 ngày |
| H-3 | **Script đối chiếu truy vết** UC → FR/NFR → endpoint → test ID, báo yêu cầu nào không có test (tip §2.1) | Hiện đối chiếu bằng tay giữa `srs.md` và `test-plan.md` | 0,5 ngày |
| H-4 | **Mục DOME** (Data, Optimization, Model, Evaluation) trong model card `/model/:id` và phụ lục luận văn (tip B-1) | Chuẩn báo cáo model của ELIXIR; model card hiện chưa có mục này | 0,5 ngày |
| H-5 | **Test dựa trên tính chất** (Hypothesis) cho đầu vào chuỗi: ký tự lạ, độ dài sai, chữ thường, FASTA nhiều bản ghi (tip §2.4) | Bộ test hiện là ca cố định | 0,5 ngày |
| H-6 | **Golden sample khoa học** thành test tách riêng: WT trùng train → cảnh báo; ngoài miền → bị chặn; ô WT → không có điểm | Đang rải trong các test chức năng, khó dùng làm bằng chứng khoa học | 0,25 ngày |
| H-7 | **Skill triển khai riêng** `.claude/skills/deploy/` (build → test → staging → smoke → production) sau khi chạy tay ổn định vài lần (tip §2.5) | Tránh bỏ bước ở lần triển khai sau | 0,25 ngày |
| H-8 | **Hoàn thiện `tip-system.md`**: tệp hiện **bị cắt giữa bảng §3 ở dòng 97** (mục B-7 chỉ còn "**Th"); §4 (agent rà độc lập) và mục nguồn được nhắc trong phần mở đầu nhưng không tồn tại | Tệp đang được dẫn chiếu từ `plan-system.md` §6b | 0,25 ngày |
| H-9 | **Prototype trước khi code** cho 2.4/2.5/3.1 (tip §2.2): dựng HTML fixture hoặc Artifact, cho một nhà nghiên cứu thử theo tác vụ thật | Workspace UI v2 là tiền lệ tốt; ba mục này đều đổi màn hình nhiều | 0,5 ngày/mục |

---

## I. Thứ tự đề xuất

```text
A (nợ kiểm chứng 22/11)
  └─> B 7.4 V-4 → V-3 → V-5 → 7.2 còn lại → 7.5   [cần F-e]
        └─> G.1 đồng bộ tài liệu hệ thống
              ├─> F-a kiểm tay a11y (sau khi bố cục đã chốt)  → 4.6 đóng
              ├─> C.2 đợt 3: 3.6 → 3.2 → 3.1 → 2.4 → 2.5 → 5.3  [cần F-d]
              │     (3.6 và 3.2 không cần tải dữ liệu ngoài → làm trước)
              ├─> H-1…H-6 (chất lượng, trước khi công khai)
              └─> G.2 plan-report 6.1–6.7  [cần F-h, cổng G-SYS]
                    └─> D-S1  [F-f]
                          └─> E 9.1–9.4 → D 8.1–8.3 → E 9.5–9.6 → D 8.4–8.7 → 9.7
```

Lý do thứ tự: không mở cổng ra Internet khi 9.3/9.6 chưa pass; `3.6`/`3.2` làm được ngay vì không cần Trọng đồng ý
tải dữ liệu ngoài; `5.3` (song ngữ) đứng cuối vì là mục cắt đầu tiên.

## J. Ước lượng tổng

| Khối | Ngày làm việc |
| --- | --- |
| A — nợ kiểm chứng | 1 |
| B — nhóm 7 còn lại | 2,75 |
| C — nhóm 1–5 còn lại (không tính 1.4 c/d tuỳ chọn) | 22 + 1 ngày của người |
| D — nhóm 8 | 7,5 |
| E — nhóm 9 | 9 |
| G — đồng bộ tài liệu hệ thống + luận văn | 1,5 + 5 (plan-report đợt 3) |
| H — đề xuất ngoài plan-system | 3,75 |
| Tích hợp/sửa lỗi/nghiệm thu (≈ 10 %) | 5 |
| **Tổng** | **≈ 57,5 ngày làm việc (~12 tuần)**, trong đó 16,5 ngày chờ D-S1 |

Nếu cắt theo rủi ro của plan-system §7: bỏ `5.3`, `2.5`, nhóm 8–9 → còn **≈ 27 ngày (~5,5 tuần)** cho một sản phẩm
local hoàn thiện, và triển khai công khai + phân quyền ghi vào Future Work.

---

## K. Ràng buộc nhắc lại cho mọi mục trên

- R-1/R-2: nhãn giới hạn đứng **trước** số trong DOM; thang màu khoa học (Viridis đảo, PuOr, hatch WT) không đổi.
- R-3/NFR-09: không gửi chuỗi ra ngoài; truy cập dịch vụ ngoài là opt-in và chỉ gửi accession/URN.
- R-4: sửa `openapi.yaml` → `npm run gen:api` → viết code, không gõ kiểu tay.
- R-5: migration mới từ `0009`, up/down sạch trên SQLite **và** PG 16.
- R-6: nguồn chưa rõ giấy phép thì không nạp; ghim SHA-256, ghi `data/README.md` cùng phiên.
- R-7/R-8: không train lại, dữ liệu nhập không vào benchmark; đổi model phục vụ cần biên bản.
- R-9/R-10: mỗi gói việc kết thúc bằng Docker test hai backend + e2e hai model, ghi DEVIATIONS và biên bản nghiệm thu
  **mới**.
- R-11/R-12: bản local loopback vẫn là cấu hình chuẩn; không phát sinh chi phí, không tạo tài khoản đám mây thay
  Trọng.

---

## L. Phân loại: làm ngay được / chờ quyết định

Bổ sung cùng ngày 22/11 theo yêu cầu của Trọng. Ký hiệu: **🟢 làm ngay** (không cần quyết định, không cần tải dữ
liệu ngoài, không cần tài khoản) · **🟡 làm được một phần ngay** (phần còn lại cần xác nhận nhỏ hoặc phụ thuộc mục
khác) · **🔴 chờ quyết định** · **👤 việc của người**, Claude không làm thay.

### L.1 🟢 Làm ngay được — 20 việc

| # | Việc | Khối | Ước lượng |
| --- | --- | --- | --- |
| 1 | A-1 chạy `real.spec.ts` trên backend thật | A | 0,25 ngày |
| 2 | A-3 `make docker-e2e` với npz **và** LoRA-D mặc định | A | 0,25 |
| 3 | A-5 viết `app/acceptance-system-2026-11-22.{md,json}` | A | 0,25 |
| 4 | 7.2 chụp phần còn thiếu: luồng job protein, import, so sánh có dữ liệu; trạng thái loading/error; 390 px theme tối | B | 0,25 |
| 5 | 7.4 **V-4** ngôn ngữ kỹ thuật: bỏ "Set override_domain to true", `P(ΔPSI ≥ 1)`, "out-of-fold (development) benchmark", "domain gate" kèm "?" | B | 0,5 |
| 6 | 7.4b bấm ô không kéo trang xuống bảng Ranking; thêm "Add to shortlist" vào inspector | B | 0,25 |
| 7 | 7.4c chú giải thang "Higher probability →"; padding hàng Ranking; `text-wrap: balance` ở 390 px; ngày ClinVar vào provenance; thu gọn hai nút sidebar | B | 0,25 |
| 8 | 7.5 kiểm lại và cập nhật ảnh chuẩn (trừ phần kiểm tay) | B | 0,75 |
| 9 | 3.6 gói dự án xuất/nhập `.zip` có manifest SHA-256 | C | 3 |
| 10 | G.1 thêm `UX-11`, `UX-12`, `E2E-11` vào `test-plan.md` | G | 0,25 |
| 11 | G.1 cập nhật `ui-design.md` cho bố cục trang kết quả mới | G | 0,25 |
| 12 | G.1 cập nhật `srs.md` cho các tính năng 18/11 (chọn model, so sánh model, báo cáo, gợi ý, footprint protein, phân tán seed) — **trừ** actor/UC của nhóm 9 | G | 0,5 |
| 13 | G.1 kiểm lại `openapi.yaml`, `db-design.md`, `INSTALL.md` | G | 0,25 |
| 14 | G.1 ghi DEVIATIONS cho V-3…V-5 khi làm | G | — |
| 15 | H-1 chạy `/security-review` trên diff | H | 0,5 |
| 16 | H-3 script đối chiếu truy vết UC → FR/NFR → endpoint → test ID | H | 0,5 |
| 17 | H-4 thêm mục DOME vào model card `/model/:id` | H | 0,5 |
| 18 | H-6 tách golden sample khoa học thành test riêng | H | 0,25 |
| 19 | H-8 hoàn thiện `tip-system.md` (đang bị cắt giữa bảng §3, mục B-7) | H | 0,25 |
| 20 | H-9 prototype HTML fixture cho 2.4 / 2.5 / 3.1 trước khi code | H | 0,5/mục |

**Tổng 🟢 ≈ 10 ngày**, trong đó 3,25 ngày là đóng nợ kiểm chứng + nhóm 7 và 3 ngày là mục 3.6.

### L.2 🟡 Làm được một phần ngay — 11 việc

| # | Việc | Phần làm ngay được | Phần chờ |
| --- | --- | --- | --- |
| 1 | 7.4 **V-3** gộp banner | Gộp domain + warning + evidence thành một dải có thứ bậc, bỏ câu lặp ở tile 7, banner không lồng panel | Câu hỏi §7: dải evidence có lặp ở cuối trang không (mặc định đề xuất: **không lặp**, provenance chỉ cho export) |
| 2 | 7.4 **V-5** New analysis | Gộp nguồn chuỗi vào thẻ Single peptide, giữ Predict trong khung nhìn đầu | Ghi chú model retired chuyển sang tooltip hay model card |
| 3 | Câu hỏi §7 "giữ Top 10 hay Ranking" | — | Trọng chọn; ảnh hưởng heuristic 8 (Top 10 trùng 10 dòng đầu Ranking) |
| 4 | 1.4 c ONNX Runtime FP32 | Đo và kiểm parity ≤ 1e-5 | Thêm dependency vào `requirements-lora.txt` → nên hỏi trước |
| 5 | 1.4 d GPU | — | Cần máy có GPU; máy Windows/CUDA đang dùng cho nhánh nghiên cứu |
| 6 | 3.1 MaveDB | **Toàn bộ phần offline**: ánh xạ schema, kiểm tra, xác nhận trước khi lưu, test `DATA-01`/`DATA-03` trên 26 score set CC0 đã có trong `data/raw/mavedb` | Chỉ phần tải theo URN qua mạng cần Trọng đồng ý (`DATA-02` kiểm "không request khi chưa opt-in" vẫn chạy offline) |
| 7 | 3.2 ClinVar có phiên bản | Cơ chế nạp song song, giữ `clinvar_file_date`, báo cáo khác biệt, test `DATA-04`/`DATA-05` bằng fixture | Tải snapshot ClinVar **mới** thật |
| 8 | 5.3 song ngữ | Lớp i18n, bộ chọn ngôn ngữ, `lang` trên `html` | Trọng chốt **có làm hay cắt** — là mục cắt đầu tiên; bản dịch nhãn khoa học phải duyệt từng nhãn |
| 9 | 8.1, 8.2 chuẩn bị triển khai | Bảng so sánh free tier (kiểm điều khoản tại thời điểm làm) và đo RAM/CPU npz vs LoRA-D — không tốn phí, không tạo tài khoản | plan-system quy định nhóm 8 **chỉ bắt đầu sau D-S1**; làm trước là đổi thứ tự, cần Trọng đồng ý |
| 10 | 9.1 bảng quyền | Soạn **nháp** bảng actor × quyền × tài nguyên để Trọng duyệt | Hiệu lực và phần còn lại chờ D-S1 |
| 11 | H-2 hook chặn, H-5 Hypothesis | Viết sẵn hook và bộ sinh dữ liệu | Sửa `settings.json` và thêm dependency dev → cần Trọng đồng ý |

### L.3 🔴 Chờ quyết định — 7 nhóm, ≈ 32 ngày bị chặn

| # | Chặn bởi | Ai quyết | Mục bị chặn | Ngày |
| --- | --- | --- | --- | --- |
| 1 | Chính sách cổng miền: A / A+B / C (khuyến nghị **A**) — biên bản đã soạn, mục 5 còn trống | Trọng + GVHD | 1.6 | 0 (chọn A) hoặc 1 |
| 2 | Đồng ý tải UniProt features + kiểm giấy phép nguồn biến thể quần thể | Trọng | 2.4 | 4 |
| 3 | Đồng ý tải AlphaFold DB + chốt viewer sau khi kiểm CSP | Trọng | 2.5 | 4 |
| 4 | **D-S1** đổi phạm vi (triển khai công khai) | Trọng + GVHD | D-S1, 8.3–8.7 | 7,5 |
| 5 | **D-S1** (tài khoản) | Trọng + GVHD | 9.2–9.7 | 9 |
| 6 | Cổng **G-SYS** + chốt phiên bản hệ thống đưa vào luận văn (P-7) | Trọng | plan-report 6.1–6.7 | 5 |
| 7 | Nhóm 8 phải chạy tay ổn định trước | — | H-7 skill triển khai | 0,25 |

### L.4 👤 Việc của người — Claude không làm thay

| # | Việc | Vì sao |
| --- | --- | --- |
| 1 | A-6 quyết định commit 25 tệp đang sửa + 3 skill mới + `.impeccable/` + hồ sơ rà giao diện | Q-10: không tự commit/push |
| 2 | 4.6 điền `app/a11y-manual-2026-11-18.md` — bàn phím K1–K12, trình đọc màn hình S1–S6, màu C1–C4 (ba bảng hiện trống); phải kiểm **lại** sau khi bố cục V-1/V-3 chốt | Kiểm tay bằng NVDA/Orca là việc của người; UX-02 chỉ đạt khi có tên người kiểm và ngày |
| 3 | F-c bật 6 luồng + `DF_LORA_MERGE` trong `.env` (p95 28,1 s thay vì 39,1 s) | Đổi cấu hình phục vụ; nếu bật thì ghi một dòng vào biên bản phục vụ |
| 4 | F-g tạo tài khoản đám mây, tên miền, billing alarm mức 0 | R-12 |
| 5 | F-h chốt phiên bản hệ thống đưa vào luận văn | Mốc của plan-report |

### L.5 Đề xuất việc làm ngay, theo thứ tự

1. Đóng nợ kiểm chứng A (đang làm): `real.spec` → `docker-e2e` hai model → biên bản.
2. **V-4** (sửa chữ, rủi ro thấp) + 7.4b + 7.4c, rồi 7.2 phần còn thiếu.
3. G.1 đồng bộ `test-plan.md`, `ui-design.md`, `srs.md` — đang lệch và không chặn bởi ai.
4. **H-1 `/security-review`** — chưa chạy lần nào, là điều kiện của 8.3/9.6, nên chạy sớm để còn thời gian sửa.
5. **3.6** gói dự án (3 ngày, hoàn toàn độc lập) và **3.1 phần offline** (fixture CC0 đã có) — hai mục đợt 3 duy nhất
   không cần tải dữ liệu mới.
6. H-3, H-4, H-6, H-8 — mỗi mục ≤ 0,5 ngày, tăng chất lượng hồ sơ mà không đụng khoa học.

Việc hỏi Trọng sớm nhất để mở nhiều đường: **D-S1** (mở 16,5 ngày), **đồng ý tải dữ liệu** (mở 8 ngày), **quyết định
1.6** (đóng một mục dở), **ba câu hỏi §7 của biên bản rà giao diện** (mở V-3, V-5).

---

## M. Tiến độ thực hiện trong ngày 22/11/2026

Cập nhật sau khi Trọng duyệt bốn quyết định (Top 10: giữ cả hai bỏ trùng · song ngữ: làm sau cùng · cho phép cả ba
thay đổi môi trường · cổng miền: **A + B**) và đồng ý tải UniProt/AlphaFold.

### Đã xong

| Khối | Việc | Bằng chứng |
| --- | --- | --- |
| A | A-1…A-5 nợ kiểm chứng | [acceptance-system-2026-11-22.md](app/acceptance-system-2026-11-22.md): PG 344/19, SQLite 363, e2e thật 14+1 và 15/15, tĩnh sạch |
| C | **1.6 cổng miền** (quyết định A + B, đã triển khai) | `TRANSFER_WEAK_OUTSIDE_DOMAIN`, `HIGH_PSI_TRANSFER_CAVEAT_MODELS`; `DOM-03` 9 ca; [DEVIATIONS §19](app/DEVIATIONS.md); biên bản §5/§5.1 đã điền |
| B | **7.4 V-4** nhãn khoa học hiển thị, thông báo "Score anyway", "domain gate" | `lib/labels.ts`; `UX-13` trong test-plan |
| B | **7.4b** ghim từ inspector; bấm ô không kéo trang | `usePinned`; `UX-11` (2 ca Vitest) |
| B | **7.4c** chú giải thang, mật độ bảng, nút sidebar, `text-wrap`, ngày ClinVar | DEVIATIONS §18 |
| B | **7.2** bổ sung dark 390 px + luồng job/import/so sánh có dữ liệu + loading/error | `app/docs/ui-review-2026-11-22/after-round2/` (68 tệp, axe 0 vi phạm) |
| B | **V-6, V-7** hai lỗi tương phản serious tìm thêm, đã sửa và có test chặn hồi quy | [ui-review §10.2](app/ui-review-2026-11-22.md); `tests/contrast.test.ts` (52 ca) |
| G.1 | `test-plan.md` (UX-11/12/13, ghi chú E2E-11), `ui-design.md` §12.4h, DEVIATIONS §18–19 | — |
| H-8 | `tip-system.md` hoàn thiện (B-7, B-8, §4, Nguồn) | — |

### Phát hiện khi làm

- **H-5 đã có sẵn một phần:** `hypothesis==6.170.5` nằm trong `backend/requirements-dev.txt` và đã dùng ở
  `tests/test_unit.py`. Việc còn lại chỉ là **mở rộng** bộ sinh dữ liệu cho FASTA nhiều bản ghi và chữ thường, không
  phải thêm phụ thuộc.
- **V-6 là lỗi có từ trước và ảnh hưởng mọi nút chính:** hover làm nhãn trắng nằm trên nền `--soft` (1,14:1). Lượt rà
  đầu không thấy vì axe chạy khi con trỏ không nằm trên nút. Đây là lý do nên chụp cả trạng thái tương tác, không chỉ
  trang tĩnh.

### Lượt thứ ba cùng ngày — V-3, V-5 (sau khi Trọng trả lời ba câu hỏi §7)

| Việc | Kết quả |
| --- | --- |
| **V-3** | `EvidenceStrip` gộp bốn banner thành một dải có thứ bậc; xoá `DomainBanner`, `WarningList`, `EvidenceLabel`; giữ bốn `data-testid` để test cũ còn hiệu lực. Không in lại câu `message` của domain khi cảnh báo đã nói đúng điều đó và câu đó không chứa số |
| **V-5** | Segmented control trong một thẻ (giữ ARIA tab), cảnh báo một dòng, Predict trong khung nhìn đầu, danh sách model không phục vụ gấp vào `<details>` |
| Quyết định kèm theo | Giữ cả Top 10 và Ranking (bỏ trùng) · dải evidence và footer provenance giữ cả hai, không trùng nội dung (FR-14 buộc footer có event/evidence) · màn 360–390 px chỉ cần không vỡ |
| Kiểm | Vitest **223/223**, Playwright mock **41/41** (ảnh chuẩn UX-01 cập nhật lần thứ ba), tsc/eslint sạch. Hai lượt chạy song song từng báo hỏng vì hết giờ — chạy riêng thì đạt |

### Còn lại ngay sau đây

| Việc | Chặn bởi |
| --- | --- |
| 7.5 đóng nhóm 7 | Đang chạy: `make docker-test` hai backend + `make docker-e2e` hai model |
| Kiểm tay a11y (4.6/UX-02) | Người; và phải sau khi bố cục chốt |
| 3.6, 3.1 offline, 3.2 cơ chế, 2.4, 2.5 | — (2.4/2.5 đã được đồng ý tải dữ liệu) |
| H-1 `/security-review`, H-2 hook, H-3 truy vết, H-4 DOME, H-5 mở rộng, H-6 golden sample | — |
| 1.4c ONNX | — (đã được phép thêm phụ thuộc) |
| 5.3 song ngữ | Làm sau cùng theo quyết định |
