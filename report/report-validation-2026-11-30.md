# Biên bản cập nhật luận văn theo hệ thống đóng băng 30/11/2026 (plan-report §6, P-8)

Lập theo [prompt-blockD-report-2026-11-30.md](prompt-blockD-report-2026-11-30.md) và
[plan-report.md](../plan-report.md) §6 (6.1–6.11), §7b P-8, §9b giai đoạn 2–3. Hệ thống không sửa trong lượt
này. Không commit.

## R0 — Kiểm kê khoảng cách (trước khi sửa)

Đếm trên nguồn LaTeX và PDF bản 29/11 (171 trang, 41 hình, 64 bảng;
[title-sync-validation-2026-11-29.md](title-sync-validation-2026-11-29.md)).

| # | Luận văn đang nói | Hệ thống hiện có (đóng băng 30/11) | Sửa ở |
| --- | --- | --- | --- |
| G-1 | Bản phát hành đầu: 19 bảng, 4 migration, 27 path / 37 thao tác (macro `\nAppTables`, `\nAppMigrations`, `\nAppPaths`, `\nAppOperations` từ hợp đồng đóng băng 17/11) | 33 bảng, 12 migration (0005…0012), 64 path / 78 thao tác (`system/openapi.yaml`), 78 quy tắc truy cập | R1, R5 |
| G-2 | Một actor *Local researcher*; UC-01…10 | Ba actor (Khách, Nhà nghiên cứu với vai trò Chủ/Biên tập/Xem, Quản trị viên) ở profile `public`; UC-11…13 (v0.3) và UC-14…19 (khối D) | R3 |
| G-3 | Ch.1 §First-release scope: "Public hosting, remote deployment and public sharing are outside acceptance"; "Account management, multi-user collaboration … are outside scope" | Tài khoản, phân quyền, chia sẻ dự án, demo khách: đã cài đặt và kiểm thử như profile riêng, **chưa triển khai** | R3 |
| G-4 | UC-10 kết quả "no account or public-sharing requirement" | Vẫn đúng ở bản local; profile `public` thêm chia sẻ dự án (UC-18) | R3 |
| G-5 | NFR Security "Bind application services to loopback"; Constraints "public deployment is not a deliverable" | CON-8 mới: bản local loopback là chuẩn; profile `public` chỉ mở 80/443 qua proxy TLS, chặn `/v1/admin*` ở biên | R3 |
| G-6 | Ch.3B §Product Context: "single trusted operator: there are no accounts, no roles and no sharing … deliberate scope decision" | Đúng cho bản local; sai nếu đọc là toàn hệ thống | R3/R4 |
| G-7 | Ch.3B §Functional Overview: "thirteen screens"; "one product configuration … public hosting and public sharing are excluded" | Hai cấu hình (local chuẩn; `public` đã kiểm trên máy local); thêm màn tài khoản/quản trị | R3/R6 |
| G-8 | Hình kiến trúc: một máy local, chỉ `web` mở cổng; không có worker nhiều bản, cache, trang quản trị, lớp kiểm quyền | Worker nhiều bản (heartbeat, ưu tiên), cache điểm, trang quản trị, `access.enforce` + `check_rules`, Caddy ở `compose.public.yml` | R2 |
| G-9 | Không có hình triển khai riêng; §Local Execution View chỉ một máy | Hai profile: local loopback và `public` (Caddy → nginx → API/worker → PostgreSQL; admin qua SSH tunnel; SMTP ra ngoài; sao lưu mã hoá) | R2 |
| G-10 | CDM ba vùng (Reference / Workspace / Imported); LDM 7 nhóm; PDM 19 dòng | Thêm snapshot ClinVar, UniProt features, model comparison, worker heartbeat, nhóm tài khoản (8 bảng + `project.owner_id`, `analysis_job.submitted_by`) | R1 |
| G-11 | "The delivered configuration keeps the ridge model as default" (Ch.3B, Ch.4B, §transfer-refit, Introduction, Conclusion); "Making it the default on one installation is a local configuration, not a serving decision" | Mặc định của registry vẫn là ridge; bản local của tác giả phục vụ LoRA-D theo biên bản phục vụ; profile `public` dùng ridge vì thời gian chạy trên máy nhỏ | R2/R5/R8 |
| G-12 | Bảng chức năng chỉ có tính năng bản đầu | v0.3: chọn model, phân tán seed, footprint cấp protein, so sánh hai model, danh sách ứng viên, báo cáo HTML, MaveDB, UniProt features, cấu trúc 3D, song ngữ, sao lưu/khôi phục, trang quản trị, nhiều worker, gói dự án, CLI | R6 |
| G-13 | Ch.4B số test bản đầu (`acceptance-2026-11-17`, `docker-validation-2026-11-17`) | Cổng cuối `acceptance-system-2026-11-30b.json`: backend ở hai chế độ × hai CSDL, Vitest 319, Playwright mock 50, e2e thật 17+1 / 18; AUTH/RBAC/SEC/PUB; ma trận 79 route × 7 actor; rà bảo mật 2 + 1 lỗi | R5 |
| G-14 | §What the Acceptance Does Not Cover: không nhắc tài khoản; "Public deployment … outside the required scope" | Chưa triển khai; chưa đo trên ARM; chưa kiểm tay trình đọc màn hình các màn tài khoản; CLI chưa đăng nhập được | R5 |
| G-15 | Introduction §Scope: "Public deployment and accounts are outside the current acceptance scope" | Có profile `public` đã kiểm thử, chưa triển khai | R8 |
| G-16 | Conclusion §Future Work: "accounts and public deployment"; "choosing the model in the interface, showing the spread between the three seeds, … protein-level footprint view"; "manual keyboard and screen-reader pass" | Tài khoản xong; ba tính năng phần mềm kia đã có (v0.3); kiểm tay bàn phím mới phần máy, trình đọc màn hình chưa | R8 |
| G-17 | Abstract/Tóm tắt nêu ứng dụng local; không nhắc tài khoản | Đóng góp phần mềm thêm tài khoản/phân quyền/cấu hình công khai đã kiểm thử | R8 |
| G-18 | Phụ lục A: "Public hosting, VPS, domain and TLS deployment are outside the …" | Cấu hình công khai có (chưa triển khai); màn đăng nhập/đăng ký/khách/thành viên/quản trị | R7 |

### Câu cần sửa (R3/R8), trích nguyên vị trí

- `chapters/01-problem-description.tex`: §First-release scope (hai đoạn), UC-10 *Expected outcome*, §Security
  Requirements, §Implementation Constraints ("public deployment is not a deliverable").
- `chapters/03-solution-design.tex`: §From Research Model to Served Model ("default of the delivered
  configuration"), §Product Context ("no accounts, no roles and no sharing"), §Functional Overview ("thirteen
  screens", "public hosting and public sharing are excluded"), chú thích Hình use case ("deliberately shows no roles
  or permissions"), §Local Execution View ("keeps the ridge model as default").
- `chapters/04-testing-evaluation.tex`: §Software Acceptance (tiêu đề và số), §What the Acceptance Does Not Cover
  ("Making it the default on one installation is a local configuration, not a serving decision"; "Public deployment,
  Internet availability and hosted performance remain outside the required scope").
- `chapters/sections/transfer-refit.tex`: "calibrated ridge remains the default of the delivered configuration".
- `chapters/introduction.tex`: §Scope ("Public deployment and accounts are outside the current acceptance scope"),
  §Contributions ("keeps the calibrated ridge as the delivered default").
- `chapters/conclusion.tex`: §Program ("The delivered default is therefore the calibrated ridge"), §Future Work
  ("accounts and public deployment", ba tính năng phần mềm đã làm).
- `appendices/a-installation-user-guide.tex`: "Public hosting, VPS, domain and TLS deployment are outside the …".

## Kết quả — R1…R9

Bản dựng cuối: **198 trang** cả một mặt lẫn hai mặt (trước: 171), **46 hình** (+5: triển khai hai cấu hình, luồng
kiểm quyền một request, vòng đời tài khoản, và hai hình ảnh màn tài khoản ở Phụ lục A), **73 bảng** (+9: tám đặc tả
UC-11…19 — UC-16/17 chung một bảng — và bảng mô hình quyền).

| Bước | Đã làm | Tệp chính |
| --- | --- | --- |
| R1 (6.3) | Chạy `dump_app_schema.py` (33 bảng, 12 migration, ORM khớp migration); generator thêm nhóm **Acc.** (8 bảng `0012`), các bảng `0006/0007/0009/0010`; hợp đồng đóng băng mới `contract-at-freeze.json` (64 path / 78 thao tác, sha256 `1f681cff…b433` của `system/openapi.yaml`), giữ `contract-at-acceptance.json` cho số bản đầu. CDM vẽ lại có panel tài khoản riêng (Project/Job lặp nét đứt); LDM thêm 5 nhóm; văn PDM đếm bảng theo migration qua macro. Cột khoá chính của bảng PDM đổi sang `p{4.3cm}` để hết tràn lề | `assets/ch4/build_app_assets.py`, `assets/figures/app-cdm.tex`, Ch.3 §Data Design |
| R2 (6.2, 6.8) | Hình kiến trúc: lớp *access rules* trước router, worker nhiều bản (heartbeat, ưu tiên), score cache, router accounts/admin. Hình mới `app-deployment.tex`: (a) local loopback, (b) public: Caddy (TLS, chỉ 80/443, chặn route quản trị) → nginx → API chế độ accounts → PostgreSQL; admin qua SSH tunnel tới cổng loopback; SMTP ra ngoài; sao lưu mã hoá (bước mã hoá chưa chạy). §Local Execution View → **Deployment View** (giữ nhãn `sec:local-execution`), thêm đoạn chọn máy và số đo mô phỏng 2 nhân/12 GB trên x86 (nói rõ chưa đo ARM). Sửa mọi câu "ridge là mặc định của cấu hình giao" theo Q-2 | `app-architecture.tex`, `app-deployment.tex`, Ch.3 §Deployment View, `transfer-refit.tex`, `rq5-generalisation.tex` |
| R3 (6.1, 6.4, P-8) | Use case tổng thể vẽ lại: ba actor, bốn nhóm, UC-01…19. Ch.1: mục *Scope of the application* (hai cấu hình), đặc tả UC-11…19, mục *Access Model of the Public Configuration* + bảng (404 cho truy cập chéo như id không tồn tại); NFR bảo mật/thông tin/khả dụng (song ngữ), ràng buộc (bản local là chuẩn; bản công khai không là sản phẩm bàn giao triển khai) | `app-usecases.tex`, `01-problem-description.tex` |
| R4 (6.9) | Mục mới **Accounts, Roles and Access Control** (`sec:app-access`): luồng request, vòng đời tài khoản, tám quy tắc bảo vệ (mỗi điều một gạch đầu dòng), hai giới hạn thiết kế (CLI chưa đăng nhập; dung lượng tính bằng duyệt thư mục). Hai hình `app-access-control.tex`, `app-account-states.tex` ghi tệp nguồn trong comment | Ch.3 Part B |
| R5 (6.5, 6.10) | Generator đọc `acceptance-system-2026-11-30b.json` (cổng cuối), `-30.json` (rà bảo mật), `deploy-sizing-oracle-a1.json`, `public-profile-local-2026-11-30.json`; từ chối dựng nếu bản ghi không còn `development_not_gate_closure`, không còn "not deployed", head migration lệch, hay một kiểm tra profile công khai đổi kết quả. Bảng test mới (hai chế độ × hai CSDL, Vitest, Playwright mock, e2e thật hai cấu hình; coverage/parity của bản đầu tách nhóm). §Software Acceptance (bỏ "of the First Release"), mục mới **Security and Access Testing** (`sec:app-security-tests`), *What the Acceptance Does Not Cover* viết lại | `04-testing-evaluation.tex`, `tab-app-tests.tex` |
| R6 (6.6) | Bảng chức năng thêm 18 dòng (nhóm A/B/C bổ sung, nhóm D *Operation, interface and accounts*). **Chưa** đào sâu phân tán seed / footprint cấp protein thành mục riêng (trang đã tăng 27) — hỏi Trọng | Ch.3 `tab:app-functions` |
| R7 (6.7) | Ba ảnh mới chụp từ giao diện ở chế độ accounts với **mock tích hợp** (không có số liệu khoa học, không đụng CSDL): trang khách, đăng ký (tóm tắt quyền riêng tư trước form), panel thành viên. Ảnh quản trị người dùng **không** dùng: mock chỉ cho tài khoản thường (trang báo thiếu quyền). Phụ lục A thêm bước 8 và mục *Public Configuration* (khái niệm, không dán quy trình triển khai); chặn float ở ranh giới User Guide | `assets/screenshots/14…16-*.png`, `appendices/a-…tex` |
| R8 (6.11) | Introduction (mục tiêu 5, phạm vi, đóng góp), Conclusion (§Program, §Future Work: bỏ "accounts", giữ triển khai thật + đo trên phần cứng đích, thêm đăng nhập cho CLI, kiểm tay trình đọc màn hình), Abstract và Tóm tắt (mỗi bản đúng một trang) | `introduction.tex`, `conclusion.tex`, `frontmatter/abstract*.tex` |

### Khoảng cách R0 — đã đóng / chưa đóng

Đóng: G-1…G-17 (trừ phần ảnh của G-18). **Chưa đóng:**

- **Ảnh màn có số liệu khoa học** (kết quả, model card có mục DOME, footprint cấp protein, báo cáo HTML) chưa chụp lại
  trên backend thật: stack `degron-footprint` của Trọng **đang chạy** (khởi động 30/11 02:58 UTC, LoRA-D mặc định) nên
  không chép volume khi CSDL đang mở; dùng stack thật để chụp sẽ ghi `usage_daily`. Ảnh cũ (bản đầu) giữ nguyên, chú
  thích không đổi nghĩa.
- **Ảnh quản trị người dùng**: cần stack profile công khai chạy local với tài khoản admin.
- **Đào sâu R6** (phân tán seed, footprint cấp protein) theo khuôn mục đích → luồng → quy tắc → bằng chứng → ảnh.

### Kiểm tra

| Kiểm | Kết quả |
| --- | --- |
| `make -C report all` | exit 0 (một mặt, hai mặt) |
| `make -C report check` | PASS (smoke 9 trang; float 46 hình / 73 bảng cả hai bản) |
| `check_float_references.py` | PASS cả hai bản |
| `check_layout.py` | **0 chặn**, 32 cảnh báo khoảng trống (16 trang × 2 bản) |
| `check_submission_text.py --pdf` | **0 chặn**, 49 cảnh báo, 93 ngoại lệ đã duyệt; thêm **một** ngoại lệ: tên trạng thái `pending` trong sơ đồ vòng đời tài khoản (khớp ràng buộc CSDL) |
| Abstract / Tóm tắt | mỗi bản đúng một trang (tr. 7 / tr. 9 PDF) |

Cảnh báo khoảng trống mới so với 22/11d và lý do giữ: tr. 80 (chặn float trước bảng dài `tab:app-functions` — nếu
không, longtable in đầu "continued" phía trên chú thích); tr. 106, 161 (cuối chương); tr. 173, 179 (chặn float ở
ranh giới User Guide / trang float ảnh tài khoản); tr. 182 (cuối Phụ lục A). Các trang 5–25, 64, 166, 169 có từ trước.

Hai chỗ dùng `\FloatBarrier` có chủ đích, có comment trong nguồn: trước longtable chức năng ở Ch.3B và trước
§Reproducing the Research Results ở Phụ lục A.

### Macro số liệu

Chỉ `assets/ch4/app-numbers.tex` và ba bảng ứng dụng đổi; mọi tệp số liệu nghiên cứu khác không đổi. Trong 51 macro
ứng dụng cũ: **46 giữ nguyên**, **5 cập nhật có chủ đích** (`AppTables` 19→33, `AppMigrations` 4→12, `AppPaths` 27→64,
`AppOperations` 37→78, `AppOpsNew` 24→65 — theo hệ thống đóng băng), **35 macro mới** (cổng cuối, bảo mật, sizing,
đếm bảng theo migration, số path/thao tác bản đầu). Không macro nào chứa chữ số trong tên.

### Hash PDF

- Một mặt `build/content/content.pdf`: `aad22a563fa54b07b54dfb23cfc1714580a84f9b02352fa8c3cdc8d63b950a6e`
- Hai mặt `build/content-twoside/content.pdf`: `6d16c9ef39629fba0445d8e5a5fb0eb77efde848a54e69484ec959072ed7ae51`

### Không làm / không đụng

`system/`, `presentation/`, `reportTemplate/` không sửa; không khởi động, dừng hay đọc ghi stack `degron-footprint`
(chỉ đọc `/healthz`). Vite mock tạm ở cổng 5181 đã tắt. Không commit. Build không phải nghiệm thu nghiên cứu;
`scientific_status` giữ `development_not_gate_closure`.

## Bổ sung 30/11/2026c — chụp lại ảnh có số liệu trên bản sao CSDL (Trọng duyệt "Yes, use pg_dump")

**Cách làm (không đụng stack thật):** `pg_dump -Fc` chỉ đọc từ container CSDL đang chạy của `degron-footprint`
(revision **0012**, 944 MB, 106 dự án; bản dump 89 MB trong scratchpad) → `pg_restore` vào project riêng
`degron-shots`; volume `models`/`workspace` chép qua mount chỉ đọc; API/worker/web dùng image có sẵn
(`--no-build`), cổng `127.0.0.1:8090`, LoRA-D mặc định như cài đặt của tác giả. Chụp bằng Playwright, rồi
`docker compose -p degron-shots down -v`, xoá hai volume chép tay và bản dump. Dữ liệu tạo trên bản sao (một dự án,
một job BAX) đã mất cùng bản sao.

**Ghi nhận:** CSDL thật đã ở `0012` trước lượt này (container API tự nâng khi stack được khởi động lại sáng 30/11);
container `api`/`worker` của `degron-footprint` được **tạo lại lúc 04:03 UTC** sau khi `system/app/docker-compose.yml`
đổi lúc 04:02:55 UTC — không do lượt này (mọi lệnh compose ở đây đều `-p degron-shots`, không ghi tệp đó).

| Ảnh | Nội dung (bản sao, LoRA-D phục vụ) | Dùng ở |
| --- | --- | --- |
| `05-result-matrix.png` (thay) | A6NMZ7 tile 28: miền, cảnh báo tile huấn luyện, nhãn bằng chứng trước ma trận, chọn model, chế độ seed spread | Hình 3.12 |
| `06-job-progress.png` (thay) | Job cả protein BAX (Q07812): 5 thành công, 3 bị cổng miền từ chối → *partial* | Hình 3.14 |
| `12-model.png` (thay) | Model card LoRA-D, phần đầu và tóm tắt DOME | Hình 3.18 |
| `05c-seed-spread.png`, `06b-protein-footprint.png` (mới) | Phân tán seed của tile trên; footprint dọc BAX theo làn, không lấy trung bình phần chồng | Hình A.3 mới (`fig:guide-spread`) |

Chú thích ghi nguồn dữ liệu ("copy of the author's data with the adapted model serving"), không ghi ngày. Ảnh cũ còn
trong git.

**Bản dựng sau bổ sung:** **200 trang** cả hai bản, **47 hình**, 73 bảng. `make all` exit 0; `make check` PASS; float
PASS; layout **0 chặn**, 36 cảnh báo (thêm tr. 106–107 cuối Ch.3 và tr. 178 trang float ảnh Phụ lục A); RS-1 `--pdf`
**0 chặn**. Abstract/Tóm tắt vẫn mỗi bản một trang.

- Một mặt: `7cada45dfc975875f2b3817fe14ffb517e1af508db5c325821eb6d9e2ad08001`
- Hai mặt: `90474afa0d4d4dbbd4931edaa7b2f09a222738af7e66eeb13512ba76a8236297`

Còn mở: ảnh quản trị người dùng (cần profile công khai chạy local với tài khoản admin); đào sâu 6.6 (phân tán seed,
footprint cấp protein) thành mục riêng — hiện có dòng bảng chức năng và Hình A.3.
