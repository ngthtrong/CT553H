# Bàn giao master session CT553H — 05/12/2026

Lưu trước khi hết giới hạn sử dụng (99%). Mục đích: phiên master mới (hoặc Trọng) đọc tệp này là nối tiếp được việc
điều phối. Nguồn sự thật cho từng việc vẫn là `plan-report.md`, `plan-system.md`, `system/handoff-blockD-2026-11-30.md`
và các biên bản trong `report/`, `system/app/`. Tệp này chỉ gom **trạng thái, quyết định của Trọng và việc đang treo**.

Ngày báo cáo luận văn đã chốt: **15/12/2026**. Chưa có tên 3 thành viên hội đồng (Trọng sẽ cập nhật sau; giữ dòng chấm).
`development_not_gate_closure` giữ nguyên; G2 đóng trong phạm vi development (D-4, GVHD chưa ghi nhận); G3 chưa đóng.

## 1. Trạng thái repo (chụp 05/12 lúc lưu)

`main` đã có (chưa push từ `40f28bc` trở đi — Trọng tự push vì git trong WSL không có thông tin đăng nhập GitHub):

| Commit | Nội dung |
| --- | --- |
| `40f28bc` | migration 0013 (thứ tự theo `seq`) — đã lên `origin/main` |
| `82f2aa4` | `make docker-up` chạy accounts; e2e đăng nhập tài khoản thử |
| `e917ec4` | ba phân tích post-hoc 02/12 (hồi quy, footprint, cấu trúc sai số) |
| `6092c1f` | luận văn: sơ đồ use case, phân tích mới, accounts, sửa số liệu, bìa in hoa, trích dẫn |
| `439f313` | biên bản 02/12, phương án số liệu/use case, log plan-report |
| `506f8ab` | skill drawio + cdm-ldm-pdm |
| `c3fa7f1` | "image tmp" (không do master tạo) |
| `a3fcd2b` | hồ sơ nghiệm thu 02/12, kiểm tay 05/12, quyền cookie e2e 0600 |

**Chưa commit** (đang do hai session sửa, xem §3): `report/` (conclusion, question-assessment, acknowledgements,
03/04 chương, `assets/ch4/*` do generator, `build/*.pdf`, `plan-report.md`), `report/assets/figures/ml-pipeline/` (mới),
`report/report-validation-2026-12-05.{md,json}` (mới), và `system/app/frontend/` (AdminUsers.tsx, ui/index.tsx,
i18n/vi/account.json, tests/auth.test.tsx). Còn một số `.claude/skills/*` untracked không phải của master — để nguyên.

**Cảnh báo:** lúc lưu, `report/build/content/content.pdf` bị lỗi cấu trúc (`pdfinfo`: "Couldn't find trailer
dictionary") — lần dựng bị ngắt giữa chừng. Chạy lại `make -C report all` trước khi tin vào bất kỳ PDF nào.

**Stack Docker** `degron-footprint`: 4 container Up/healthy ở chế độ **accounts**, schema 0013, 113 dự án (109 admin +
4 e2e, 0 không chủ). Docker WSL integration đang bật (nếu `docker` báo "could not be found in this WSL 2 distro" thì
Trọng bật lại trong Docker Desktop → Settings → Resources → WSL integration).

## 2. Quyết định của Trọng (đã chốt trong master session, 02–05/12)

- Bìa in hoa tên đề tài (tên đăng ký 29/11 giữ nguyên ở trang cam kết/metadata). Chuẩn trích dẫn: ≤ 6 tác giả liệt kê
  đủ, ≥ 7 thì tác giả đầu + et al. UC-06/UC-19/UC-10 khớp `system/srs.md`. `openright` bỏ qua.
- Sơ đồ use case: tổng thể trong Ch.1 + **4 sơ đồ theo gói** (phương án (b)); đã làm (Hình 1.1–1.5).
- Số liệu: mục 9 giữ nguyên; 10 liệt kê đủ 8 lỗi nghiệm thu ("8 + 3"); 11 sửa chữ 9,48/20,2 ms; 12 chỉ thêm tỉ lệ 0,94/0,52
  bằng macro; 13 chỉ thêm mệnh đề điều kiện (không in "23–27%", không chạy độ nhạy); 14 thêm hai câu thứ tự thời gian
  chọn arm D, **không** thêm L11; 15 Brier 4 chữ số bằng macro; 16 đánh † hai hàng trùng, "88 hàng, 86 đặc tả".
- Lời cảm ơn: chỉ bản tiếng Anh. Hình ML tổng thể: tìm vị trí thích hợp trong luận văn, chỉ dùng nếu đọc được khi in A4.
- Hệ thống: stack Docker local chạy chuẩn ở accounts (`make docker-up`; `docker-up-local` giữ chế độ một người dùng);
  mặc định trong code và test vẫn local; 3 dự án mồ côi đã gán admin; e2e dùng tài khoản riêng `e2e@localhost`
  (mật khẩu ở `~/.config/degron-footprint/e2e.env`, ngoài repo).
- **W-6 duyệt** dạng ghi công ClinVar/UniProt ngắn một dòng. **Không tạo migration 0014**: chỉ gộp câu đếm theo trang
  danh sách dự án. **Sửa A-1/A-2** (accessibility P2 trang quản trị). Commit sửa quyền cookie e2e: đã làm (`a3fcd2b`).
- D11 (triển khai công khai) vẫn **tạm hoãn**; luận văn chỉ ghi "đã cài đặt và kiểm thử, chưa triển khai".

## 3. Session đang mở và việc còn treo

| Session | Trạng thái lúc lưu | Việc đang làm / cần làm |
| --- | --- | --- |
| **CT553H master** (`local_9b2fcbeb…`) | đang chạy | điều phối; tệp này |
| **Kế hoạch chỉnh sửa báo cáo** `local_f6795c31-c2ac-4cea-a0e1-9aab5f19e769` (Sonnet 5.5 medium) | idle, lượt cuối kết thúc `error_during_execution` (15 lượt) | hàng đợi 6 việc master giao 05/12, xem §4; đã tạo `report-validation-2026-12-05.{md,json}`; PDF dựng dở |
| **Plan block D tasks** `local_8bc6e6a4-cebf-47d5-befa-bfda3e90eb33` (Sonnet 5.5 medium) | `needs_input` — chờ Trọng trả lời một yêu cầu trong chính session đó | sửa A-1/A-2, gộp câu đếm, đo lại hiệu năng; xem §5. Trọng mở session để xem nó đang hỏi gì |
| **Sơ đồ quy trình ML** `local_cd2171ea-e402-4fe7-8685-efad36020048` | idle, **xong** | bốn hình đã ở `report/assets/figures/ml-pipeline/`; có thể lưu trữ khi phiên báo cáo đã dùng xong |
| **Độ đo đánh giá regression** `local_fbc44239-…` | idle | việc P3 còn dở đã chuyển cho phiên báo cáo chính (việc 2); lưu trữ được sau khi việc 2 xong |
| **Acknowledgement section examples** `local_d1cea261-…` | idle | việc kiểm render đã chuyển cho phiên báo cáo chính (việc 1); lưu trữ được sau đó |
| **Tải skill CDM LDM PDM trong ReportTemplate** `local_deca3142-…` | idle, mới xuất hiện 05/12 (không do master tạo) | chưa đọc; xem trước khi quyết |
| **Worktree trong .claude (fork)** `local_dfda00e0-…` | idle | lệnh lưu trữ bị auto mode chặn; Trọng chuột phải → Archive thủ công |
| Các session ở `/home/ngthtrong/CV`, `/NCKH-1`, `nckh2` | không thuộc CT553H | bỏ qua |

Đã lưu trữ (có thể mở lại ở danh sách Archived): 17 session cũ trước 23/11, hai session worktree đã merge, và 9 session ngày
05/12 (Đánh giá báo cáo, Kiểm tra chính tả, Thesis revision confirmation, LaTeX khớp ứng dụng, Phạm vi báo cáo và hệ
thống, Block D, 3D AlphaFold, Mục 2.4 plan-system, Worktree trong .claude). Session 0013 và worktree
`frosty-chatterjee-c704a0` đã xoá (nhánh giữ lại, đã merge).

Nhóm sidebar: "CT553H · Điều phối", "· Báo cáo luận văn", "· Hệ thống (app)", "· Repo & công cụ", "nckh2".

## 4. Hàng đợi báo cáo (giao cho session `f6795c31`, tuần tự; kiểm lại cái nào đã xong)

1. Kiểm render lời cảm ơn (chỉ tiếng Anh). 2. P3 còn dở: đoạn Program ở Kết luận (seed spread là cờ yếu chưa hiệu chuẩn),
Bảng 4.26, đối chiếu `ddof` với đường suy luận ứng dụng. 3. Đặt hình ML (overview chỉ nếu đọc được ≥ ~7 pt; trùng
`research-pipeline.tex` thì chọn một; nhãn "6 sorting bins" **chưa đối chiếu bài Zhang 2023 gốc** — trích `data/README.md`).
4. In số e2e accounts vào Bảng 4.28 từ `system/app/acceptance-system-2026-12-02.json` (khoá `e2e_real_accounts_docker_0013.run_2`,
`backend.host_local`, `backend.host_accounts`; số đo lại 05/12 ở `separate_remeasurement_2026-12-05`) qua generator.
5. Ngày 15/12 đã đúng ở `\DefenseDate`; không bịa tên hội đồng; **không đổi `\PostDefence`**. 6. Bước cuối: dựng thử BibTeX,
xử lý `ThanhTrong-Report-Thesis.pdf` (bản sao tay cũ), `make -C report all/check`, `check_float_references.py`,
`check_layout.py`, `check_submission_text.py --pdf`, `snapshot_report_state.py --compare`, biên bản
`report-validation-2026-12-05.md` kèm hash, dòng log `plan-report.md` §12.

**Chưa giao, chờ Trọng quyết:** rút gọn Ch.3B (≈41 trang, mục tiêu 23); lượt biên tập câu dài; Kết luận ba tiểu mục; §4.11
thêm hai tiểu mục; vị trí B.4/A.4; *screen PSI* vs *intrinsic PSI* (Ch.2); mục 6.6 (seed spread/footprint cấp protein);
**`\PostDefence`**: `report/config/metadata.tex:46` đang là `\PostDefencetrue` (đặt theo yêu cầu của Trọng ngày 02/12) nên
bản dựng in trang *Thesis Revision Confirmation* và dòng *Reporting date*, trong khi biên bản 01–02/12 viết cho
`\PostDefencefalse` — cần chốt bản nộp là trước hay sau bảo vệ; thuật ngữ "public configuration" còn sót (Bảng 1.20,
Phụ lục B, §4.14.4, bảng thuật ngữ); ảnh trang quản trị người dùng; mốc arm D ("trước mọi kết quả chuyển giao của các
mô hình đang so", không phải "trước mọi kết quả trên T").

## 5. Hàng đợi hệ thống (session `8bc6e6a4`)

Đã xong và đã commit: B1 (stack accounts healthy, worker nạp LoRA-D, không `MODEL_NOT_FOUND`), B2
(`acceptance-system-2026-12-02`), B3 (axe 0 vi phạm 15 lượt; hiệu năng trang dự án chủ yếu do đếm từng dòng; 3D 20/20), B4
(rà bảo mật thủ công, không lỗi cao; **không phải** `/security-review` thật — skill không có trong session đó).
Đang làm (chưa commit): A-1/A-2, gộp câu đếm trang dự án + đo lại trên bản sao cô lập (`down -v`, xoá dump). Khi nó báo xong:
kiểm `git diff system/`, chạy Vitest các tệp liên quan, rồi **master commit theo khối**.
Chưa làm / chờ Trọng: `/security-review` đúng nghĩa (cần session có skill), Vitest sạch toàn bộ trên máy rảnh, ba điểm P3
accessibility, F2 (`E2E_ENV_FILE` nạp bằng `. file`), F3 (`e2e@localhost` là admin), và các mục handoff §1 (ký biên bản
`public`, nơi chạy Oracle/AWS, 23 câu i18n, DEVIATIONS §34–§39, `DF_DEMO_TILES`, D11).

## 6. Cách làm việc với các session (kinh nghiệm đã gặp)

- Không có công cụ tạo session mới trong master; giao việc bằng `SendMessage` tới session có sẵn (đặt model/effort bằng
  `set_session_model`/`set_session_effort`), hoặc dùng agent nền (Agent tool, `model: sonnet`, `effort`) — agent nền
  không ghi được tệp biên bản `.md` (harness chặn), phải để phiên chính ghi.
- Auto mode của session nhận chặn lệnh commit/archive/ghi CSDL nếu yêu cầu đến từ tin nhắn session khác: Trọng phải duyệt
  trực tiếp trong session đó. Không "lách" bằng cách nhờ session khác làm thay.
- Chỉ **một** phiên được build `report/` tại một thời điểm (`make -C report`, PDF và `build/` bị ghi chung).
- `git push` từ WSL không chạy (không có credential helper); Trọng tự push, hoặc nối Git Credential Manager của Windows.
- Lưu trữ session dùng `archive_session` kèm tham số `session` đúng định dạng hook (`"<tiêu đề>" (auto-generated title), folder …,
  last active YYYY-MM-DD (<id>)`), nếu bị từ chối vì hook sửa input thì gửi lại đúng chuỗi hook báo.
- Không tự commit/push khi chưa được Trọng yêu cầu; commit theo khối, thông điệp tiếng Anh, kết bằng dòng
  `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
