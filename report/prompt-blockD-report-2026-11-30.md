# Prompt cho Sonnet 5.5 — cập nhật luận văn theo hệ thống đóng băng 30/11/2026 (plan-report §6, P-8)

Dán toàn bộ khối dưới vào một phiên mới của Sonnet 5.5, làm việc trong `/home/ngthtrong/CT553H`.

---

Bạn là Sonnet 5.5, cập nhật **luận văn LaTeX** trong `report/` (luận văn CT553H của Nguyễn Thanh Trọng, GVHD TS. Hồ
Quang Thái) cho khớp với ứng dụng đã **đóng băng ngày 30/11/2026**. Ứng dụng không còn thay đổi trong việc này; bạn
**không sửa `system/`** (trừ khi một generator báo lỗi đọc dữ liệu — khi đó dừng và hỏi Trọng).

## 0. Đọc trước, theo thứ tự

1. `CLAUDE.md` — nhất là mục *Quy tắc bố cục và đánh số của `report/`* và các dòng về khối D.
2. `plan-report.md`: phần đầu (tình trạng 30/11), **§0 Q-1…Q-12**, **§6 (6.1–6.11)**, §7b dòng P-8, §9b giai
   đoạn 2–3, §11, §12. Đây là kế hoạch gốc, prompt này chỉ cụ thể hoá nó.
3. `system/handoff-blockD-2026-11-30.md` §2 — danh sách thay đổi luận văn của khối D.
4. Nguồn sự thật về hệ thống (đọc, không trích tên tệp vào văn xuôi):
   `system/srs.md` (v0.3 + D-S1: UC-01…19, FR-01…89, NFR-01…26, CON-1…11, bảng *Access model* cuối §3),
   `system/test-plan.md` (§6.1–6.3, §7), `system/db-design.md` §10b–§10j, `system/ui-design.md` §12.4i–§12.4j,
   `system/api-spec.md` §8b, `system/scope-change-2026-11-29.md`, `system/DEPLOY.md`,
   `system/deploy-options-2026-11-30.md`, `system/app/serving-decision-2026-11-30-public.md`,
   `system/app/DEVIATIONS.md` §18–§39.
5. Số liệu (chỉ đọc qua generator, Q-1): `system/app/acceptance-system-2026-11-30b.json` (cổng cuối),
   `acceptance-system-2026-11-30.json` (D2–D6, rà bảo mật), `acceptance-system-2026-11-29b.json` (giao diện,
   DOME, song ngữ), `system/app/tests/results/deploy-sizing-oracle-a1.json`,
   `system/app/tests/results/public-profile-local-2026-11-30.json`, cùng các biên bản `-2026-11-18…-24` nếu cần.
6. Hiện trạng báo cáo: `report/README.md`, `report/report-validation-2026-11-22d.md`,
   `report/title-sync-validation-2026-11-29.md` (171 trang, 41 hình, 64 bảng), `report/assets/README.md`,
   `report/assets/diagrams/diagram-index.md`, các tệp `report/chapters/*.tex`, `report/appendices/*.tex`,
   `report/assets/figures/*.tex`, `report/assets/ch4/build_app_assets.py`, `dump_app_schema.py`.

## 1. Quy tắc không được vi phạm

- **Không viết "đã triển khai", "deployed", "live", "public instance runs"…** Bản công khai được mô tả là *đã thiết
  kế, cài đặt và kiểm thử trên máy local; chưa triển khai*. Triển khai thật (D11) là **Future Work**. Bản local
  loopback một người vận hành vẫn là **cấu hình chuẩn** của luận văn; chế độ tài khoản là cấu hình riêng.
- Q-1: mọi con số qua macro do generator sinh từ JSON; tên macro không chứa chữ số. Không gõ tay số test, số trang,
  số migration, số route.
- Q-2: giữ `development_not_gate_closure`, giới hạn khoa học, kết quả âm. Model mặc định bản local là LoRA-D theo
  quyết định phục vụ; bản công khai dùng model npz vì **thời gian chạy trên máy nhỏ**, không vì chất lượng — viết
  đúng như vậy, không ngụ ý xếp hạng.
- Q-3/Q-4/Q-5: hình tự vẽ, vector (TikZ dùng `assets/figures/style.tex`, bảng màu chung, chữ ≥ ~8 pt); sơ đồ phần
  mềm phải **khớp code** (`system/app/compose.public.yml`, `deploy/Caddyfile`, `backend/api/access.py`,
  `backend/api/auth.py`, migration `0012`); ghi tệp nguồn trong comment cạnh `tikzpicture`.
- Q-7: float `[htbp]`, `\label` ngay sau `\caption`, dẫn bằng `Figure~\ref`; tên ngắn `\caption[...]` khớp đầu chú
  thích; không dùng `[H]`/`\clearpage` hàng loạt.
- **Q-11: không ghi ngày thực hiện** vào thân luận văn. **Q-12: không dẫn tên tệp, script, hash, mã biên bản (D-S1,
  R-11, FR-…, DEVIATIONS…), "session"** trong văn xuôi; tên endpoint/bảng CSDL chỉ trong bảng thiết kế API/PDM.
  Chạy `report/scripts/check_submission_text.py` để bắt lỗi này.
- Luận văn viết tiếng Anh; Tóm tắt tiếng Việt. Không sửa `presentation/`, `reportTemplate/`. **Không commit/push.**
- Mỗi lần dựng: luôn qua `make -C report …` (không chạy một lượt XeLaTeX trực tiếp).
- Nếu một quyết định ảnh hưởng cấu trúc chương, phạm vi claim hay nội dung khoa học mà kế hoạch chưa nói: **hỏi
  Trọng bằng `AskUserQuestion`** (phương án đề xuất đặt đầu, ghi "(Recommended)"), không tự chọn.

## 2. Việc cần làm — theo thứ tự §9b giai đoạn 2 của plan-report

Dùng `mcp__ccd_turn__update_plan` cho danh sách bước; mỗi bước xong thì dựng lại và xem ảnh render của các trang đã
đổi (`report/scripts/preview_figure.py` cho hình mới, `pdftoppm` cho trang). Kết thúc mỗi bước lớn bằng
`mcp__ccd_turn__wrap_up` chỉ khi cần Trọng quyết; còn lại làm liền một mạch.

**R0 — Kiểm kê khoảng cách (không sửa gì).** Lập bảng: điều luận văn đang nói (bản phát hành đầu: 19 bảng, 4
migration, một actor) ↔ điều hệ thống hiện có (12 migration; tính năng nhóm 1–5/7/10; khối D). Ghi vào biên bản
validation mới ở cuối. Liệt kê mọi câu trong luận văn nói "no accounts", "single operator only", "accounts and
public deployment" ở Future Work… để sửa ở R3/R8.

**R1 — 6.3 dữ liệu.** Chạy `system/app/.venv/bin/python -I report/assets/ch4/dump_app_schema.py` rồi
`build_app_assets.py` (đọc docstring trước). Cập nhật CDM/LDM/PDM và bảng PDM theo migration `0005`…`0012`; nhóm
bảng tài khoản (`app_user`, `user_session`, `email_token`, `email_outbox`, `audit_log`, `user_quota`, `app_setting`,
`project_member`, `project.owner_id`, `analysis_job.submitted_by`) trình bày thành **một nhóm riêng** trong hình CDM
(`assets/figures/app-cdm.tex`) để hình không vỡ; nếu một hình quá dày, tách hai hình như các ERD hiện có.

**R2 — 6.2 + 6.8 kiến trúc và triển khai.** Cập nhật `app-architecture.tex` cho thành phần hiện có (worker nhiều
bản, cache, admin, lớp kiểm quyền). **Hình mới `app-deployment.tex`**: hai profile cạnh nhau — (a) local: trình duyệt
→ nginx 127.0.0.1 → API/worker → PostgreSQL, không đăng nhập; (b) public: Internet → Caddy (TLS, chỉ 80/443, chặn
`/v1/admin*`) → nginx → API/worker (chế độ tài khoản) → PostgreSQL, quản trị viên đi qua SSH tunnel tới cổng
loopback, gửi thư qua SMTP ra ngoài, sao lưu mã hoá. Chú thích ghi rõ cấu hình công khai đã kiểm trên máy local và
**chưa triển khai**. Có thể thêm một đoạn ngắn về lựa chọn nơi chạy và số đo tài nguyên (mô phỏng 2 nhân/12 GB trên
x86, nói rõ chưa đo trên ARM) — số qua macro từ `deploy-sizing-oracle-a1.json`.

**R3 — 6.1 + 6.4 + P-8 yêu cầu.** Sơ đồ use case tổng thể (`app-usecases.tex`) với **ba actor**: Guest, Researcher
(vai trò Owner/Editor/Viewer trong dự án), Administrator; thêm UC-14…19 (đăng ký/đăng nhập, quản lý tài khoản, quản
trị người dùng, hạn mức, chia sẻ dự án, demo cho khách) và các use case v0.3 (chọn/so sánh model, báo cáo và danh sách
ứng viên, vận hành bản local). Ch.1: thêm mục chức năng ngắn cho các use case mới theo khuôn sẵn có; cập nhật NFR bảo
mật, thông tin, ràng buộc (bản local là chuẩn, bản công khai là cấu hình riêng). Thêm **bảng mô hình quyền** (actor ×
tài nguyên, từ SRS §3 *Access model*), nêu nguyên tắc truy cập chéo trả 404 như id không tồn tại.

**R4 — 6.9 thiết kế kiểm quyền và tài khoản (Ch.3B, mục mới "Accounts, Roles and Access Control").** Hai hình mới:
`app-access-control.tex` — một request đi qua: quy tắc của route (công khai / khách / người dùng / vai trò dự án /
quản trị / tắt) → đọc phiên → truy vấn **lọc theo thành viên ngay trong CSDL** → 401 / 403 / 404 / handler; ghi chú
ứng dụng từ chối khởi động nếu có route chưa có quy tắc. `app-account-states.tex` — vòng đời tài khoản: pending →
(xác minh email) → active ⇄ locked; tạm khoá sau 5 lần sai; báo trước ở 25 ngày không hoạt động, xoá ở 30 ngày (dự án
chuyển cho Editor lâu nhất hoặc bị xoá); quản trị viên được miễn. Văn xuôi: mật khẩu băm Argon2id, phiên cookie
HttpOnly/SameSite/Secure, câu trả lời không lộ địa chỉ đã đăng ký, thư chỉ chứa liên kết, quản trị viên chỉ thấy số
đếm, nguồn tham chiếu công khai phải có giấy phép phân phối. Giữ mỗi điều một câu, không thành nhật ký.

**R5 — 6.5 + 6.10 Ch.4B.** Sửa `build_app_assets.py` (hoặc thêm generator) để đọc
`acceptance-system-2026-11-30b.json` cho **bản hiện hành** và giữ số của bản phát hành đầu nếu mục đó vẫn được giữ.
Thêm mục kiểm thử bảo mật: nhóm AUTH/RBAC/SEC/PUB, ma trận route × actor sinh tự động, chạy ở cả hai chế độ và hai
CSDL, e2e trên backend thật; kết quả rà bảo mật (hai lỗi được sửa — chiếm tài khoản bằng đăng ký trước, đọc chéo qua
tham số truy vấn — và một lỗi giới hạn tần suất do e2e thật phát hiện) mô tả **bằng khái niệm**. Cập nhật mục
*What the Acceptance Does Not Cover*: chưa triển khai, chưa đo trên ARM, chưa kiểm tay trình đọc màn hình các màn tài
khoản, CLI chưa đăng nhập được.

**R6 — 6.6 tính năng mới.** Bảng chức năng của Ch.3B thêm một dòng cho mỗi tính năng v0.3 (chọn model, phân tán seed,
footprint cấp protein, so sánh hai model, danh sách ứng viên, báo cáo HTML, nhập MaveDB, UniProt features, cấu trúc
3D, song ngữ, sao lưu/khôi phục, trang quản trị, nhiều worker, gói dự án). Chỉ đào sâu (theo khuôn mục đích → luồng →
quy tắc khoa học → bằng chứng → ảnh) cho **phân tán seed** và **footprint cấp protein** nếu còn chỗ; hỏi Trọng nếu
muốn thêm.

**R7 — 6.7 ảnh.** Ảnh kết quả khoa học phải từ **backend thật trên bản sao dữ liệu** (không chụp mock cho màn có số
liệu). Cách an toàn đã dùng ở khối D: chép volume Docker sang một project tên khác rồi dựng stack ở đó
(`DEVIATIONS` §38/§39 mô tả); **không bao giờ khởi động project `degron-footprint`** — container API của nó tự nâng
CSDL thật lên `0012`. Ảnh mới đề xuất: Đăng ký (phần tóm tắt quyền riêng tư đứng trước form), trang chủ khách, panel
thành viên, quản trị người dùng; chụp lại các màn đã đổi giao diện (kết quả, model card có mục DOME). Các màn tài
khoản có thể chụp từ profile công khai chạy local hoặc từ ảnh chuẩn sẵn có
`system/app/frontend/e2e/visual.spec.ts-snapshots/sign-in-*.png`. Chú thích ghi nguồn dữ liệu, không ghi ngày. Cập
nhật Phụ lục A (hướng dẫn người dùng cho màn tài khoản; một đoạn ngắn về cấu hình công khai, trỏ khái niệm, không
dán cả quy trình triển khai).

**R8 — 6.11 mở đầu, kết luận, tóm tắt.** Đóng góp phần mềm thêm "tài khoản, phân quyền và cấu hình công khai đã kiểm
thử"; Future Work bỏ "accounts", giữ "triển khai công khai thật và đo trên phần cứng đích", thêm "đăng nhập cho giao
diện dòng lệnh". Viết lại Abstract và Tóm tắt nếu đổi đóng góp — **mỗi bản vẫn đúng một trang**.

**R9 — khoá bản dựng.** `make -C report all`, `make -C report check`, `report/scripts/check_float_references.py`,
`report/scripts/check_layout.py`, `report/scripts/check_submission_text.py` (kể cả quét PDF), xem ảnh render cả bản
một mặt và hai mặt ở mọi trang có hình/bảng mới và trang liền trước/sau. Lập biên bản **mới**
`report/report-validation-<ngày>.{md,json}` (số trang/hình/bảng, hash PDF, macro số liệu giữ nguyên, R0 khoảng cách đã
đóng/chưa đóng). Cập nhật `plan-report.md` (§6 trạng thái 6.1–6.11, P-8, M-R3, tóm tắt đầu tệp, §12 nhật ký) và
`report/README.md`. Báo lại Trọng: đã làm gì, hình nào mới/sửa, trang tăng bao nhiêu, cái gì chưa làm, câu hỏi nếu
có. **Không commit.**

## 3. Ngân sách hình đề xuất

| Hình | Loại | Ghi chú |
| --- | --- | --- |
| Use case tổng thể (sửa) | TikZ | 3 actor, nhóm use case theo actor; giữ đọc được ở cỡ trang |
| Kiến trúc (sửa) | TikZ | thêm lớp kiểm quyền, worker nhiều bản |
| **Triển khai hai profile (mới)** | TikZ | local vs public; "configuration tested locally, not deployed" |
| **Luồng kiểm quyền một request (mới)** | TikZ | quy tắc route → phiên → lọc CSDL → kết quả |
| **Vòng đời tài khoản (mới)** | TikZ (state) | pending/active/locked/deleted; 25/30 ngày |
| CDM (sửa, có thể tách) | TikZ | nhóm thực thể tài khoản riêng |
| Ảnh màn hình (2–4 mới) | PNG | đăng ký, khách, thành viên, quản trị người dùng |

Nếu bố cục quá chật, ưu tiên theo thứ tự: triển khai → luồng kiểm quyền → use case → CDM → vòng đời → ảnh.
