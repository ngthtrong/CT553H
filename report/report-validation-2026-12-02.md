# Biên bản đợt sửa báo cáo 02/12/2026

Đợt sửa theo quyết định của Trọng ngày 02/12, giao qua master session CT553H. Biên bản gồm **phần I** (đợt 1: bốn mục C
của [lượt rà P6](report-validation-2026-12-01-p6.md) và migration 0013) và các **phần bổ sung** cho nhóm B–D ở cuối tệp.
Đây là **kiểm hình thức**, không phải nghiệm thu nghiên cứu; `development_not_gate_closure` giữ nguyên. Không sửa
`system/`, `research/`, `data/`, `presentation/`, `reportTemplate/`. Không commit, không push. Dữ liệu máy đọc được của
phần I nằm ở [report-validation-2026-12-02.json](report-validation-2026-12-02.json); tệp `.md` này do phiên chính viết vì
agent đợt 1 bị harness chặn ghi báo cáo `.md`.

## Phần I — Đợt 1 (hai mục Trọng chốt trực tiếp và bốn mục C của P6)

### Mốc so sánh

| Mốc | Số trang | SHA-256 một mặt | SHA-256 hai mặt |
| --- | --- | --- | --- |
| Biên bản P6 (bản ghi) | 189 | `f56af6c8…e1a5` | `ebd2c3dc…22df` |
| Trên đĩa lúc bắt đầu đợt 1 | 190 | `8cb89535…a9e3` | `319ce947…b0c3` |
| Dựng lại từ nguồn `40f28bc` | 190 | `d4e2e45e…b114` | `c86d4a45…244e` |
| **Sau đợt 1 (kiểm lại trên đĩa ở nhóm A)** | **192** | `8bc02716…baba` | `5002e260…aca8` |

Bản 189 trang của P6 **không tái lập được** từ nguồn đã commit; nguyên nhân chưa xác định (không ảnh hưởng nội dung
được kiểm). Hash hai bản sau đợt 1 đã đối chiếu với tệp thật trên đĩa trước khi ghi; khớp với `.json` và với master.

### Các thay đổi

| Mục | Nội dung | Ghi chú |
| --- | --- | --- |
| C-3 (P6) bìa | `\ThesisCoverTitle` in `\MakeUppercase{\ThesisTitle}` trên bìa chính và bìa phụ | Trang cam kết và metadata PDF giữ cách viết đã đăng ký (`\ThesisTitle` không đổi), đúng với `config/metadata.tex` |
| C-17 trích dẫn | Quy tắc IEEE: tối đa 6 tác giả liệt kê đủ, từ 7 trở lên in tác giả đầu + *et al.* (`maxbibnames=6`, `minbibnames=1` trong `template/bibliography.tex`) | Koren 2018 (6 tác giả, Crossref) và Zhang Mendeley v2 (6 người đóng góp) liệt kê đủ; Matreyek 2018 (16) và Ankh (7) rút gọn |
| C-17 mục thiếu trường | [13] Degformer thêm năm 2026 (ngày commit đã ghim `49ee524`, 30/09/2026); [29] scikit-learn thêm vol. 12, no. 85, pp. 2825–2830 (trang JMLR) | Thêm trường, không đổi nội dung trích |
| C-18 tên use case | Chú thích và dòng *Use case name* của 19 UC ở Ch.1 khớp đúng tên trong `system/srs.md` (UC-06, UC-10, UC-19 và 13 tên rút gọn) | `build_app_assets.py` dừng build nếu lệch |
| C-4 sơ đồ tổng thể | Vẽ lại bằng TikZ: 19 use case, 3 actor, 3 gói, 9 quan hệ include/extend lấy từ dòng *Relationships* của bảng đặc tả; chuyển từ Ch.3 sang Ch.1 trước Bảng 1.1 | Nhãn `fig:app-usecases` giữ; Ch.3 dẫn chiếu lại |
| Migration 0013 | Dump lại schema (13 migration; thêm 1 cột ở `import_dataset`, `comparison`, `model_comparison`); `\nAppMigrations` 12 → 13; macro mới `\nAppMigrationsGate` (12) và `\nAppPostGateMigration` (0013) | Generator chỉ nhận migration sau cổng nghiệm thu khi được khai báo; Ch.3 ghi rõ 0013 đến sau lượt nghiệm thu |
| Bố cục Ch.1 | Bỏ một `\needspace` (gây đầu bảng "continued" lạc trước 1.2.18); thêm `\needspace` trước 1.2.12, 1.2.16 và 1.4 | Pagination Ch.1 vẫn dễ vỡ khi Mở đầu hay Ch.1 đổi độ dài |

### Kiểm tra sau đợt 1 (theo `.json`)

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, 0 overfull cả hai bản |
| `make -C report check` | PASS |
| `check_float_references.py` | PASS: 43 hình, 71 bảng |
| `check_layout.py` | 0 chặn, **20** cảnh báo (16 ở bản dựng lại từ nguồn; mới: cuối Ch.1 tr. PDF 52 và trang trước bảng LDM toàn trang tr. PDF 91) |
| `check_submission_text.py --pdf` | 0 chặn, **60** cảnh báo, 93 ngoại lệ |
| Tiêu đề đơn độc / đầu bảng "continued" lạc | 0 / 0 |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 nhãn mất, 0 trích dẫn mất; thêm 2 macro; giá trị đổi: `nAppMigrations` 12 → 13 |

Còn mở từ đợt 1 (theo `.json`): bản dự phòng BibTeX chưa dựng lại sau quy tắc danh sách tác giả; tệp
`report/build/content/ThanhTrong-Report-Thesis.pdf` là bản sao tay cũ, không phải đầu ra dựng.

---

## Phần II — Đợt 2 (nhóm B, C, D theo master session)

Các quyết định của Trọng trong master session ngày 02/12 được thực hiện tuần tự, dựng và kiểm sau từng nhóm lớn. Số
liệu khoa học, kết quả âm, giới hạn bằng chứng và `development_not_gate_closure` giữ nguyên. Sáu câu giới hạn bắt buộc
vẫn còn trong PDF (grep: stratum ổn định nhất 2, "not independent" 13, "post-hoc transfer" 5, "has not been
deployed" 3, "no new wet-lab" 2, "one outer partition" 5).

### Nhóm B — số liệu (theo `numeric-issues-options-2026-12-02.md`)

| Mục | Quyết định | Đã làm | Nguồn của số |
| --- | --- | --- | --- |
| 9 | Giữ nguyên | Không sửa (hai cấu hình khác nhau của cùng mạng; câu làm rõ đã có ở B.3) | — |
| 10 | Liệt kê đủ 8 lỗi; Kết luận "8 + 3"; assert | §4.14.2 liệt kê đúng 8 lỗi của hồ sơ nghiệm thu bản đầu (ba lỗi giao diện, hai phát hiện fuzz, quét ClinVar, race commit của worker trên SQLite, ghi chéo trang) và nói lỗi do property test (ghi nhận sau) không thuộc 8; Kết luận nêu "8 … và thêm 3 của công việc tài khoản"; `build_app_assets.py` dừng nếu danh sách lỗi đổi (đủ 8 chuỗi, mỗi chuỗi đúng một lần) | `\nAppDefects`, `\nAppSecFixedTotal` |
| 11 | Sửa chữ, không tính lại 1938 | §4.14.2: 9,48 ms = gọi API trực tiếp trên host, 20,2 ms = lần đo riêng qua container web-server và API, hai số không gộp; Kết luận bỏ "recorded local host", nói "qua container trên máy phát triển"; §4.7.3 thêm "through the same web-server and API containers" | `\nAppTilePfive`, `\nAppRidgeContainerPfive`, `\nTLat*` |
| 12 | Chỉ thêm tỉ lệ 0,94 / 0,52 | §4.2.4 nêu 0,94 nhóm trên peptide của W và 0,52 của T; macro `\nVthreeGroupRatio` (`build_ch4_assets.py`) và `\nTGroupRatio` (`build_transfer_assets.py`) tính từ số nhóm/peptide sẵn có; **không** làm phân bố kích thước nhóm | `dataset-build.json`, kết quả refit |
| 13 | Chỉ thêm mệnh đề điều kiện | Abstract, Tóm tắt và Kết luận nêu rằng cả hai arm chọn siêu tham số trên dữ liệu validation toàn dải; **không** chạy độ nhạy. Abstract và Tóm tắt vẫn **đúng một trang** (phải rút câu và chữ ở hai trang để vừa; không bỏ ý nào) | — |
| 14 | Hai câu về thứ tự thời gian, không thêm L11 | §3.2 (Final Refit) và §4.7.3 nói arm D được chỉ định khi khoá replay: sau khi biết kết quả OOF trên W kể cả theo stratum, trước mọi kết quả chuyển giao của các mô hình đang so; chọn để khớp ridge toàn dải, không phải vì sai số phát triển thấp hơn (`\nArmDelta`); là lựa chọn thiết kế định trước so với T, có thông tin từ dữ liệu phát triển, không phải tiền đăng ký trên dữ liệu phát triển. Giữ "ten limitations" | `\nArmDelta` |
| 15 | Brier 4 chữ số bằng macro | Bốn số Brier gõ tay ở §4.8 (LoRA − frozen, hai arm, hai khoảng) thay bằng `\nCalLoraBrier{B,D}` và `…CI` do `build_prose_numbers.py` đọc từ kết quả phân tích local; giữ `+0.00002` (Platt − isotonic, thang Brier); bảng `tab-v3-comparisons` (không được `\input` ở đâu) nay sinh 4 chữ số | `local-output-analysis.json` |
| 16 | Giữ 88 hàng, † hai hàng trùng | B.7 đánh † ở `sat-only-D` và `cnn-transfer-scratch-D`, chú thích giải thích; `build_campaign_assets.py` assert hai cặp trùng (MAE trong 1e-6, AUROC+ trong 1e-5), assert không còn cặp trùng nào khác chưa đánh dấu, assert 88 − 2 = 86; §4.2.5 ghi "88 rows (86 distinct specifications)" | `output-review-2026-11-06/results.json` |
| lỗi chữ | — | Tóm tắt không còn "Một nghiên cứu có đối chứng" cho họ chín mô hình (khớp bản Anh); "Held-Source" → "Held-Out Source" ở tiêu đề §4.7.3, chú thích hình và bảng thuật ngữ Ch.2 | — |

### Nhóm C — bốn sơ đồ use case theo gói (phương án (b))

- Ch.1 §1.2 chia thành bốn nhóm: *Predict and Rank* (UC-01, 02, 04, 08, 11), *Evidence and Workspace* (UC-03, 05, 06, 07, 09,
  10, 12), *Accounts and Sharing* (UC-14, 15, 18, 19) và *Operate and Administer* (UC-13, 16, 17). Mỗi nhóm mở bằng một
  đoạn dẫn và một hình (Hình 1.2–1.5), rồi tới các bảng đặc tả của nhóm; 19 tiểu mục UC hạ xuống một cấp
  (`\subsubsection`, đánh số 1.2.g.u). `\FloatBarrier` cuối mỗi nhóm.
- Style dùng chung nằm ở `assets/figures/style.tex` (`ucnode`, `ucforeign`, `ucgrp`, `ucrel`, `ucuse`, macro `\ucstick`;
  tên `\ucactor` đã bị mẫu Khoa dùng cho bảng đặc tả). Quan hệ include/extend vẽ nét đứt xanh, các quan hệ
  *uses/supplies/continues/restricted form of* ghi ở dòng Relationships vẽ nét chấm cam kèm nhãn; use case của gói
  khác vẽ ellipse nét đứt xám; hai dòng chú thích nghiêng thay cho các mũi tên lặp (UC-07 cung cấp bằng chứng cho mọi
  màn kết quả; UC-10 hỗ trợ; UC-03 dùng thêm UC-01 và UC-08).
- Sơ đồ tổng thể (Hình 1.1) vẽ lại với bốn gói (tách *Analysis and evidence* thành hai); chú thích và đoạn dẫn nói
  chi tiết nằm ở bốn hình sau.
- `build_app_assets.py` kiểm nhãn trong cả năm sơ đồ so với tên SRS, mỗi use case đúng một lần là thành viên (ellipse đặc)
  ở sơ đồ tổng thể và đúng một lần ở các sơ đồ gói; build dừng nếu lệch.
- Giá phải trả: **Ch.1 từ 21 lên 24 trang**. Các `\needspace` trước tiêu đề UC (vốn đo sai sau longtable và để lại
  khoảng trống 62–78% trang) đã bỏ; chỉ còn một `\needspace` ở tiêu đề *Try the Demo as a Guest* để tiêu đề không đứng
  một mình.

### Nhóm D — chế độ accounts của stack local

Nguồn sự thật: `system/handoff-blockD-2026-11-30.md` §5, `system/app/DEVIATIONS.md` §42 và `system/app/INSTALL.md`.
Nguyên tắc: stack Docker local chuẩn (`make docker-up`) chạy ở chế độ accounts; mặc định trong mã nguồn, trong pytest,
trong `make docker-test` và ở host dev vẫn là chế độ một người dùng; cấu hình công khai vẫn **chưa triển khai**.

| Vị trí | Sửa |
| --- | --- |
| Mở đầu, mục phạm vi phần mềm | Stack chuẩn khởi động ở chế độ accounts; chế độ một người dùng là mặc định của mã nguồn và mọi bộ test; cấu hình công khai xây trên chế độ accounts |
| Ch.1 §1.2 (đoạn hai cấu hình, đoạn các actor, hai dòng "UC-14 … exist only"), chú thích Hình 1.1 và 1.5, ràng buộc triển khai | Định nghĩa *accounts mode* và *one-user mode*; UC-14…19 chỉ có ở chế độ accounts; "operator signed in implicitly" chỉ ở chế độ một người dùng |
| Ch.3 §3.1 *Product Context*, §3.8 *Deployment View* và chú thích Hình 3.x, tiêu đề bảng chức năng, §3.7, câu về CLI | Mô tả hai chế độ; stack chuẩn bắt đầu ở accounts, người ngồi máy đăng nhập bằng tài khoản; CLI và Python client chỉ chạy được với chế độ một người dùng |
| Hình triển khai (a) | Hộp API ghi "accounts mode (standard) or one-user mode" |
| Ch.4 §4.14.5 | Bỏ câu "chưa chạy trong chế độ accounts"; ghi bộ e2e thật đã chạy ở accounts với tài khoản thử riêng, trừ các ca không áp dụng ở đó; chưa chạy trên host công khai |
| Kết luận §1.2 | Local chạy ở accounts trong stack chuẩn; bộ browser thật cũng đã chạy ở accounts; chế độ accounts thêm tài khoản, vai trò, quota; cấu hình công khai thêm demo khách |
| Phụ lục A | `make docker-up` = accounts, `make docker-up-local` = một người dùng; lệnh `create-admin` tạo tài khoản đầu; rút kích thước ảnh chụp 0,74 → 0,68 bề rộng chữ để không sinh trang tràn |

### Kiểm tra cuối (nhóm A–D)

| Kiểm tra | Kết quả |
| --- | --- |
| `make -C report all` | exit 0, 0 overfull cả hai bản |
| `make -C report check` | PASS (exit 0) |
| `check_float_references.py` | PASS: **47 hình, 71 bảng** (đợt 1: 43, 71; thêm bốn sơ đồ gói) |
| `check_layout.py` | **0 chặn, 18 cảnh báo** (đợt 1: 20) |
| `check_submission_text.py --pdf` | 0 chặn, 57 cảnh báo, 97 ngoại lệ |
| Tiêu đề đơn độc / đầu bảng "continued" lạc | 0 / 0 cả hai bản |
| `snapshot_report_state.py --compare` | 0 macro mất, 0 trích dẫn mất; thêm macro tỉ lệ nhóm, Brier, tên di trú; 33 giá trị macro đổi (32 của đợt 30/11 và `nAppMigrations`) |
| Abstract, Tóm tắt | mỗi bản đúng một trang |
| Số trang | **197** cả hai bản (đợt 1: 192) |

Trang theo phần (một mặt, PDF): Ch.1 24 (trước 21); Ch.2 14; Ch.3 41; Ch.4 59 (trước 58); Kết luận 5.

SHA-256 một mặt `0489dd0e1921bf796a2eeda7128d8cc29d2c53e5de544762e07d083daf0864a2`, hai mặt
`d0c4c0ac8c3b7758f7cbb252fcb5b91a40ab802412547c861879333d48fd4717`.

Ảnh render đã xem ở cỡ đọc được: Abstract và Tóm tắt, Hình 1.1–1.5, bảng B.7 (dấu †), §4.14.2 (liệt kê lỗi và hai cơ sở đo),
Kết luận §1.1–1.2, hai trang Phụ lục A đổi bố cục.

### Cần Trọng xem (không tự đoán)

1. **Mục 13: không in "23–27%".** Con số do một phiên đọc gói dữ liệu, không nằm trong tệp kết quả nào của repo; in ra là
   gõ tay, trái Q-1. Ba chỗ chỉ nêu điều kiện bằng lời. Muốn có con số, cần một JSON nhỏ trong `research/` rồi sinh
   macro.
2. **Mục 14: cách nói mốc.** Tôi viết "trước mọi kết quả chuyển giao của các mô hình đang so" (đúng theo dòng thời gian
   của tệp phương án), không phải "trước mọi kết quả trên T", vì giới hạn 1 nói T đã được khảo sát ở công việc trước.
3. **Nhóm D, số e2e ở accounts (16 pass + 2 skip) không in.** Chúng chỉ có trong `DEVIATIONS.md` §42 và `plan-system`,
   không có hồ sơ JSON để generator đọc. Ch.4 và Kết luận nói định tính. Nếu cần số: phiên hệ thống ghi một
   `acceptance-system-2026-12-02.json`, rồi thêm hàng vào Bảng 4.28 qua generator.
4. **Thuật ngữ "public configuration".** SRS và nhiều chỗ của luận văn dùng nó cho cả bộ tính năng tài khoản lẫn việc
   triển khai công khai. Tôi đổi sang "accounts mode" ở các câu bị nhắc tới trong handoff và ở những câu hệ quả
   trực tiếp (các câu về UC-14…19 ở Ch.1, tiêu đề bảng chức năng và §3.7 ở Ch.3, hai nhãn gói trong sơ đồ). **Chưa đổi**: Bảng 1.20 và đoạn mở của nó ("in the
   public configuration"), Phụ lục B, §4.14.4 và các bảng kiểm thử bảo mật, bảng thuật ngữ. Giả định tôi dùng: demo
   khách thuộc chế độ accounts (stack chuẩn có cấu hình tile mẫu `A6NMZ7:28`); nếu demo khách chỉ có ở hồ sơ `public`
   thì câu "the public configuration built on it a guest demonstration" ở Kết luận đúng, còn nhãn gói *Accounts and
   sharing (accounts mode only)* của UC-19 cần xem lại.
5. **Thứ tự bảng đặc tả.** Các bảng UC nay xếp theo gói, nên số bảng 1.1–1.19 không còn trùng số UC (ví dụ Bảng 1.5 là
   UC-11); bảng truy vết ở Ch.4 vẫn theo số UC.
6. **Phụ lục A.3:** dòng đầu của mục "4. Save and reopen" nằm một mình cuối trang 159, phần còn lại sang trang sau hình;
   chỉ là thẩm mỹ.
7. **Còn mở từ đợt 1 và từ P6:** bản dự phòng BibTeX chưa dựng lại; `ThanhTrong-Report-Thesis.pdf` là bản sao tay cũ;
   bản 189 trang của P6 không tái lập; C-6 (Ch.3B 23 trang), lượt biên tập câu dài, Kết luận ba tiểu mục, §4.11,
   vị trí B.4/A.4, *screen vs intrinsic PSI*, chụp lại ảnh (theo master: đợt sau).

