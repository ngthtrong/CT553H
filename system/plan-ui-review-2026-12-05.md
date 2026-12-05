# Kế hoạch kiểm tra và chỉnh sửa giao diện — 05/12/2026

Lập theo yêu cầu của Trọng. Đối tượng: giao diện `system/app/frontend/` (React, Workspace UI v2, `src/styles/tokens.css`),
chạy trên stack Docker thật ở **accounts**, song ngữ Anh–Việt. **Chỉ lập kế hoạch**; chưa sửa mã. Không commit/push khi
Trọng chưa yêu cầu. Không đổi `scientific_status`, thang màu khoa học, hay model phục vụ.

## 1. Bối cảnh — những lượt rà/sửa đã có (không làm lại)

| Lượt | Kết quả còn hiệu lực |
| --- | --- |
| 22/11 (nhóm 7, `docs/ui-review-2026-11-22/`) | rà V-1…V-5 xong, 40 ảnh "trước" + axe + 68 ảnh vòng 2; 7.5 chạy một phần |
| 29/11 (`plan-ui-blockB-C-2026-11-29.md`, `docs/ui-review-2026-11-29/`) | giảm chữ trang kết quả, `/model` bớt lộ tệp, chi tiết ô, cuộn/chọn/focus từ Ranking/Top 10/Pin |
| 30/11 | ô chi tiết 224 → 392 px, trang kết quả thấp hơn ≈30 %, thẻ Evaluation gọn; ghi công ClinVar/UniProt một dòng |
| 05/12 (`manual-checks-2026-12-05.md`) | axe **0 vi phạm / 15 lượt** ở màn tài khoản + quản trị; 3D AlphaFold 20/20; hiệu năng danh sách dự án |

**Việc đang dở** (session hệ thống `8bc6e6a4`, chưa commit, đang chờ Trọng trả lời một yêu cầu trong session đó):
A-1 (nút trùng tên ở bảng Accounts), A-2 (focus sau Escape ở hộp thoại Limits), gộp câu đếm trang dự án. Kế hoạch này
**bắt đầu sau khi** ba việc đó xong và được commit (P0), để khỏi chồng thay đổi.

Quyết định đã chốt liên quan: W-6 duyệt dạng ghi công ngắn một dòng (05/12); không migration 0014; D11 hoãn.

## 2. Phạm vi và ràng buộc

**Màn:** New analysis, Tile picker, Result (tile huấn luyện/ngoài miền/ghim/Top 10/Ranking), Protein footprint + job
(partial), Import/Compare, Projects và Project, Model card + Evaluation, Sign-in/Register/Forgot/Verify, Account, Admin
(Accounts/Quotas/Audit), Privacy/Terms, Guest demo, Styleguide (loại khỏi i18n).
**Trục kiểm:** 1440/768/390/360 px × sáng/tối × EN/VI × trạng thái (loading, rỗng, lỗi, partial, dữ liệu dài).
**Bất biến (R-1, R-2, W-6, FR-05):** nhãn giới hạn/miền đứng **trước** con số trong DOM; không đổi thang màu khoa học;
luôn ghi biến cố (event) cạnh mọi xác suất; ghi công/disclaimer không bị cắt khỏi export; không thêm thư viện UI.
Contract-first khi đổi API (`openapi.yaml` → `npm run gen:api`). Mỗi lệch thiết kế ghi `DEVIATIONS.md` mục mới.

## 3. Các giai đoạn

### P0 — Đóng việc dở (≈ 0,5 ngày, session hệ thống)
Hoàn tất A-1/A-2 + gộp câu đếm; Vitest các tệp liên quan, `tsc`/ESLint, axe màn admin; master commit theo khối.
**Xong khi:** cây làm việc `system/` sạch, `acceptance` bổ sung một dòng, A-1/A-2 đóng trong `manual-checks`.

### P1 — Kiểm kê và chụp hiện trạng mới (≈ 0,75 ngày)
Playwright + axe trên stack thật (đăng nhập `e2e@localhost`, mật khẩu từ tệp ngoài repo) và trên mock cho trạng thái khó
tạo (lỗi, partial, quá tải). Ma trận: màn × viewport × theme × ngôn ngữ. Việc **chưa từng chụp có hệ thống**: bản **tiếng
Việt** (1 045 chuỗi, chữ dài hơn tiếng Anh → tràn/ngắt dòng), màn **Guest demo**, **Admin** ở 390 px, trạng thái thông
báo sau hành động quản trị (dùng bản sao cô lập, không bấm trên CSDL thật).
**Đầu ra:** `system/app/docs/ui-review-2026-12-05/` (ảnh + `axe.json` + `index.md`), danh sách màn ghi ở đầu.

### P2 — Phê bình và xếp hạng (≈ 0,5 ngày)
Skill `impeccable` / `ui-ux-pro-max` / `design-system` đối chiếu với Workspace UI v2 và tokens. Thang chấm: phân cấp
thị giác, mật độ chữ, typography/khoảng cách, responsive, bàn phím và focus (WCAG 2.4.3, 2.4.7, 2.5.8), tương phản
theme tối, trạng thái rỗng/lỗi, tiếng Việt (tràn, cụm từ khoa học nhạy cảm — các câu mục A của `i18n-review-2026-11-29.md`).
Mỗi phát hiện: màn, mức (P1–P3), ảnh, đề xuất bằng component/token sẵn có.
**Đầu ra:** `system/app/ui-review-2026-12-05.md`; Trọng chọn **tối đa 5–8** mục để sửa.

**Ứng viên đã biết (chưa xếp hạng):**
- 3D: với protein dài, khung ban đầu chứa cả protein, tile chỉ là vệt nhỏ → zoom vào tile (P3 từ 05/12).
- Admin: A-3 (nhãn ô mật khẩu xoá tài khoản), A-4 (liên kết < 24 px trong câu), A-5 (thứ tự DOM chân thanh bên).
- Tiếng Việt: kiểm tràn ở thanh bên, bảng Accounts, thẻ Evaluation, banner miền.
- Tiếng Anh còn sót chuỗi cứng ngoài i18n (quét tự động `tx()`/`useT()`), cụm "public configuration" cần thống nhất.
- Trang dự án nhiều dự án: trạng thái đang tải sau khi gộp câu đếm.
- Chưa kiểm bằng **trình đọc màn hình thật** (NVDA/Orca) — việc của Trọng, xem P5.

### P3 — Sửa (≈ 2 ngày, session hệ thống)
Sửa các mục Trọng chọn ở P2, từng mục một commit-ready: ảnh trước/sau cùng đường dẫn, test mới (`UX-11` trước/sau,
`UX-12` axe không lỗi serious/critical trên các màn trong P1), i18n vi cho mọi chuỗi mới. Không đổi hợp đồng API trừ khi
cần; không đụng `report/`.

### P4 — Kiểm lại và cập nhật chuẩn (≈ 1 ngày)
Vitest toàn bộ **trên máy rảnh** (lần 02/12 bị timeout do tải ~70, chưa có lượt sạch), Playwright mock (axe, 360 px),
cập nhật **có chủ đích** ảnh chuẩn `visual.spec.ts` sau khi xem ảnh diff, `make docker-e2e`/e2e thật ở accounts cho cả hai
model, `tsc`/ESLint/`check:api`. **Đầu ra:** `acceptance-system-2026-12-0x.{md,json}` mới (không ghi đè), DEVIATIONS,
plan-system §10.

### P5 — Việc của Trọng và đồng bộ luận văn (≈ 0,5 ngày, song song)
- Kiểm tay bằng trình đọc màn hình thật (NVDA/Orca) trên luồng đăng nhập → chọn ô → shortlist → admin Accounts; ghi kết quả.
- Duyệt 23 câu giới hạn/cam kết tiếng Việt (handoff §1.3) nếu chưa.
- Nếu sửa giao diện làm đổi hình trong luận văn (Hình 3.12/3.14/3.18, A.1–A.4, ảnh trang quản trị): chụp lại **sau P4**
  rồi giao phiên báo cáo cập nhật; chỉ một phiên được build `report/`.

## 4. Phân công đề xuất

| Giai đoạn | Ai | Mô hình |
| --- | --- | --- |
| P0, P3, P4 | session hệ thống `8bc6e6a4` ("Plan block D tasks", có ngữ cảnh UI) | Sonnet 5.5 medium |
| P1, P2 | cùng session, hoặc agent nền chỉ-đọc cho P2 (phê bình độc lập, không ghi mã) | Sonnet 5.5 medium |
| Commit theo khối | master | — |
| P5 | Trọng; phần ảnh cho luận văn: phiên báo cáo `f6795c31` | — |

## 5. Rủi ro và cách giảm

- Hai phiên cùng sửa `src/` hoặc cùng chạy Docker/Playwright → chồng ảnh chuẩn và cổng: **một phiên** sở hữu `system/app/frontend`
  tại một thời điểm; đo trên bản sao cô lập khi cần dữ liệu lớn.
- Cập nhật ảnh chuẩn hàng loạt che hồi quy → chỉ cập nhật sau khi xem ảnh diff từng màn; ghi danh sách ảnh đổi.
- Sửa giao diện làm mờ giới hạn khoa học → mọi PR/commit giao diện có kiểm DOM-order của nhãn miền/giới hạn (UX-xx hiện có).
- Máy tải nặng làm Vitest timeout → chạy tuần tự, ghi tải máy lúc đo.
- Docker WSL integration mất → Trọng bật lại; kiểm `docker version` trước P1.

## 6. Quyết định cần Trọng trước khi bắt đầu

1. **Độ rộng:** giữ giới hạn 5–8 mục sửa, hay chỉ làm P0–P2 (kiểm kê + phê bình) rồi dừng để chọn sau?
2. **Tiếng Việt:** có đưa rà bản Việt vào P1–P3 (khuyến nghị) hay chỉ giao diện tiếng Anh?
3. **P5:** Trọng tự kiểm bằng trình đọc màn hình thật, hay chấp nhận bản kiểm thay thế bằng axe + bàn phím + cây truy cập?
4. **Luận văn:** có chụp lại ảnh giao diện trong báo cáo sau P4 không (ảnh hưởng thời hạn 15/12).

**Tổng ước lượng:** P0–P4 ≈ 5,25 ngày công của một phiên; P0–P2 ≈ 1,75 ngày. Với hạn 15/12, nên chốt phạm vi trước 08/12.
