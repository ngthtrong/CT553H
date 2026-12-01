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
| H-4 | **Mục DOME** (Data, Optimization, Model, Evaluation) trong model card `/model/:id` và phụ lục luận văn (tip B-1) | Chuẩn báo cáo model của ELIXIR; model card hiện chưa có mục này | 0,5 ngày — **xong 29/11 phần giao diện/API**: `api/dome.py`, `ModelCard.dome`, DOME-01…04; phụ lục luận văn vẫn chờ plan-report §6 (P-7) |
| H-5 | **Test dựa trên tính chất** (Hypothesis) cho đầu vào chuỗi: ký tự lạ, độ dài sai, chữ thường, FASTA nhiều bản ghi (tip §2.4) | Bộ test hiện là ca cố định | 0,5 ngày — **xong 29/11**: `tests/test_properties.py` PROP-01…06; tìm ra lỗi viết hoa ký tự không phải ASCII ở 3 đường nhập backend và 2 chỗ frontend, đã sửa (DEVIATIONS §31, §33) |
| H-6 | **Golden sample khoa học** thành test tách riêng: WT trùng train → cảnh báo; ngoài miền → bị chặn; ô WT → không có điểm | Đang rải trong các test chức năng, khó dùng làm bằng chứng khoa học | 0,25 ngày |
| H-7 | **Skill triển khai riêng** `.claude/skills/deploy/` (build → test → staging → smoke → production) sau khi chạy tay ổn định vài lần (tip §2.5) — **30/11: chưa làm, đúng kế hoạch khối D §12**: quy trình tay đã viết ở `system/DEPLOY.md`; tạo skill sau khi Trọng triển khai tay ổn định ít nhất hai lần | Tránh bỏ bước ở lần triển khai sau | 0,25 ngày |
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

### Mục 3.1 — nhập MaveDB theo URN, xong 23/11/2026 `[ĐO]`

| Phần | Nội dung |
| --- | --- |
| Nguyên tắc | Bộ ánh xạ **chỉ ánh xạ**: rows đi qua nguyên `importer.validate` và đường staged-preview của tệp tải tay; commit vẫn tường minh (FR-28) |
| Endpoint khoa học | `compatibility: other` → so sánh báo ô ghép được nhưng **không gộp** MAE/Spearman (FR-30) |
| Quyền riêng tư | Đọc đĩa trước (26 bộ CC0 có sẵn); `DF_MAVEDB_FETCH` **mặc định tắt**, khi bật chỉ gửi URN; URL/đường dẫn/id trần bị từ chối trước khi đọc gì |
| Toạ độ | Vị trí trong vùng chồng 5 residue xuất hiện ở **cả hai** tile, không gộp; biến thể mà residue tham chiếu không khớp thì báo cáo, không tự chỉnh lệch |
| Test | **DATA-01…03**: 20 ca backend (1 ca trên file thật: 4112/4409, tổng khớp) + 4 ca Vitest; `DATA-02` biến mọi lời gọi mạng thành lỗi test |

Còn thiếu: **chưa tải score set nào qua mạng** (mặc định tắt), nên đường fetch chưa có bằng chứng chạy thật.

### Mục 3.2 — dữ liệu tham chiếu có phiên bản, xong 23/11/2026 `[ĐO]`

| Phần | Nội dung |
| --- | --- |
| Lược đồ | Migration **`0009`**: bảng `clinvar_snapshot` (một hàng mỗi file đã nạp: ngày file, nguồn, **scope**, trạng thái, số biến thể, ghi chú ETL) và `clinvar_variant.snapshot_id`; khoá chính thành `(snapshot_id, variation_id)`; **partial unique index** đảm bảo đúng một snapshot `active` |
| Kích hoạt là đổi cờ | Không chép hàng nào. Trên dữ liệu thật ~2,3 triệu hàng, đổi file phục vụ là tức thì |
| ETL | Mặc định vẫn kích hoạt file vừa nạp (runbook cũ không đổi); `--clinvar-keep-active` nạp để so sánh mà không đổi thứ đang phục vụ; `--clinvar-activate <id>`; `--clinvar-snapshots` liệt kê kèm khác biệt |
| API | `GET /v1/sources/clinvar`: file đang dùng, file đã nạp bên cạnh, và khác biệt (thêm/bớt/đổi phân loại + mẫu tối đa 20 mỗi loại, có `clinsig_before`) |
| Giao diện | Mục "ClinVar version in use" trên trang About; **không có nút kích hoạt** — quyết định đó thuộc ETL vì nó đổi thứ mà mọi phân tích sau này được chú giải |
| Test | **DATA-04** (phân tích đã lưu không đổi sau khi kích hoạt file mới: overlay, CSV export và báo cáo HTML; cả qua restart) và **DATA-05** (khác biệt báo cáo khớp đếm trực tiếp bằng SQL): 5 ca backend + 3 ca Vitest |

Hai lỗi do test cũ bắt được: (1) **ETL mất tính luỹ đẳng** (`ETL-02`) vì lượt đầu tôi xoá rồi chèn lại snapshot — sửa
thành refresh tại chỗ; (2) nghĩa của "ClinVar chưa nạp" đổi — trước là bảng biến thể rỗng, nay là không có snapshot
active — nên tách test cũ thành hai ca rõ nghĩa (chưa nạp → 503; đã nạp nhưng tile này không có biến thể → 200 với
overlay rỗng).

### Mục 3.6 — gói dự án, xong 23/11/2026 `[ĐO]`

| Phần | Nội dung |
| --- | --- |
| Contract | `openapi.yaml`: `GET /v1/projects/{id}/package` (application/zip) và `POST /v1/projects/package` (multipart) + schema `PackageImportReport`; kiểu client sinh bằng `npm run gen:api` |
| Backend | `api/package.py`: gói gồm manifest (hash từng mục, schema revision, code version, model id + weights hash), project, analyses + cells, jobs + items, datasets committed + observations + tệp gốc, comparisons. **Không mang trọng số.** Nhập: kiểm manifest và schema **trước**, rồi luôn tạo dự án mới và sinh lại mọi id |
| Giới hạn an toàn | Chỉ đọc đúng các mục manifest liệt kê và reader nhận; từ chối tên có `..` hoặc `/` đầu, > 5.000 mục, > 512 MiB sau giải nén; `DF_MAX_PACKAGE_BYTES` mặc định 64 MiB |
| Không có migration | Head vẫn `0008`; gói là dữ liệu dẫn xuất (db-design §10e) |
| Test | **DATA-06…08**: 13 ca backend (vòng xuất–nhập trên CSDL sạch so từng ô và từng trường provenance; 9 kiểu gói hỏng; schema khác), 4 ca Vitest, 1 ca Playwright round trip trong trình duyệt thật |
| Giao diện | Nút "Export project" ở trang dự án, "Import project" ở danh sách dự án; hộp thoại nói rõ **luôn tạo dự án mới** và **không mang trọng số**; mục không nhập được hiện thành câu, không hiện mã lý do |

Hai điều phát hiện khi làm: (1) môi trường **jsdom + undici gửi phần file rỗng**, nên luồng round trip thành công
phải là Playwright chứ không phải Vitest — đã ghi lý do trong cả hai tệp test; (2) `TRACE-05` (vừa viết ở pha 0) bắt
được chính tôi quên cập nhật phạm vi FR ở header `test-plan.md`.

### 7.5 — cổng §8 chạy lại sau cả ba lượt sửa `[ĐO]` 22/11

| Nhóm | Kết quả |
| --- | --- |
| Backend PostgreSQL 16 (Docker) | **353 pass**, 19 skip (+9 do `DOM-03`) |
| Backend SQLite (Docker) | **372 pass** (+9) |
| Vitest | **223/223** (24 tệp) |
| Playwright mock | **41/41** |
| E2E thật, npz mặc định | **15/15** |
| E2E thật, LoRA-D mặc định | **14 pass**, 1 skip (NF-06) |

Một ca `real.spec` hỏng **chỉ với npz** đã sửa: test so nhãn trên màn hình với dạng lưu đọc từ API, trong khi UX-13 cố
ý viết `out-of-fold` trên giao diện; nhãn LoRA-D không chứa "OOF" nên lượt LoRA-D không phát hiện. Thêm khẳng định CSV
giữ nguyên `# evidence_label=<dạng lưu>`.

### Còn lại ngay sau đây

| Việc | Chặn bởi |
| --- | --- |
| Kiểm tay bàn phím và trình đọc màn hình (4.6/UX-02, phần cuối của 7.5) | **Người** — và phải làm trên bố cục mới |
| Kiểm tay a11y (4.6/UX-02) | Người; và phải sau khi bố cục chốt |
| 3.6, 3.1 offline, 3.2 cơ chế, 2.4, 2.5 | — (2.4/2.5 đã được đồng ý tải dữ liệu) |
| H-1 `/security-review`, H-2 hook, H-3 truy vết, H-4 DOME, H-5 mở rộng, H-6 golden sample | — |
| 1.4c ONNX | — (đã được phép thêm phụ thuộc) |
| 5.3 song ngữ | Làm sau cùng theo quyết định |

---

## N. Thứ tự thực hiện đề xuất cho phần còn lại — 22/11/2026

Thay cho §I (viết trước khi làm nhóm 7). Nguyên tắc sắp thứ tự, theo mức độ ưu tiên:

1. **Việc chặn người khác thì đẩy sớm** — `/security-review` là điều kiện của 8.3/9.6; hook bảo vệ quy tắc cho mọi
   lượt sau; `srs.md` là đầu vào của Ch.1 luận văn.
2. **Việc của người chạy song song, không xếp hàng** — kiểm tay a11y, D-S1, tài khoản đám mây không cần Claude chờ.
3. **Mục không cần dữ liệu ngoài làm trước** mục cần tải, để một lần tải dữ liệu phục vụ được nhiều mục.
4. **Chốt phiên bản luận văn sớm, không chờ hết hệ thống** — nhánh báo cáo là đường tới hạn nộp, không phải nhánh
   tính năng.
5. **Rủi ro cao để sau** — 2.5 (CSP/WebGL) và 5.3 (dịch nhãn khoa học) là hai mục dễ phải cắt.

### Pha 0 — ngay bây giờ, song song hai luồng · ≈ 1,5 ngày Claude + 1 ngày người

| Luồng | Việc | Vì sao đặt đầu |
| --- | --- | --- |
| **Người** | **4.6/UX-02** kiểm tay bàn phím và trình đọc màn hình trên bố cục mới | Chặn việc đóng hẳn 7.5, và chặn ảnh Phụ lục A (plan-report 6.7). Làm ngay vì bố cục vừa chốt; nếu đợi thì phải kiểm lại lần nữa |
| Người | **D-S1** và **P-7** đưa ra trao đổi với GVHD | Hai quyết định này chặn 26 ngày việc (nhóm 8–9 và đợt 3 của báo cáo); hỏi sớm thì không phải chờ về sau |
| Claude | ~~**H-1 `/security-review`**~~ — **xong 22/11**: một lỗ phân quyền ở profile `vps`, đã sửa ở biên Caddy + 4 ca `SEC-06`; mọi mục khác sạch. [DEVIATIONS §21](app/DEVIATIONS.md) | Chưa chạy lần nào. Là điều kiện của 8.3/9.6; phát hiện sớm thì còn thời gian sửa |
| Claude | ~~**H-2 hook**~~ — **xong 22/11**: `.claude/settings.json` + `.claude/hooks/`; chặn `data/raw/`, `output/official/`, `.env`, phép gán `DF_DEFAULT_MODEL_ID` từ code/test; `ruff`/`tsc` async sau mỗi lần sửa. Đã kiểm hook chặn thật | Giá trị giảm dần theo thời gian: hook chỉ bảo vệ những lượt làm **sau** nó |
| Claude | ~~**G.1 `srs.md`**~~ — **xong 22/11**: v0.3 với UC-11…13, FR-37…57, NFR-21…24, CON-9…11, R-7…10; thêm `DOM-03`/`UX-01`/`UX-02` vào test-plan; truy vết hai chiều không còn ID lệch | Tài liệu lệch xa nhất (mốc 07/11) và là đầu vào trực tiếp của plan-report 6.1 và 6.4 |

### Pha 1 — đợt 3 phần không cần dữ liệu ngoài · ≈ 6 ngày

| Thứ tự | Việc | Vì sao ở đây |
| --- | --- | --- |
| 1 | ~~**3.6 gói dự án xuất/nhập `.zip`**~~ — **xong 23/11**, cổng §8 đã đóng ([biên bản](app/acceptance-system-2026-11-23.md)) | Hoàn toàn độc lập, không chờ ai. Giá trị khoa học cao (tái lập một kết quả trên máy khác — B-5), và là thứ hội đồng dễ hỏi |
| 2 | ~~**3.2 dữ liệu tham chiếu có phiên bản**~~ — **xong 23/11** | Làm **trước** 2.4: cơ chế "nạp snapshot mới song song bản cũ + báo cáo khác biệt" nay đã có và 2.4 dùng lại được cho nguồn UniProt. Chỉ việc **tải** snapshot ClinVar mới thật là còn lại (cần Trọng đồng ý tải) |

~~Chen vào giữa hai mục trên~~ — **H-3 và H-6 xong 22/11**: `tests/test_traceability.py` (`TRACE-01…05`, tìm thêm hai
lỗ NFR-12/NFR-17 và đã vá bằng `NF-08`, `COV-01`) và `tests/test_golden_sample.py` (`GOLD-01…04`, 10 ca). Xem
[DEVIATIONS §22](app/DEVIATIONS.md).

### Pha 2 — chốt phiên bản luận văn · ≈ 5 ngày, **chạy song song** với pha 3

Ngay khi pha 1 xong là có một mốc đủ tốt để đưa vào luận văn: nhóm 1–5 còn thiếu 2.4, 2.5, 3.1, 5.3 — tất cả đều có
thể viết vào Future Work mà không ảnh hưởng các claim chính. Khi Trọng chốt **P-7** thì làm plan-report 6.1–6.7
(use case, kiến trúc, PDM từ migration mới, Ch.1, số test từ `acceptance-system-2026-11-22.json`, Phụ lục A).

**Không chờ hết hệ thống mới viết báo cáo**: hạn nộp là ràng buộc cứng, tính năng thì không.

### Pha 3 — đợt 3 phần cần dữ liệu ngoài · ≈ 12,5 ngày

| Thứ tự | Việc | Vì sao ở đây |
| --- | --- | --- |
| 1 | **H-9 prototype** cho 2.4 và 3.1 (0,5 ngày/mục) | Hai mục này đổi màn hình nhiều; dựng fixture HTML cho một nhà nghiên cứu thử trước khi code (tip §2.2) |
| 2 | **2.4 chú giải mở rộng** (4 ngày) | Đã có đồng ý tải UniProt features. Dùng lại cơ chế phiên bản của 3.2. **gnomAD vẫn không nạp** khi chưa rõ giấy phép (R-6) |
| 3 | ~~**3.1 MaveDB theo URN**~~ — **xong 23/11** | Phần offline làm bằng 26 score set CC0 đã có; `DF_MAVEDB_FETCH` mặc định tắt nên **chưa tải gì qua mạng** |
| 4 | **2.5 cấu trúc 3D** (4 ngày) | Để sau cùng trong pha: rủi ro CSP (`wasm-unsafe-eval`) và kích thước bundle là cao nhất. Kiểm CSP **trước** khi chọn viewer; nếu phải nới CSP thì cân nhắc bỏ mục này |

Chen vào: **H-4** mục DOME trong model card (0,5 ngày), **H-5** mở rộng bộ sinh Hypothesis (0,5 ngày), **1.4c ONNX**
(1 ngày, parity ≤ 1e-5 là điều kiện giữ model id).

### Pha 4 — triển khai và phân quyền · ≈ 17 ngày · **chỉ sau D-S1**

Thứ tự bên trong pha này quan trọng vì liên quan an toàn dữ liệu:

```text
D-S1 (0,5)
 └─> 9.1 bảng quyền → 9.2 xác thực → 9.3 phân quyền API → 9.4 migration 0009+   (5,5)
       └─> 8.1 chọn gói → 8.2 ngân sách tài nguyên → 8.3 profile public         (3)
             └─> 9.5 giao diện → 9.6 ma trận RBAC + bảo mật                     (2,5)
                   └─> 8.4 quyền riêng tư → 8.5 vận hành → 8.6 kiểm thật → 8.7 DEPLOY.md (3,5)
                         └─> 9.7 đồng bộ luận văn + H-7 skill triển khai        (1,25)
```

Lý do đặt **9.1–9.4 trước 8.3**: không mở cổng ra Internet khi phân quyền chưa có ở tầng API. Lý do đặt **8.1–8.2
trước 9.5**: số đo RAM/CPU quyết định model phục vụ ở profile công khai, mà điều đó đổi nội dung màn hình.

### Pha 5 — cuối cùng · ≈ 4 ngày

**5.3 song ngữ Anh–Việt**, theo quyết định "làm sau cùng". Nếu đến đây mà hạn nộp gần thì cắt và ghi Future Work —
không mất gì đã làm.

### Tổng và điểm cắt

| Pha | Ngày | Cắt được không |
| --- | --- | --- |
| 0 | 1,5 + 1 (người) | Không — chặn mọi thứ khác |
| 1 | 6 | 3.2 có thể hoãn; 3.6 nên giữ |
| 2 | 5 | **Không** — là đường tới hạn nộp |
| 3 | 12,5 | 2.5 cắt trước, rồi 2.4 |
| 4 | 17 | Cắt cả pha nếu không có D-S1 → Future Work |
| 5 | 4 | Cắt đầu tiên |
| Tích hợp, nghiệm thu (≈ 10 %) | 4,5 | Không |
| **Tổng** | **≈ 50,5 ngày** | Bản local hoàn thiện không có pha 4–5: **≈ 29,5 ngày** |

**Nếu hạn bảo vệ gần:** làm pha 0 → pha 1 → pha 2 rồi dừng (≈ 16 ngày), đưa 2.4, 2.5, 3.1, 5.3, triển khai và phân
quyền vào phần "Hướng phát triển" của Kết luận. Đây là phương án an toàn nhất vì nó giữ đủ bằng chứng cho mọi claim
đã viết và không để lại tính năng dở trong mã nguồn chính.

**Cập nhật 29/11/2026.** H-4 (DOME, phần giao diện/API) và H-5 (Hypothesis) xong; 5.3 song ngữ làm xong phần mã
(mọi màn trừ Styleguide), còn chờ Trọng duyệt 174 nhãn khoa học ở `app/i18n-review-2026-11-29.md`. Kế hoạch và
bằng chứng: `plan-ui-blockB-C-2026-11-29.md`, biên bản `app/acceptance-system-2026-11-29b.md`.
