# Luận văn degron-footprint

**Tên đề tài chính thức — đã đăng ký với hội đồng, tác giả cập nhật 29/11/2026,**
xem [title-sync-validation-2026-11-29.md](title-sync-validation-2026-11-29.md):

- **Tiếng Anh:** Predicting the Effects of Single-Residue Mutations on PSI in Degron Reporter Assays and Developing a Web Application
- **Tiếng Việt:** Dự đoán tác động của các đột biến đơn amino acid lên chỉ số PSI trong thử nghiệm báo cáo Degron và phát triển ứng dụng web

Giữ đúng từng chữ và cách viết hoa của bản đăng ký. Slide chưa đồng bộ. Lịch sử
tên: biên bản 08/11, 16/11 và 17/11.

Tên tiếng Anh lấy từ `config/metadata.tex` (`\ThesisTitle`); tên tiếng Việt cũng
lấy từ file này (`\ThesisTitleVI`) kể từ 16/11/2026, sau khi `proposal/` được tác
giả xoá khỏi working tree. Giữ nguyên nội dung và số liệu nghiên cứu.
Xem [hồ sơ đồng bộ tên 08/11](title-sync-validation-2026-11-08.md) và
[hồ sơ đổi tên 16/11](title-sync-validation-2026-11-16.md).

Bản luận văn đang viết của **Nguyễn Thanh Trọng** (B2305615), GVHD **TS. Hồ Quang Thái**. Thư mục `report/` hiện nằm ở gốc repo, cạnh `research/`, `proposal/` và `system/`, sau khi chuyển khỏi `topics/degron-footprint/` ngày 07/11/2026.

Bản làm việc được tạo từ [template sạch](../reportTemplate/README.md), đã điền metadata và nội dung đề tài; không dùng thư mục template gốc để viết luận văn.

**Trạng thái 13/12/2026d (mới nhất):** Hình CDM trên trang A4 ngang; Chương 3 không còn float chen giữa đoạn; `check_layout.py` có thêm kiểm *topsplit* và nhận trang xoay. **225 trang**, 0 chặn; topsplit 0 sau lượt 5 (Chương 4, Phụ lục B). Biên bản: [report-validation-2026-12-13-float-placement.md](report-validation-2026-12-13-float-placement.md).

*Trạng thái 13/12/2026c (lịch sử):* giảm màu các sơ đồ TikZ (giữ hai màu nhấn, còn lại xám) và sơ đồ use case chỉ còn include/extend. **224 trang**, mọi kiểm tra 0 chặn. Biên bản: [report-validation-2026-12-13-print-colours.md](report-validation-2026-12-13-print-colours.md).

*Trạng thái 13/12/2026b (lịch sử):* rút gọn theo các mục C, D, E, F, G, H: gộp kết quả benchmark 91 peptide ở RQ1–RQ3, bỏ hai hình trùng ở Ch.3, gộp Bảng 2.1 vào thuật ngữ, gọn §4.9 và §4.10–4.11, gộp ảnh A.3. **224 trang**, 65 hình, 74 bảng, mọi kiểm tra 0 chặn. Biên bản: [report-validation-2026-12-13-shorten.md](report-validation-2026-12-13-shorten.md).

*Trạng thái 13/12/2026 (lịch sử):* sửa theo nhận xét GVHD ngày 13/12 (mục 2, 3, 4, 6, 7, 9): điền hội đồng trên trang xác nhận, Bảng 4.1 ký hiệu đầu §4.2, số liệu trong câu Answer RQ1–RQ6, Bảng 4.31 tóm tắt kiểm thử đầu Part B, Hình 3.1 tổng quan một trang, câu dẫn ở §4.7. **228 trang**, 70 hình, 77 bảng, mọi kiểm tra 0 chặn. Biên bản: [report-validation-2026-12-13-advisor-review.md](report-validation-2026-12-13-advisor-review.md).

*Trạng thái 02/12/2026e (lịch sử):* thêm Bảng 4.2 (các độ đo ở §4.1.2) và §4.7.3 "Where the Residual Sits and What the Seed Spread Says"
(Hình 4.8, 4.9, Bảng 4.15) từ phân tích post-hoc [error-structure-2026-12-02](../research/error-structure-2026-12-02/README.md):
bias theo vị trí/amino acid yếu (nhóm giải thích 0,6% tổng bình phương so với 0,5% kỳ vọng; chỉ có dự đoán thấp hơn ở giữa cửa sổ và Pro),
phân bố Spearman theo peptide rộng (LoRA-D trung vị 0,53, 13 peptide dưới 0,2), seed spread chủ yếu theo cỡ dự đoán (riêng phần 0,08).
**206 trang**, 51 hình, 75 bảng, mọi kiểm tra 0 chặn, cảnh báo bố cục 14 (giảm 2). Kết luận chưa cập nhật. Biên bản:
[report-validation-2026-12-02-structure.md](report-validation-2026-12-02-structure.md).

*Trạng thái 02/12/2026d (lịch sử):* thêm §4.8.3 "Position-Level Footprint" (Bảng 4.24, Hình 4.11) từ phân tích post-hoc
[footprint-position-2026-12-02](../research/footprint-position-2026-12-02/README.md): footprint theo vị trí có tín hiệu thật
(Spearman LoRA-D 0,594 so với 0,067 của positional prior; top-3 gấp 5,1 lần ngẫu nhiên) nhưng còn xa trần 0,973 và dự đoán
phẳng hơn đo; ví dụ phân vị 90 bỏ sót vùng ổn định mạnh. **203 trang**, 49 hình, 73 bảng, mọi kiểm tra 0 chặn, cảnh báo bố
cục không tăng. Kết luận và Bảng 4.26 chưa cập nhật. Biên bản: [report-validation-2026-12-02-footprint.md](report-validation-2026-12-02-footprint.md).

*Trạng thái 02/12/2026c (lịch sử):* thêm §4.6 "Predicted Scale and the Measurement Floor" (Hình 4.7, Bảng 4.13) từ phân tích
post-hoc [regression-metrics-2026-12-02](../research/regression-metrics-2026-12-02/README.md): slope hiệu chuẩn ≈ 1 nhưng dự đoán
thiếu phân tán (SD 0,358 so với 0,620), sàn MAE từ hai nửa thí nghiệm 0,1384, trần tương quan 0,9084; sai số ở ô hiệu ứng mạnh
gấp 5,7–7,0 lần sàn, nên là sai số của mô hình chứ không phải nhiễu nhãn. **201 trang**, 48 hình, 72 bảng, mọi kiểm tra 0 chặn,
cảnh báo bố cục không tăng. Biên bản: [report-validation-2026-12-02-regression.md](report-validation-2026-12-02-regression.md).

*Trạng thái 02/12/2026b (lịch sử):* bổ sung mốc *dự đoán 0* cho quần thể phát triển W, để bảng của W theo cùng chuẩn
trình bày đã dùng cho tập chuyển giao T. Bảng 4.11 thêm cột Skill/Bias và hàng Zero predictor; Bảng 4.12 thêm cột Zero
và hai cột frozen, qua đó công bố rằng ở tầng WT PSI > 5 **không recipe nào thắng mốc dự đoán 0** (23 peptide, mô tả,
chưa có khoảng tin cậy). Chỉ đọc lại số đã có trong hồ sơ audit; không train, không thêm nguồn. **198 trang**, 47 hình,
71 bảng, mọi kiểm tra 0 chặn, cảnh báo bố cục không tăng so với bản nền. Biên bản:
[report-validation-2026-12-02-zero-baseline.md](report-validation-2026-12-02-zero-baseline.md).

*Trạng thái 02/12/2026 (lịch sử):* đợt sửa theo quyết định của Trọng ngày 02/12 (bìa in hoa, trích dẫn, tên UC khớp SRS,
bốn sơ đồ use case theo gói, số liệu mục 9–16 của lượt rà P6, chế độ accounts của stack local). **197 trang**, 47 hình,
71 bảng, mọi kiểm tra 0 chặn. Biên bản: [report-validation-2026-12-02.md](report-validation-2026-12-02.md).

*Trạng thái 01/12/2026c (lịch sử):* đã sửa hai mục Khoa xếp chặn nộp. Trang *Thesis Revision Confirmation*
nay nằm sau công tắc `\ifPostDefence` (mặc định tắt: bản trước bảo vệ không in trang này, cũng không in dòng
*Reporting date*); Tóm tắt và Abstract chuyển xuống sau bảng thuật ngữ theo mục lục của hướng dẫn gốc, Tóm tắt
trước. **189 trang**, mọi kiểm tra 0 chặn. Còn 16 mục chờ Trọng. Biên bản:
[report-validation-2026-12-01-p6.md](report-validation-2026-12-01-p6.md).

*Trạng thái 01/12/2026b (lịch sử):* đã chạy bước rà độc lập theo vai (bốn agent: hội đồng, người ngoài
ngành, biên tập, Khoa). 106 phát hiện, đã sửa 39, 11 không sửa có lý do, **18 mục chờ Trọng** (hai mục Khoa xếp
chặn nộp: trang xác nhận chỉnh sửa in trước bảo vệ, vị trí Abstract/Tóm tắt so với mẫu Khoa). **190 trang**, mọi
kiểm tra 0 chặn. Biên bản: [report-validation-2026-12-01-p6.md](report-validation-2026-12-01-p6.md).

*Trạng thái 01/12/2026 (lịch sử):* đã thực hiện xong
[revision-plan-2026-11-30.md](revision-plan-2026-11-30.md) trừ mục C-6 (Ch.3B còn 41 trang, mục tiêu 23) và bước rà
độc lập theo vai. Kết luận §1.1/§1.2 viết lại theo RQ1–RQ6 và theo hai cấu hình ứng dụng; Mở đầu có tiểu mục
Related Work; danh mục tài liệu tham khảo 24 → 37 mục. **191 trang**, 43 hình, 71 bảng; build/check/float/layout/RS-1
0 chặn, 0 macro mất, 0 tiêu đề đơn độc. Biên bản:
[report-validation-2026-12-01-c1c2.md](report-validation-2026-12-01-c1c2.md) và
[report-validation-2026-11-30-revision.md](report-validation-2026-11-30-revision.md).

*Trạng thái 30/11/2026 (lịch sử):* luận văn đã cập nhật theo hệ thống đóng băng 30/11 (plan-report §6, P-8):
use case ba actor, UC-11…19, mô hình quyền, kiến trúc, triển khai hai cấu hình, CDM/LDM/PDM (33 bảng, 12 migration),
mục tài khoản/kiểm quyền, kiểm thử bảo mật, Phụ lục A thêm màn tài khoản. Bản công khai mô tả là *đã cài đặt và kiểm
thử trên máy local, chưa triển khai*. **200 trang**, 47 hình, 73 bảng; build/check/float/layout/RS-1 (kể cả PDF) 0 chặn.
Ảnh kết quả/job/model card đã chụp lại trên bản sao CSDL. Còn mở: ảnh quản trị người dùng, đào sâu phân tán
seed/footprint cấp protein. Biên bản: [report-validation-2026-11-30.md](report-validation-2026-11-30.md).

*Trạng thái 22/11/2026 (lịch sử):* đã kết thúc giai đoạn rà soát bản nộp (`plan-report.md` §7b). Không còn thẻ `[PENDING]`
hay ô ngoặc vuông nào: ngày bảo vệ và hội đồng là dòng chấm điền tay trên trang *Thesis Revision Confirmation*
theo quyết định của tác giả. Biên bản mới nhất: [report-validation-2026-11-22d.md](report-validation-2026-11-22d.md).
Phần hệ thống tổng thể (use case/actor, kiến trúc, CDM/LDM/PDM, số test) chưa cập nhật, đang chờ hoàn thành hệ thống.

**Cập nhật kết quả ưu tiên mutation — 07/11/2026:** đã đưa [phép so OOF cùng
ngân sách](../research/oof-prioritization-2026-11-07/README.md) vào phương pháp
Chương 3, kết quả Chương 4, hai tóm tắt, trạng thái, đánh giá RQ và kết luận.
Với 2.350 lựa chọn (10/peptide), Precision@10 dương là 53,62% cho LoRA-D,
46,26% cho W5-D và 9,78% random kỳ vọng. LoRA-D có thêm 173 hit so W5;
CI97,5% hiệu chỉnh của chênh precision là [3,36; 11,39] điểm phần trăm.
Sáu bảng và đồ thị mới giữ recall/budget-to-recall, chiều âm, seed, PSI và
ngân sách phụ. Đây là bằng chứng hồi cứu development, chưa đo giờ/tiền wet lab
hoặc nghiệm thu G2/G3/serving. Benchmark 91 peptide/top tỷ lệ lịch sử giữ riêng.
Generator: [build_prioritization_assets.py](assets/ch4/build_prioritization_assets.py);
kiểm PDF: [prioritization-validation-2026-11-07.md](prioritization-validation-2026-11-07.md).

**Báo cáo tiến độ — rà soát tiếp ngày 06/11/2026:** bản hiện tại kế thừa báo cáo có sẵn, viết lại mở đầu từ protein/proteostasis đến bài toán ΔPSI, mở rộng cơ sở lý thuyết và hai sơ đồ khái niệm, thêm lịch sử quyết định/dữ liệu, bảng đánh giá năm câu hỏi nghiên cứu và phân tích sai số trực tiếp OOF. Bibliography được đối chiếu 22 mục và sửa các thông tin tác giả/DOI. Giữ đầy đủ kết quả âm và bảng 88 cấu hình cũ, tách các protocol và bằng chứng development/transfer. Không tuyên bố hoàn tất luận văn, G2/G3 hay nghiệm thu phần mềm.

- [Hồ sơ rà soát tiến độ](../research/progress-review-2026-11-06/README.md): lịch sử thí nghiệm, bảng so sánh, tài liệu khoa học và [bằng chứng còn thiếu](../research/progress-review-2026-11-06/missing-evidence.md).
- [Thay đổi và lý do](../research/progress-review-2026-11-06/report-changes.md); [kiểm chứng PDF mới](progress-validation-2026-11-06.md). Hồ sơ `current-state-validation-*` bên dưới giữ phạm vi/hash của các phiên trước.
- [Script hình/bảng sai số](assets/ch4/build_progress_assets.py), [script kiểm báo cáo](scripts/validate_progress_report.py). Hình mới dùng OOF đã lưu, không huấn luyện lại. Audit độc lập xác minh 32 file dữ liệu, 4.278 artifact local, 2.986 Kaggle và tái tính các metric local chính; khác biệt LF/CRLF được ghi riêng trong hồ sơ audit.

**Cập nhật 06/11/2026:** đã đưa kết quả campaign hoàn tất vào tóm tắt Anh/Việt, mở đầu, Chương 3–4, kết luận và phụ lục. Chương 3 có quy trình thực thi/phục hồi, nested evaluation, 9 pLM và frozen/LoRA; Chương 4 phân tích độ toàn vẹn, grid 36 ridge, 60 fit đối chứng, seed/ensemble, phân tầng PSI, hiệu chuẩn và locked transfer. Phụ lục có đủ **88 cấu hình OOF**, seed, epoch, chi phí và kiểm kê output, cùng hướng dẫn chạy/resume nghiên cứu. Thêm **2 sơ đồ chỉnh sửa được và 3 hình khoa học**. Giữ số liệu benchmark lịch sử, tách population/metrics và các runtime. Baseline web/API và prototype [Workspace UI v2](../system/design/workspace-ui-v2/README.md) chưa đồng nghĩa nghiệm thu phần mềm; serving model chưa đổi.

Nguồn: [audit toàn bộ output](../research/output-review-2026-11-06/README.md) và [JSON](../research/output-review-2026-11-06/results.json); bảng/hình được sinh bằng [build_campaign_assets.py](assets/ch4/build_campaign_assets.py), số lịch sử vẫn dùng generator cũ. Không in đường dẫn nội bộ làm dẫn chứng trong luận văn. Hồ sơ kiểm PDF: [current-state-validation-2026-11-06.md](current-state-validation-2026-11-06.md); bản 03/11 được giữ như lịch sử.

- [PDF một mặt](build/content/content.pdf) · [PDF hai mặt](build/content-twoside/content.pdf).
- [Sơ đồ campaign và nested evaluation](assets/diagrams/campaign/README.md): nguồn `.drawio` lịch sử. **Cả hai đã được vẽ lại bằng TikZ** (`assets/figures/nested-evaluation.tex`, `assets/figures/campaign-lineage.tex`); bản xuất `.pdf` ở đây không còn được luận văn dùng.
- LoRA-B/D có MAE 0.3637/0.3650 trên W. T chỉ đánh giá W5-D; chưa có lợi thế MAE rõ so với zero và chưa kiểm LoRA. Calibration CV chưa phải model phục vụ cuối.

- [main.tex](main.tex): điểm vào LaTeX.
- [config/metadata.tex](config/metadata.tex): thông tin bìa, sinh viên và GVHD.
- [assets/README.md](assets/README.md): hình, sơ đồ và tài sản trình bày.
- [VALIDATION.md](VALIDATION.md): bản ghi kiểm tra trước đây; không phải xác nhận đã build lại sau khi di chuyển.
- Mẫu của Khoa nằm trong `guideline-thesis/`; luận văn tham khảo nằm ở [resources/reference-theses/](../resources/reference-theses).

## Phạm vi phần mềm đã chốt — 29/10/2026

Một ứng dụng **local duy nhất bằng React + TypeScript và FastAPI**. Bản đầu gồm phân tích peptide đơn,
xử lý lô peptide/toàn protein bằng cửa sổ 28 residue, chú giải ClinVar và nguồn tham chiếu được phép,
nhập dữ liệu thí nghiệm để đối chiếu, lưu dự án/lịch sử và xuất kết quả có nguồn gốc. Không yêu cầu
triển khai công khai/VPS hay hai phiên bản vận hành. Dữ liệu đã lưu tồn tại đến khi người dùng xóa.

Nội dung liên quan đã đồng bộ ở phần mở đầu, Chương 1/3/4, hai tóm tắt và phụ lục A; chức năng mới
vẫn là yêu cầu/thiết kế, chưa được coi là đã triển khai hay nghiệm thu. Nguồn phạm vi hiện hành:
[system/README.md](../system/README.md); bản ghi thay đổi: [chapter-sync.md](../system/chapter-sync.md).
Kết quả build/kiểm tra của lần cập nhật: [scope-validation-2026-10-29.md](../system/scope-validation-2026-10-29.md).
Không cập nhật đề cương hoặc template gốc trong lần này.

Các hướng dẫn định dạng bên dưới kế thừa từ template.

## Quy tắc bố cục và đánh số

Quy tắc hiện hành được duy trì tại
[CLAUDE.md — Quy tắc bố cục và đánh số của report](../CLAUDE.md#quy-tắc-bố-cục-và-đánh-số-của-report--07112026).
Áp dụng quy tắc này cùng các thông số định dạng của Khoa ở dưới.
`make check` kiểm thêm thứ tự, tên, trang và đích tham chiếu hình/bảng;
việc rà khoảng trắng và khả năng đọc vẫn cần xem PDF đã render, gồm cả
trang trước/sau hình và bảng. Hồ sơ lần chỉnh bố cục ngày 07/11/2026:
[layout-validation-2026-11-07.md](layout-validation-2026-11-07.md).

## Quy tắc trình bày dẫn chứng

Không chèn đường dẫn hoặc tên tệp nội bộ để làm dẫn chứng trong nội dung, bảng, chú thích hình
hay danh mục bảng/hình của luận văn. Dùng trích dẫn học thuật và tham chiếu tới chương/mục/bảng/hình
phù hợp; kết quả tự thực nghiệm phải được trình bày theo thiết kế, số liệu và giới hạn đã mô tả.
Thông tin truy vết tới tệp kết quả được giữ trong mã sinh tài sản và comment LaTeX, không in ra PDF.
Lệnh cài đặt/chạy ứng dụng trong phụ lục là hướng dẫn thao tác, không phải trích dẫn bằng chứng.

## Quyết định thiết kế

| Nội dung | Chọn | Lý do |
| --- | --- | --- |
| Ngôn ngữ | Tiếng Anh; trang Tóm tắt tiếng Việt | Cả ba luận văn mẫu viết tiếng Anh, Khánh thêm Tóm tắt; mẫu của Khoa có cả TÓM TẮT và ABSTRACT. Chữ cố định (tiêu đề chương, tên hình/bảng) nằm ở `template/commands.tex` và `frontmatter/`; chuyển sang tiếng Việt cần sửa các tệp đó và dòng `\setdefaultlanguage` trong `template/typography.tex`. |
| Khổ giấy | A4 | Hai trong ba luận văn mẫu dùng A4 (mẫu Word của Khoa là Letter). |
| Cỡ chữ/giãn dòng | Times New Roman 13 bp, giãn 1,3, thụt dòng đầu 1,27 cm | Mẫu của Khoa dùng 13 pt, giãn khoảng 1,25. |
| Lề | Trái 3,5 cm, phải 2 cm, trên/dưới 3 cm | Theo mẫu của Khoa (Khánh cũng dùng). |
| Đầu/chân trang | Tên luận văn ở đầu trang; họ tên + MSSV bên trái chân trang, số trang bên phải | Theo mẫu của Khoa. Ba luận văn mẫu chỉ in số trang ở giữa; muốn như vậy, đổi `\pagestyle{thesis}` thành `thesisplain` trong `main.tex` và `\chapterpagestyle` trong `template/ctu-thesis.cls`. |
| Tài liệu tham khảo | IEEE, đánh số theo thứ tự trích dẫn, một tệp `bibliography/references.bib` | Cả ba luận văn mẫu dùng số thứ tự. |

## Cấu trúc tài liệu

Trang bìa không đánh số; phần đầu dùng số La Mã bắt đầu từ trang xác nhận
chỉnh sửa; phần thân dùng số Ả Rập bắt đầu từ 1.

| Thứ tự | Nội dung | Tệp |
| --- | --- | --- |
| 1–2 | Bìa chính, bìa phụ | `frontmatter/cover.tex`, `title-page.tex` |
| 3 | Thesis Revision Confirmation (xác nhận chỉnh sửa theo hội đồng) | `frontmatter/revision-confirmation.tex` |
| 4 | Comments of the Advisor (chừa dòng chấm để GVHD viết) | `frontmatter/advisor-comments.tex` |
| 5 | Acknowledgements | `frontmatter/acknowledgements.tex` |
| 6 | Commitment to Results | `frontmatter/commitment.tex` |
| 7–8 | Abstract, Tóm tắt | `frontmatter/abstract.tex`, `abstract-vi.tex` |
| 9 | Table of Contents, List of Figures, List of Tables | tự sinh |
| 10 | Glossary and Abbreviations | `frontmatter/glossary.tex` |
| 11 | **Part 1. Introduction** (mục 1.–7., mục con 3.1…) | `chapters/introduction.tex` |
| 12 | **Part 2. Content**: Chương 1 Problem Description, 2 Theoretical Background, 3 Solution Design and Implementation, 4 Testing and Evaluation | `chapters/01-…` đến `04-…` |
| 13 | **Part 3. Conclusion** (mục 1.–3.) | `chapters/conclusion.tex` |
| 14 | References | tự sinh |
| 15 | Appendix A (cài đặt, hướng dẫn sử dụng), Appendix B (tư liệu bổ sung) | `appendices/` |

Chương 1–4 giữ đúng dàn ý của Khoa (mô tả bài toán và đặc tả use case → cơ
sở lý thuyết → thiết kế và cài đặt → kiểm thử và đánh giá), có bổ sung mục
dữ liệu/phương pháp/mô hình và đánh giá thực nghiệm vì đề tài tin sinh có
phần nghiên cứu mô hình. Hai luận văn của Nhi và Bảo tách thành năm chương
(Giới thiệu, Cơ sở lý thuyết, Phương pháp, Kết quả, Triển khai và kết luận);
muốn theo kiểu đó, thêm/bớt tệp trong `chapters/` và các dòng `\include` trong
`main.tex`.

**Đã bỏ so với template NCKH:** bìa/bìa phụ "Báo cáo tổng kết", danh sách thành
viên và đơn vị phối hợp, thông tin kết quả nghiên cứu (tiếng Việt, tiếng Anh),
thông tin sinh viên chủ nhiệm, nhận xét của người hướng dẫn trong biểu mẫu
NCKH, bản tin và báo cáo tóm tắt (4 PDF), `config/members.tex`, hướng dẫn
nghiệm thu `HD.pdf` và `HinhThucBC.pdf`, bốn tệp `.bib` tách theo loại
(văn bản pháp quy/sách/bài báo), 130 tiêu đề chương/mục khái quát, hai phụ lục
tái lập NCKH, gói `pdfpages` và lệnh `\PendingField`. Nguồn gốc nằm trong lịch
sử Git (commit `30c20ef`).

Không đưa vào: trang "Comments of the Reviewers" (chỉ một luận văn mẫu có,
mẫu của Khoa không có). Cần thì thêm vào `main.tex` sau nhận xét GVHD một tệp
như `advisor-comments.tex` với `\FrontChapter{COMMENTS OF THE REVIEWERS}`.

## Cài đặt

Yêu cầu Python **3.9+**, GNU Make, XeLaTeX và Poppler. Python chỉ dùng thư viện
chuẩn; không cần môi trường ảo, pip hay latexmk.

```bash
sudo apt update
sudo apt install make python3 texlive-xetex texlive-latex-extra \
  texlive-lang-other texlive-fonts-recommended texlive-bibtex-extra \
  biber poppler-utils fontconfig
```

Cần Times New Roman đủ bốn kiểu Regular/Bold/Italic/Bold Italic. Cài phông có
quyền sử dụng rồi chạy `fc-cache -f`. Trên WSL, template cũng nhận bốn tệp
`times.ttf`, `timesbd.ttf`, `timesi.ttf`, `timesbi.ttf` tại
`/mnt/c/Windows/Fonts/`; dùng vị trí khác thì chỉnh `template/typography.tex`.
Template báo lỗi khi không tìm thấy phông, không tự thay bằng phông khác.
Chạy `make doctor` để kiểm tra thực tế.

## Biên dịch

Từ gốc repository dùng `make -C report <lệnh>`, hoặc vào
`report/` và dùng trực tiếp các lệnh dưới đây.

| Lệnh | PDF |
| --- | --- |
| `make content` | `build/content/content.pdf` — một mặt |
| `make content-twoside` | `build/content-twoside/content.pdf` — hai mặt (giữ lề trái 3,5 cm/phải 2 cm trên mọi trang, không ép chương mở ở trang lẻ) |
| `make smoke` | `build/smoke/smoke.pdf` — minh họa hình, bảng, công thức, trích dẫn, use case |
| `make all` | hai bản luận văn |
| `make check` | kiểm PDF, log, A4, phông nhúng, tiêu đề bắt buộc, không còn chữ của báo cáo NCKH |
| `make doctor` | kiểm môi trường |
| `make clean` | xóa `build/` |

Luôn build qua Make/`scripts/build.py` (tự lặp đến khi tham chiếu ổn định,
tự phát hiện `\citep`, `\cite`, `\nocite`); một lượt XeLaTeX trực tiếp không
đủ. Build dừng khi có lỗi LaTeX, tràn khung, thiếu ký tự, nhãn trùng hoặc
tham chiếu chưa giải quyết. Mặc định dùng biblatex-ieee/Biber, thiếu thì dùng
natbib/BibTeX (`make content BIBLIOGRAPHY=bibtex` để ép). Log nằm cạnh PDF.
Xem PDF bằng mắt sau khi thay nội dung: log không phát hiện được chữ đè logo
hay tiêu đề đầu trang quá dài.

## Điền thông tin

1. `config/metadata.tex`: tên luận văn (**viết hoa**, như bìa các luận văn
   mẫu), tên rút gọn cho đầu trang `\ThesisRunningTitle` (một dòng), sinh
   viên, MSSV, niên khóa, mã lớp, GVHD (hai GVHD thì điền `\AdvisorTwoName`),
   ngày bảo vệ, ba thành viên hội đồng, ngày ký. Thông tin Trường/Khoa cuối
   tệp.
2. Viết nội dung trong `frontmatter/` (Abstract, Tóm tắt, Lời cảm ơn, Thuật
   ngữ) và `chapters/`, `appendices/`. Dòng bắt đầu bằng `%` là hướng dẫn.
3. Tiêu đề **chương/phần/phụ lục viết hoa ngay trong nguồn**
   (`\chapter{PROBLEM DESCRIPTION}`); tiêu đề mục (`\section`, `\subsection`)
   viết hoa chữ đầu từ chính. Mục lục lấy nguyên văn tiêu đề.
4. Phần 1 và Phần 3 đánh số mục 1., 2., 3.1. (`\ThesisFlatNumbering`); các
   chương của Phần 2 và phụ lục đánh số 1.1., 1.1.1. (`\ThesisChapterNumbering`).
   Hình/bảng đánh số theo chương (`Figure 2.1.`); hình trong Phần 1 là `0.1`.
5. `\ThesisPart{PART 2. CONTENT}` đặt ngay trước `\chapter` đầu tiên: in nhãn
   phía trên tiêu đề chương và thêm dòng riêng trong mục lục.
6. Thêm thuật ngữ: bỏ comment dòng mẫu trong `frontmatter/glossary.tex`.
   Nếu đổi tên tệp, cập nhật `\input`/`\include` trong `main.tex`.

## Hình, bảng, công thức, use case

Đặt hình vào `assets/figures/` hoặc `assets/diagrams/`.

```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=.8\textwidth]{ten-hinh.pdf}
  \caption{Figure title}\label{fig:ten-hinh}
\end{figure}

\begin{table}[htbp]
  \centering
  \caption{Table title}\label{tab:ten-bang}
  \begin{tabularx}{\textwidth}{|l|X|}
    \hline \textbf{Field} & \textbf{Description} \\ \hline
    ... & ... \\ \hline
  \end{tabularx}
\end{table}
```

Chú thích hình đặt dưới, chú thích bảng đặt trên; `\label` sau `\caption`.
Bảng dài dùng `longtable`. Công thức dùng `equation` (đánh số theo chương).
Gói tùy chọn (`listings`, `algorithm`, `siunitx`, `pdflscape`) bật ở cuối
`template/packages.tex` khi cần.

Bảng đặc tả use case của Khoa là môi trường `usecasespec` (xem
`chapters/01-problem-description.tex`): `\ucname`, `\ucactor`, `\ucfull`.
Xuống dòng trong ô dùng `\newline`, không dùng `\\`.

## Tài liệu tham khảo

Thêm bản ghi vào `bibliography/references.bib`, trích dẫn bằng
`\citep{khoa-tai-lieu}`. Dùng khóa duy nhất và bảo vệ tên riêng bằng `{...}`
trong tiêu đề.

```bibtex
@article{khoa-tai-lieu,
  author  = {[Last, First]},
  title   = {{[Article title]}},
  journal = {[Journal]},
  year    = {[Year]},
  volume  = {[Volume]},
  pages   = {[Pages]},
  doi     = {[DOI]}
}
```

`examples/references.bib` chỉ phục vụ `make smoke`, không dùng cho luận văn.
Kết quả kiểm tra của phiên bản này ghi tại `VALIDATION.md`.
