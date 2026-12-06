# Bàn giao khối D — tài khoản, phân quyền, bản demo công khai — 30/11/2026

**Cập nhật 30/11/2026: Trọng tạm hoãn D11.** Mục 1 dòng 6–8 chờ tới khi tiếp tục; luận văn chỉ được mô tả khối D là "đã cài đặt và kiểm thử, chưa triển khai công khai".

Theo [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) §13–§14. Khối D đã làm xong **D0–D10 và phần hệ thống của
D12**; **D11 cần Trọng** (tạo tài khoản đám mây, tên miền, SMTP, triển khai) theo R-12. Trọng uỷ quyền ngày 30/11
"tự chạy tiếp, dùng phương án đề xuất"; mọi chỗ chọn thay được ghi lại bên dưới để duyệt. **Không commit.**

## 1. Trọng cần làm hoặc duyệt

| # | Việc | Ở đâu |
| --- | --- | --- |
| 1 | Đọc và ký biên bản phục vụ profile `public` (npz mặc định, LoRA-D tắt) | [app/serving-decision-2026-11-30-public.md](app/serving-decision-2026-11-30-public.md) |
| 2 | Duyệt lựa chọn nơi chạy (Oracle Always Free A1 2 OCPU/12 GB; dự phòng AWS Free plan t3.small 6 tháng) | [deploy-options-2026-11-30.md](deploy-options-2026-11-30.md) |
| 3 | Duyệt 23 câu giới hạn/cam kết dữ liệu tiếng Việt mới (mục A…) | [app/i18n-review-2026-11-29.md](app/i18n-review-2026-11-29.md) |
| 4 | Duyệt các quyết định Claude chọn theo đề xuất trong lúc làm: bỏ profile `vps`; admin được miễn quét 30 ngày; link xác minh mang mật khẩu của chính lần đăng ký (sửa lỗi bảo mật); `/v1/auth/me` không tính vào bucket giới hạn; `/v1/demo` mặc định rỗng | DEVIATIONS §34–§39 |
| 5 | ~~Nâng bản local~~ — **đã làm 30/11**: sao lưu `backup-20261130T030147Z`, build lại cả `backend:1` và `web`, CSDL thật lên `0012`, e2e thật 17 pass + 1 skip | plan-system §10 |
| 6 | **D11:** tạo tài khoản Oracle, budget alarm (ảnh chụp), máy A1, DNS, SMTP; làm theo DEPLOY.md §1–§9; gửi lại kết quả các lệnh ở §8; tạo một tài khoản thử cho e2e (gửi mật khẩu qua biến môi trường, không vào repo) | [DEPLOY.md](DEPLOY.md) |
| 7 | Cài `age`, tạo khoá sao lưu trên laptop, bật timer sao lưu, **thử khôi phục trên máy khác** | DEPLOY.md §9 |
| 8 | Chọn 3–5 tile mẫu cho Khách (`DF_DEMO_TILES`) | DEPLOY.md §5 |
| 9 | (Tuỳ chọn) quyết định có cần đăng nhập cho CLI/client Python ở bản công khai không — hiện chưa có | DEVIATIONS §36 |
| 10 | GVHD: đã ghi nhận D-S1 (theo Trọng); chưa ghi nhận biên bản phục vụ `public` | — |

Sau khi Trọng gửi kết quả D11, Claude chạy e2e thật qua HTTPS, ma trận RBAC từ ngoài, đo latency thật trên ARM và lập
`app/acceptance-deploy-<ngày>.md`. **Trước biên bản đó, không ghi "đã triển khai" ở đâu cả.**

## 2. Thay đổi cần đưa vào luận văn (plan-report P-8, 6.1, 6.3, 6.4, 6.5) — chưa sửa `report/`

- **Ch.1 (yêu cầu):** sơ đồ use case tổng thể có ba actor Khách / Nhà nghiên cứu (vai trò Chủ/Biên tập/Xem trong dự án)
  / Quản trị viên, UC-14…19; bảng "Access model" của SRS §3; FR-71…89, NFR-25/26; CON-8 và §1.3 sau D-S1 (bản local
  vẫn là cấu hình chuẩn, bản công khai là profile riêng).
- **Ch.3 (thiết kế):** kiến trúc triển khai hai profile (local loopback; `public`: Caddy TLS → nginx → API/worker →
  PostgreSQL, admin qua SSH tunnel); lớp kiểm quyền một bảng quy tắc + truy vấn lọc theo thành viên trong CSDL;
  PDM thêm `app_user`, `user_session`, `email_token`, `email_outbox`, `audit_log`, `user_quota`, `app_setting`,
  `project_member`, `project.owner_id`, `analysis_job.submitted_by` (db-design §10j); luồng đăng ký–xác minh–đăng nhập
  và xoá tài khoản (chuyển dự án cho Biên tập lâu nhất).
- **Ch.4B (kiểm thử):** AUTH-01…15, RBAC-01…13, SEC-07, PUB-01; số liệu ở
  [acceptance-system-2026-11-30](app/acceptance-system-2026-11-30.md) và lượt cuối ở plan-system §10; kết quả rà bảo
  mật (2 lỗi sửa + 1 lỗi do e2e bắt); số đo tài nguyên `deploy-sizing-oracle-a1.json` (ghi rõ là mô phỏng x86).
  Kết quả D11 (8.6) chỉ đưa vào khi có biên bản triển khai; nếu không kịp hạn → Future Work (P-7).
- **Phụ lục A:** ảnh màn Đăng nhập (UX-01 `sign-in-*`), trang Khách, quản trị người dùng; hướng dẫn triển khai rút
  gọn từ DEPLOY.md.

## 3. Giới hạn còn mở

- Chưa triển khai; mọi số đo trên ARM, TLS thật, e-mail thật, sao lưu `age` và khôi phục trên máy mới đều chưa kiểm.
- CLI/client Python không đăng nhập được với instance `accounts`.
- Kiểm tay trình đọc màn hình cho các màn tài khoản chưa làm.
- Dung lượng hạn mức tính bằng duyệt thư mục mỗi lần kiểm (đủ cho vài chục người).

## 4. Cập nhật 02/12/2026 — CSDL thật lên `0013`

`[ĐO]` Sao lưu `backup-20261201T160600Z` (schema `0012`), build lại backend từ `40f28bc`, CSDL thật lên **`0013`** (106 dự án, 432 phân tích, 2 tài khoản giữ nguyên), stack chạy ở chế độ `accounts`; e2e thật ở chế độ local 17 pass + 1 skip. 3 dự án do e2e tạo đã được gán cho `admin@localhost` theo yêu cầu của Trọng (0/109 dự án không chủ).

## 5. Cập nhật 02/12/2026 — chế độ chuẩn của stack local là `accounts`

Trọng chốt ngày 02/12 (trả lời trực tiếp trong phiên khối D): chỉ đổi **stack Docker local**, không đổi mặc định trong
code; e2e thật dùng tài khoản riêng; sửa dòng khối D trong CLAUDE.md.

- `make docker-up` (và bí danh `docker-up-accounts`) khởi động ở `DF_AUTH_MODE=accounts`; `docker-compose.yml` có
  `${DF_AUTH_MODE:-accounts}`. Chế độ một người dùng không đăng nhập (CON-8) vẫn bật được bằng `make docker-up-local`.
  `Settings.auth_mode`, pytest (`DF_AUTH_MODE` không đặt), `make docker-test` và host dev vẫn `local`.
- E2E thật (`make docker-e2e`): `e2e/real-auth.ts` đăng nhập một lần bằng `E2E_EMAIL`/`E2E_PASSWORD` (lấy từ môi trường
  hoặc `~/.config/degron-footprint/e2e.env`, quyền 600, **ngoài repo**); tài khoản `e2e@localhost` (vai trò admin) tạo
  ngày 02/12 sau sao lưu `backup-20261201T163038Z`. Dự án e2e tạo ra thuộc tài khoản này. Ca "share link" bỏ qua ở
  accounts vì `/v1/runs` tắt.
- Lệch thiết kế: DEVIATIONS §42. Kết quả đo (plan-system §10, 02/12): `[ĐO]` 02/12: host pytest `DF_AUTH_MODE=local` **585 pass / 3 skip**, `accounts` **565 pass / 23 skip**, 0 fail; `test_deploy_config.py` 10/10 (thêm test mặc định stack); `tsc`/ESLint sạch. Vitest toàn bộ khi máy bị tải nặng bởi tiến trình khác (load ~70): 14–16 ca **hết thời gian chờ**; chạy lại riêng 6 tệp có ca hỏng: **77/77 pass** (thay đổi không đụng `src/` hay `tests/`). E2E thật trên stack Docker ở **accounts** (đăng nhập `e2e@localhost`, LoRA-D mặc định): lượt 1 bị gián đoạn vì stack bị dừng từ bên ngoài lúc ~16:48Z (9 pass, không phải lỗi chức năng); lượt 2 **16 pass + 2 skip** (share link: `/v1/runs` tắt ở accounts; NF-06: mặc định LoRA-D), 4,8 phút. Sau lượt chạy: 109 dự án thuộc `admin@localhost`, 4 thuộc `e2e@localhost` (MSEL-04, RPT, CMP và "E2E real 1796143558104" còn lại từ lượt 1 bị gián đoạn), 0 không chủ; schema `0013`.

### Câu trong `report/` bị ảnh hưởng — **chưa sửa** (một agent khác đang sửa `report/`)

Dòng là ảnh chụp ngày 02/12, có thể đã dịch. Ý chung cần sửa: "cấu hình local chuẩn không đăng nhập" → stack local
chuẩn chạy ở chế độ accounts từ 02/12, chế độ không đăng nhập là tuỳ chọn cho test/dev; kết quả nghiên cứu và phần
lớn số đo kiểm thử trước 02/12 vẫn được tạo ở chế độ local (giữ nguyên, đúng lịch sử).

| Tệp:dòng | Câu hiện tại (rút gọn) | Vì sao |
| --- | --- | --- |
| `chapters/introduction.tex:199` | "The standard software configuration is one local application operated without sign-in." | Stack chuẩn nay đăng nhập |
| `chapters/conclusion.tex:65` | "The local configuration runs without sign-in …" | Như trên |
| `chapters/03-solution-design.tex:132–136` | "In the standard local configuration … single trusted operator, with no accounts, no roles and no sharing" | Bản local chuẩn nay có tài khoản/vai trò/chia sẻ |
| `chapters/03-solution-design.tex:786` | "The local configuration is the standard one, and every result of this thesis was produced in it." | Vế sau vẫn đúng (kết quả trước 02/12); vế "standard" cần nói rõ chế độ |
| `chapters/03-solution-design.tex:790–792` (chú thích Figure `fig:app-deployment`) | "(a) The standard local configuration … asks for no sign-in." | Như trên |
| `assets/figures/app-deployment.tex:26, 35` | Hộp "API, local mode: no sign-in, implicit operator" | Hình (a) nên ghi accounts mode, loopback; local mode là tuỳ chọn |
| `chapters/01-problem-description.tex:393–396` (CON-8/§1.3) | "The local loopback configuration is the standard one, requires no sign-in …" | Đảo ngược quyết định R-11 |
| `chapters/04-testing-evaluation.tex:523` | "… the real-backend browser suite has not been run in the accounts mode." | Nay đã chạy (số đo ở plan-system §10, 02/12) |
| `appendices/a-installation-user-guide.tex:24–25` | "The local configuration below is the standard one: every listener binds to the loopback address and nobody signs in." | Hướng dẫn cài phải thêm tạo admin, `make docker-up-local` |
| `chapters/01-problem-description.tex:357` | "In the local configuration, bind application services to loopback …" | Vẫn đúng (loopback không đổi); chỉ kiểm lại câu đi kèm |

## 6. Kiểm tay và rà bảo mật 05/12/2026 (phiên hệ thống, giao từ master)

Chi tiết: [app/manual-checks-2026-12-05.md](app/manual-checks-2026-12-05.md); hồ sơ số 02/12: [app/acceptance-system-2026-12-02.md](app/acceptance-system-2026-12-02.md). Không commit; không đổi code ứng dụng, migration, CSDL thật.

- **Stack:** chạy lại ở `accounts` sau ~40 giờ dừng; model mặc định nạp đúng (api và worker), schema `0013`, 113 dự án đều có chủ.
- **A11y (chưa dùng trình đọc màn hình thật):** axe 0 vi phạm; cần sửa A-1 (nút trong bảng Accounts trùng tên) và A-2 (mất focus sau Escape ở hộp thoại Limits).
- **Hiệu năng danh sách dự án:** không cần chỉ mục ở quy mô dự kiến; nên gộp câu đếm theo trang (đổi mã). Migration 0014 `(owner_id, lower(name), project_id)` chỉ đề xuất — **cần Trọng duyệt trước khi tạo**.
- **3D AlphaFold:** P04040 và O15050 đạt cả 20 kiểm; chưa thử ca chỉ có fragment.
- **Bảo mật:** rà thủ công (kỹ năng `security-review` không còn trong danh mục phiên), không có lỗi cao; F1 đã sửa tối thiểu (`e2e/real-auth.ts`, chưa commit), F2/F3 chờ quyết định.
- **Việc cần Trọng:** duyệt W-6 (ghi công nguồn dạng ngắn), duyệt/không duyệt 0014, chọn sửa A-1/A-2, commit `real-auth.ts` nếu đồng ý F1.
- **Cập nhật 06/12:** W-6 **đã duyệt** (05/12); migration 0014 **không tạo**; A-1, A-2 đã sửa (commit `9003cf2`) và câu đếm trang dự án đã gộp (77 → 5 câu/trang, 108 → 12 ms ở 113 dự án). pytest tuần tự `local` 587/3 skip, `accounts` 567/23 skip. A-3, A-4, A-5 (P3) để nguyên. A-1/A-2 đã kiểm lại trong trình duyệt thật ngày 06/12 (stack `accounts`, `web` build từ HEAD sạch): axe 0 vi phạm ở hai theme, 12/12 kiểm đạt.
- **Cập nhật 06/12 (navbar mới):** Trọng sửa thanh điều hướng; đã kiểm và sửa các lỗi lộ ra (DEVIATIONS §44): Vitest 332/332, Playwright mock 48/48, stack thật axe 0 vi phạm ở 1440 và 360 px. Việc còn lại: 8 chỗ `ui-table__scroll` chưa có `TableScroll` (chưa đo ở 360 px), chuỗi dài trong thẻ khác có thể gây cuộn ngang.
- **Cập nhật cuối phiên 06/12:** quét 360 px 14 trang thật sạch sau khi sửa trang so sánh model; Vitest 332/332, Playwright mock 50/50. Không còn mục mở riêng của lượt kiểm giao diện. Khi chạy Vitest toàn bộ nên đợi máy rảnh hoặc dùng `--maxWorkers=4` (các phiên khác build LaTeX làm tải máy tăng vọt, gây hết giờ).
