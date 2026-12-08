# Kế hoạch hoàn thiện báo cáo luận văn — `report/`

Tạo ngày **18/11/2026** theo yêu cầu của Trọng. Tách **nhánh 3** của [plan.md](plan.md) thành biên bản todo
riêng, chỉ tập trung vào việc hoàn thiện báo cáo LaTeX trong `report/`. Phần mở rộng ứng dụng nằm ở
[plan-system.md](plan-system.md); slide nằm ở nhánh 4 của [plan.md](plan.md).

Đánh dấu `[x]` chỉ khi mục đạt **toàn bộ** tiêu chí nghiệm thu, kèm ngày và đường dẫn bằng chứng. Mục bị cắt
ghi `[-]` kèm lý do, không xoá dòng. Thay đổi phạm vi ghi vào [§12 Nhật ký](#12-nhật-ký-thay-đổi).

**Đã xong ở nhánh 3 cũ (không làm lại):** 3.1–3.6 và 3.8, xem `report/review-validation-2026-11-17.md` và
`report/branch3-validation-2026-11-18.md`. Hai mục còn mở được chuyển sang đây: 3.7 (đồng bộ tên trên slide,
→ mục 8.4) và D-2 (metadata ngày bảo vệ/hội đồng, → mục 7.5).

**Cập nhật 30/11/2026b — §6 đã làm (Sonnet 5.5):** 6.1–6.5, 6.8–6.11 và P-8 xong; 6.6 và 6.7 xong một phần (bảng
chức năng đủ dòng, chưa đào sâu hai tính năng; ảnh tài khoản từ mock, ảnh có số liệu chưa chụp lại vì stack thật của
Trọng đang chạy). **30/11c:** ảnh có số liệu đã chụp lại trên bản sao CSDL; bản dựng **200 trang**, 47 hình, 73 bảng; `make all`/`check`/float PASS, layout **0 chặn**, RS-1
**0 chặn** kể cả PDF. Biên bản [report/report-validation-2026-11-30.md](report/report-validation-2026-11-30.md).

**Tình trạng ngày 30/11/2026:** hệ thống **đóng băng ở trạng thái 30/11** để cập nhật báo cáo: plan-system
nhóm 1–5, nhóm 7, nhóm 10 và **khối D (tài khoản, phân quyền, profile công khai; D-S1 = CÓ)** đã cài đặt và kiểm thử;
**D11 (triển khai thật) tạm hoãn** theo quyết định của Trọng, nên luận văn mô tả bản công khai là *đã thiết kế, cài
đặt và kiểm thử, chưa triển khai*. Cổng G-SYS của §6 mở; P-8 chuyển sang làm. Nguồn số liệu hệ thống:
`system/app/acceptance-system-2026-11-30b.json` (cổng cuối), `-2026-11-30.json` (D2–D6), `-2026-11-29b.json` (đợt
UI/song ngữ). Báo cáo chưa sửa trong lượt này; việc cập nhật giao cho Sonnet 5.5 theo
[report/prompt-blockD-report-2026-11-30.md](report/prompt-blockD-report-2026-11-30.md). Tên đề tài đã đổi ngày 29/11
(`report/title-sync-validation-2026-11-29.md`, 171 trang).

*Tình trạng 22/11/2026 (giữ làm lịch sử):* đợt 1 xong (5.2 bỏ theo yêu cầu); §8b (V-1…V-6) xong; **đợt 2 xong
cả 7.1–7.7 và 8.1**; **§7b xong P-1…P-9 (trừ P-8) và RS-1…RS-9**; 8.2/8.3 xong. Chỉ còn **đợt 3 (6.1–6.7) và
P-8 chờ hoàn thành hệ thống** theo quyết định P-7, cộng D-R2 tuỳ chọn và 8.4 (slide) chỉ làm khi được yêu cầu.
Bản dựng cuối: **171 trang**, 41 hình, 64 bảng; `make all`/`make check`/float/layout PASS cả hai bản;
`check_submission_text.py` **0 chỗ chặn** kể cả khi quét PDF; 308/308 macro số liệu giữ nguyên
(§12, 22/11d — [report/report-validation-2026-11-22d.md](report/report-validation-2026-11-22d.md)).

*Mốc 19/11 trước đó: 168 trang, đợt 2 mới xong 7.2/7.4/7.7.*

**Đổi giai đoạn ngày 22/11/2026:** theo yêu cầu của Trọng, báo cáo **không còn là báo cáo tiến độ** mà đang được
hoàn thiện để nộp. Thêm ràng buộc Q-11/Q-12 (§0) và gói rà soát toàn văn **§7b** (P-1…P-9 xử lý nội dung pending,
RS-1…RS-9 rà nội dung và cách trình bày). §7b đi trước 8.1–8.3 và thay phần "bỏ chữ progress report" của 7.3/7.6.

**Đợt rà soát 1 — 22/11/2026 (đã làm):** quyết định của Trọng: D-R3 = giữ ngoại lệ + **rút gọn** §Offline Research
Campaign Workflow; D-R4 = **có** xếp lại theo câu hỏi nhưng rà luồng logic câu hỏi trước; P-4 = bỏ câu về người
quyết định ngay, D-R2 sau; P-7 = **đợi hoàn thành hệ thống**; `\ThesisDate` = 12/2026. Đã xong RS-1, RS-2, RS-3,
RS-6 (phần không chờ hệ thống), RS-7, RS-8 và P-2…P-5; RS-4/RS-5 làm phần không phụ thuộc cấu trúc.
RS-1: **230 → 67 chỗ chặn**, phần còn lại nằm trong RS-4/RS-5. Bản dựng: **169 trang**, 41 hình, 64 bảng,
`make all`/`make check`/float/layout PASS. Biên bản
[report/report-validation-2026-11-22.md](report/report-validation-2026-11-22.md).

**Đợt rà soát 2 — 22/11/2026b:** Trọng chốt **phương án A** cho bộ câu hỏi nghiên cứu. Xong RS-4 và RS-5:
Ch.4 Part A xếp lại theo RQ1–RQ6 thành 7 tệp mục (kiểm 913 dòng nội dung, **0 dòng mất**), §Research Progress →
**Design Rationale** (bỏ 9 mốc ngày, thêm mục "fixed in advance vs exploratory"), bảng tổng hợp 6 dòng, Hình 3.2
thêm dòng RQ6, Hình A.6 vẽ lại bằng TikZ, bỏ hết mã thí nghiệm nội bộ. **RS-1 còn 4 chỗ chặn** — đều là
placeholder hành chính chờ D-2. Bản dựng **172 trang**, 41 hình, 64 bảng; `make all`/`check`/float PASS,
layout **0 chặn**, 308/308 macro số liệu giữ nguyên. Biên bản
[report/report-validation-2026-11-22b.md](report/report-validation-2026-11-22b.md).
Còn lại sau đợt 2: RS-9 + 8.1, rồi 8.2/8.3, D-2, P-6, và nhóm chờ hệ thống.
**Khép giai đoạn — 22/11/2026d:** P-6 (thứ tự phần đầu khớp mẫu Khoa; bốn trang ký tay), D-2 (giữ trang xác
nhận chỉnh sửa, điền tay → hết placeholder), 8.2 (**0 chặn** bố cục) và 8.3 (biên bản cuối kèm hash).
**RS-1 qua bốn lượt: 230 → 67 → 4 → 0 chỗ chặn**, kể cả khi quét văn bản PDF. Bản dựng cuối **171 trang**,
41 hình, 64 bảng, 308/308 macro số liệu giữ nguyên. Biên bản
[report/report-validation-2026-11-22d.md](report/report-validation-2026-11-22d.md).
Phần báo cáo đã ở dạng nộp được; còn D-R2 (tuỳ chọn) và nhóm chờ hệ thống.

**Đợt rà soát 3 — 22/11/2026c (RS-9 + 8.1):** đọc toàn văn sau khi chạy công cụ xác định. `chktex` tìm ra 101
chỗ khoảng trắng cuối câu sai sau chữ in hoa (đã sửa 39 chỗ là dấu chấm, phần còn lại là dấu `;`/`:` nên không
cần); 1.894 câu không có câu nào trùng nguyên văn. Sửa lỗi "Tile Tile" ở bảng thuật ngữ, hai mục trùng tên
*Design Rationale*, câu trạng thái cũ ở Ch.1, câu P-4 sót ở Ch.3B, các chỗ dẫn hồ sơ/phiên bản nội bộ còn lại,
4 câu nhật ký, và thống nhất 6 cặp thuật ngữ. Bản dựng **171 trang**; `make all`/`check`/float PASS, layout
**0 chặn**, RS-1 còn **4 chặn** (chỉ là placeholder của D-2) và 16 cảnh báo, 308/308 macro giữ nguyên. Biên bản
[report/report-validation-2026-11-22c.md](report/report-validation-2026-11-22c.md).

⚠️ **Phát hiện có sẵn:** `report/scripts/validate_campaign_report.py` FAIL vì
`research/output-review-2026-11-06/integrity-recheck.json` không khớp hash ghi trong `results.json`
(cả hai do commit `1dd827a` chạm vào). Số liệu luận văn không đổi, nhưng bản tự kiểm của hồ sơ nghiên cứu
hở một mắt xích truy vết — cần Trọng quyết định xử lý, không tự sửa hồ sơ nghiên cứu.

---

## 0. Ràng buộc áp dụng cho mọi mục

Kế thừa [CLAUDE.md](CLAUDE.md) (nhất là *Quy tắc bố cục và đánh số của `report/`*) và
[plan.md](plan.md). Không mục nào dưới đây được vi phạm.

| # | Ràng buộc | Hệ quả khi làm |
| --- | --- | --- |
| Q-1 | Mọi con số trỏ tới file `.json` kết quả, qua generator trong `report/assets/ch4/` (macro `\n...`), không gõ tay | Số mới cần generator đọc JSON. Tên macro không chứa chữ số |
| Q-2 | Giữ trạng thái `development_not_gate_closure`; G2 chỉ đóng trong phạm vi development (D-4, GVHD chưa ghi nhận); không đóng G3; giữ kết quả âm (gt5, negative transfer) | Câu claim theo biên bản D-4 kèm giới hạn L1–L10 |
| Q-3 | Sơ đồ sinh học/model là **hình tự vẽ**, có trích nguồn kiến thức trong chú thích. Không chép hình từ bài báo. Ảnh bên thứ ba chỉ dùng khi giấy phép cho phép (CC BY/CC0) và ghi nguồn + giấy phép | Chú thích dạng "Original schematic, informed by [x]" hoặc "Source: …, CC BY 4.0" |
| Q-4 | Hình là **vector** (TikZ, hoặc PDF sinh từ script). Phông khớp thân bài; một bảng màu chung, an toàn với mù màu; chữ trong hình không nhỏ hơn khoảng 8 pt khi in | Dùng style chung `report/assets/figures/style.tex` (mục 2.0) |
| Q-5 | Sơ đồ mô tả model phải **khớp code đã chạy** (`degron_v3/`, `research/lora-refit-transfer-2026-11-16/model-card.json`): kích thước, rank, kernel, đặc trưng | Ghi file/hàm nguồn trong comment cạnh `tikzpicture` |
| Q-6 | Phần ứng dụng: chỉ trình bày chi tiết **tính năng chính**. Sơ đồ tổng thể (use case tổng thể, kiến trúc, CDM/LDM/PDM, triển khai) **đóng băng** đến khi xong [plan-system.md](plan-system.md) | Không vẽ lại/mở rộng sơ đồ tổng thể trước cổng G-SYS (mục 6) |
| Q-7 | Hình/bảng: float `[htbp]`, `\label` ngay sau `\caption`, dẫn bằng `Figure~\ref`; tên ngắn khớp mở đầu chú thích; không dùng `[H]`/`\clearpage` hàng loạt để che lỗi bố cục | Kiểm bằng `scripts/check_float_references.py` |
| Q-8 | Mỗi đợt kết thúc bằng `make -C report all`, `make -C report check`, kiểm float, đo khoảng trống cả hai bản, xem ảnh render; biên bản **mới** `report/report-validation-<ngày>.{md,json}` | Không ghi đè biên bản cũ; build không phải nghiệm thu nghiên cứu |
| Q-9 | Luận văn viết tiếng Anh, Tóm tắt tiếng Việt; tên chương/phần viết hoa trong nguồn; khung Part 1/2/3 theo mẫu của Khoa | Đổi khung chương cần quyết định D-R1 (mục 1.3) |
| Q-10 | Không sửa `presentation/` khi chưa được yêu cầu; không commit/push khi chưa được yêu cầu | Mục 8.4 chỉ làm khi Trọng yêu cầu |
| Q-11 | *(22/11)* **Không ghi ngày thực hiện** của từng phần nội dung vào thân luận văn ("on 6 November", "the follow-up dated 7 November", "accepted locally on 17 November 2026", "evidence cutoff …") | Gọi theo giai đoạn/tên việc ("the final campaign", "the equal-budget replay", "the acceptance run of the first release"). Ngoại lệ: ngày trên bìa/biểu mẫu (`\ThesisDate`, `\DefenseDate`), phiên bản nguồn dữ liệu (ví dụ UniProt 2026_03, ngày tệp ClinVar) và năm trong trích dẫn. Comment `%` trong nguồn không bị tính |
| Q-12 | *(22/11)* **Không dẫn trực tiếp mã nguồn hay phiên làm việc** vào thân luận văn: đường dẫn repo, tên script/tệp (`.py`, `.json`, `.cmd`), hash campaign, tên biến thể nội bộ (`cnn2w1`), mã hồ sơ/biên bản (D-4, R-8, L1…), "session", nền tảng chạy (Kaggle, Windows) khi không cần cho lập luận | Mô tả bằng khái niệm (phương pháp, giao thức, kiểm tra). Ngoại lệ đề xuất (chờ D-R3, §7b): lệnh cài đặt trong Phụ lục A §Installation; tên endpoint/bảng CSDL chỉ trong bảng thiết kế API/PDM của Ch.3, không trong văn xuôi. Số liệu vẫn qua macro (Q-1); truy vết tới tệp kết quả nằm trong biên bản validation, không nằm trong PDF |

---

## 1. Tham khảo cấu trúc từ ba luận văn trước

Nguồn: `resources/reference-theses/` và phân tích cũ
[thesis-comparison.md](resources/reference-theses/thesis-comparison.md). Đọc lại mục lục và danh mục hình ngày
18/11/2026. Số trang tính theo PDF.

### 1.1 Cấu trúc đã quan sát

| | T1 — Hồ Quốc Bảo (PLM + mCNN, 96 tr.) | T2 — Nguyễn Duy Khánh (BioFlow-Scope, 212 tr.) | T3 — Thạch Thanh Nhi (genomic prediction, 142 tr.) |
| --- | --- | --- | --- |
| Khung | 5 chương: Intro, Literature, System Design & Methodology, Results, Deployment & Conclusion | **Part 1/2/3 theo mẫu Khoa**: Ch.1 Problem & Requirements, Ch.2 Theory & Technologies, Ch.3 Solution Design, Ch.4 Testing; Part 3 Conclusion | 5 chương: Intro, Theory, **Construction/Training/Experiments**, **Software Implementation & Testing**, Contributions |
| Cơ sở lý thuyết | Peptide → ML truyền thống → PLM → fine-tuning → CNN/mCNN; **7 hình** (luồng đặc trưng, one-hot, transformer embedding, chiến lược đóng băng, mCNN) | Sinh học phân tử → dữ liệu → DAG → provenance → embedding → agent; **18 hình**, có ảnh Wikimedia **ghi nguồn + giấy phép** và **bảng thuật ngữ sinh học** | Bệnh/gene → genomic prediction → biểu diễn → model → đánh giá (GroupKFold vs StratifiedKFold); **3 hình** |
| Nghiên cứu | Chương phương pháp riêng + chương kết quả theo giai đoạn (stage 1→3, ROI, data-centric) | Không có model mới | Một chương riêng: dữ liệu → tiền xử lý → từng pipeline (mục đích, luồng, kết quả, giới hạn) → diễn giải chéo |
| Phần mềm | Ngắn (Ch.5): kiến trúc, 2 kiểu triển khai | Rất dài: C4 container/component, CDM/PDM, từ điển dữ liệu, thiết kế theo vai trò | Chương riêng: kiến trúc, CLI, dashboard theo tab, use case, kiểm thử golden sample, truy vết use case → test |
| Điểm nên học | Mỗi bước tăng độ phức tạp có đối chứng; hình kiến trúc đơn giản, dễ đọc | Bảng thuật ngữ; trích nguồn hình; kế hoạch test theo mẫu Khoa | "Mục đích → luồng → kết quả → giới hạn" cho từng pipeline; bảng truy vết use case → test |
| Điểm tránh | Claim vượt bằng chứng ("paradox", "safe") | Ảnh giao diện chụp từ mock khi backend lỗi | Nhiều mục vận hành (checklist, log) làm loãng chương chính |

### 1.2 Hiện trạng báo cáo (sau 18/11)

157 trang, 28 hình, 63 bảng. Khung Part 1/2/3, Ch.1–4 giống T2.

- **Chương 2 có 2 hình**, cả hai là sơ đồ khối chữ. Đây là khoảng trống lớn nhất so với T1/T2, ở đúng phần
  GVHD và hội đồng dùng để đánh giá mức hiểu sinh học và model.
- **Chương 3 trộn hai mạch:** thiết kế ứng dụng (§3.1–3.3, §3.6–3.7) và phương pháp nghiên cứu (§3.4
  *Research Progress and Data Evolution*, §3.5 *Method and Model Design* gồm `campaign-methods`,
  `prioritization-methods`).
- **Chương 4 rất nặng:** 34 bảng (32 bảng kết quả thực nghiệm), sau đó là kế hoạch test và nghiệm thu phần mềm.
  Mạch nghiên cứu dài và khó theo dõi.

### 1.3 Quyết định cấu trúc — D-R1 ✅ 18/11/2026: Trọng chốt **phương án A**

| Phương án | Mô tả | Ưu | Nhược |
| --- | --- | --- | --- |
| **A — giữ 4 chương, tách mạch bên trong** *(khuyến nghị)* | Ch.3 chia hai phần rõ: **3A Research Method Design** (dữ liệu, nhãn, split, model, giao thức, refit) và **3B Software Design** (tính năng chính; tổng thể sau G-SYS). Ch.4: **4A Experimental Results** (theo câu hỏi nghiên cứu) và **4B Software Testing**. Bảng phụ chuyển Phụ lục B | Đúng mẫu Khoa và template; T2 cùng khung đã được chấp nhận; ít xáo trộn nhãn/tham chiếu | Ch.3/Ch.4 vẫn dài; tiêu đề chương không nói rõ phần nghiên cứu |
| B — 5 chương như T1/T3 | Theory → Method → Results → Software → Conclusion | Mạch nghiên cứu liền; giống hai luận văn tin sinh cùng GVHD | Lệch dàn ý của Khoa; đổi nhiều `\include`, nhãn, generator; cần GVHD duyệt |

**Đã chốt phương án A** (Trọng, 18/11/2026); GVHD chưa ghi nhận. Các mục 2–5 viết theo phương án A. Phần lớn nội dung (hình Ch.2, hình phương pháp,
tính năng chính) dùng được cho cả hai phương án.

---

## 2. Công cụ vẽ sơ đồ — kết quả tìm kiếm ngày 18/11/2026

| Nguồn | Kết quả | Dùng vào đâu |
| --- | --- | --- |
| claude.ai skills (`SearchSkills`: scientific diagram, tikz, biology illustration, architecture, thesis) | **Không có** skill phù hợp | — |
| Skill có sẵn `artifact-diagramming` | Hướng dẫn vẽ sơ đồ thể hiện **cơ chế thật**, nhưng xuất HTML/SVG cho Artifact, không phải LaTeX | Chỉ dùng nguyên tắc (mỗi mũi tên là một bước có thật, nhãn nằm trên đối tượng), không dùng đầu ra |
| Plugin **Diagrams** (Anthropic Directory, cộng đồng) | PlantUML, Mermaid, GraphViz, D2, C4, ERD qua **Kroki.io**; xuất PNG/SVG | Sơ đồ phần mềm ở đợt 3. **Lưu ý:** gửi mã sơ đồ lên kroki.io (dịch vụ ngoài). Chỉ dùng cho sơ đồ không chứa dữ liệu riêng, hoặc tự host Kroki bằng Docker (máy đã có Docker) |
| TeX Live trên WSL | Có `tikz` (đang dùng), `chemfig`, `pgfplots`, `tikz-3dplot`, `forest`, `smartdiagram`, `tikz-network`, `circuitikz` | Mọi sơ đồ sinh học/model (mục 3–4) |
| Python | `matplotlib` 3.11 có trong `.venv` ở gốc repo (không có ở Python hệ thống) | Hình minh hoạ dựa trên dữ liệu, xuất PDF vector |
| Chưa cài | graphviz, inkscape, plantuml, mermaid-cli, pymol | Chỉ cài khi cần (mục 2.0) |

**Khuyến nghị theo loại hình:**

| Loại hình | Công cụ | Lý do |
| --- | --- | --- |
| Cơ chế sinh học (UPS, degron, GPS/FACS) | TikZ, style chung | Vector, phông khớp, sửa được, không vướng bản quyền |
| Amino acid, liên kết peptide, nhóm tính chất | `chemfig` + TikZ | Công thức hoá học chuẩn trong LaTeX |
| Kiến trúc model (ESM-2, LoRA, head CNN/mCNN) | TikZ (khối + kích thước tensor ghi trên cạnh) | Khớp code được (Q-5); T1 dùng kiểu khối tương tự |
| Minh hoạ có số liệu (phân bố PSI, xây nhãn ΔPSI, reliability) | `matplotlib`/`pgfplots` từ JSON, qua generator | Q-1: số trỏ JSON |
| Cấu trúc 3D protein (tuỳ chọn) | PyMOL bản mở hoặc ảnh AlphaFold DB (CC BY 4.0, ghi nguồn) | Chỉ khi thật sự minh hoạ được điều cần nói |
| Sơ đồ phần mềm (đợt 3) | TikZ như hiện tại; tuỳ chọn PlantUML qua Kroki tự host | Giữ đồng bộ với 6 sơ đồ TikZ đã có |

### 2.0 Hạ tầng hình · 1 ngày · đợt 1 · [x] 18/11 — `report/report-validation-2026-11-18.md`

| Việc | Chi tiết |
| --- | --- |
| Style | `report/assets/figures/style.tex`: bảng màu (Okabe–Ito), kiểu node (protein, enzyme, tensor, dữ liệu, quyết định), mũi tên, cỡ chữ `\footnotesize`; nạp trong `template/packages.tex` của bản làm việc |
| Thư mục | Mỗi hình phức tạp một file `report/assets/figures/<tên>.tex`, chương chỉ `\input`, để kiểm tra riêng được |
| Xem nhanh | `report/scripts/preview_figure.py <tên>`: dựng một hình đứng riêng ra PNG để xem, không cần build toàn bộ |
| Cài thêm (nếu chọn) | Lệnh để Trọng tự chạy: `sudo apt install graphviz` (sơ đồ phần mềm), `sudo apt install pymol` (cấu trúc 3D) |
| Nghiệm thu | Hai hình Ch.2 hiện có chuyển sang style mới mà nội dung không đổi; build PASS |

---

## 3. Chương 2 — Cơ sở lý thuyết: bổ sung sơ đồ · đợt 1

Mục tiêu: **2 → khoảng 9–10 hình**, mỗi hình gắn với một khái niệm mà Ch.3/Ch.4 dùng lại. Mỗi hình có chú
thích nêu nguồn kiến thức và giới hạn (Q-3). Thêm **bảng thuật ngữ sinh học** như T2.

| # | Hình | Nội dung bắt buộc | Công cụ | Nguồn kiến thức | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- | --- |
| 3.1 | Amino acid và tile peptide | 20 amino acid theo nhóm tính chất (kỵ nước, phân cực, tích điện ±, đặc biệt G/P/C); liên kết peptide; tile 28 residue với vị trí 1–28 và một phép thay thế | `chemfig` + TikZ | giáo trình hoá sinh chuẩn | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.2 | Hệ ubiquitin–proteasome chi tiết | Thay hình 2.1 hiện tại: E1 hoạt hoá Ub → E2 → E3 nhận degron → chuỗi poly-Ub → proteasome 26S tháo gấp và phân giải → tái chế Ub; ghi chú Ub có vai trò không phân giải | TikZ | Varshavsky 2019; Koren 2018 | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.3 | Loại degron và hiệu ứng đột biến | N-degron, C-degron, degron nội; tile reporter nằm ở đâu; thay thế có thể làm mạnh/yếu tín hiệu → PSI giảm/tăng; điều kiện che khuất (gấp, đối tác, PTM) | TikZ | Varshavsky 2019; Zhang 2023 | 0,75 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.4 | **Thí nghiệm GPS** | Cấu trúc reporter (DsRed – IRES – GFP–peptide); thư viện → tế bào → FACS theo tỉ số GFP/DsRed vào 6 bin → giải trình tự → đếm read theo bin → công thức PSI (phương trình `eq:psi-bins`) | TikZ | Yen 2008; Zhang 2023; `research/full-data-audit/build_psi.py` | 1,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.5 | Từ đột biến bão hoà đến nhãn ΔPSI | Thay hình 2.2 hiện tại: WT tile → 28×19 biến thể → PSI từng biến thể → ΔPSI = PSI(mut) − PSI(WT) → ma trận; scanning khác saturation ở đâu; khoảng giới hạn vật lý 1−PSI(WT) ≤ ΔPSI ≤ 6−PSI(WT) | TikZ (+ heatmap nhỏ minh hoạ) | `EXECUTION-PROTOCOL.md` | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.6 | Protein language model | Tiền huấn luyện masked LM; encoder transformer; embedding từng residue; cách lấy Δsite và meanΔ giữa mutant và WT | TikZ | Lin 2023; Vaswani 2017; `degron_v3` | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.7 | Frozen, fine-tune toàn phần và LoRA | Ba cột so sánh khối nào được học; LoRA trên Wq, Wv: W′ = W + (α/r)·BA với **r = 8, α = 16** (macro `\nTAdapterRank`, `\nTAdapterAlpha`); số tham số học | TikZ | Hu 2022; `model-card.json` | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.8 | Head pointwise, CNN, mCNN | k = 1, k = 5, nhánh song song k = 3/5/7 trên chuỗi đặc trưng; chỗ ghép đầu vào tâm/cặp chuỗi | TikZ | `degron_v3` (hàm định nghĩa head) | 0,75 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.9 | Chia dữ liệu theo nhóm protein | Chia ngẫu nhiên theo ô (rò rỉ do peptide/protein đồng dạng) so với chia theo cụm MMseqs2 cov80; fold ngoài, validation trong, bootstrap theo cụm | TikZ | `EXECUTION-PROTOCOL.md`; T3 Hình 2.3 (ý tưởng) | 0,75 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.10 | Hiệu chuẩn xác suất | Reliability diagram khái niệm; Platt: P = σ(a + b·score); Brier và ECE đọc thế nào | `pgfplots` (dữ liệu minh hoạ tổng hợp, ghi rõ) | Platt 1999 (**chưa có** trong `references.bib`, cần thêm); `tab-cal-*` | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |
| 3.11 | Bảng thuật ngữ sinh học | Degron, E3, PSI, ΔPSI, tile, saturation, scanning, WT, reporter, FACS bin, cụm cov80… mỗi mục một câu theo nghĩa **trong đề tài** | bảng `longtable` | — | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18.md` |

**Nghiệm thu chương:** mỗi hình được dẫn trong thân bài trước hoặc cùng trang; Ch.2 không thêm claim mới về
kết quả; Q-5 đã đối chiếu code cho 3.6–3.8 (ghi file/hàm trong comment); ảnh render ở cỡ đọc được không có chữ
chồng.

---

## 4. Chương 3A — Thiết kế phương pháp nghiên cứu · đợt 1

| # | Việc | Chi tiết | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- |
| 4.1 | Tách mạch | Gom §3.4 *Research Progress and Data Evolution*, §3.5 *Method and Model Design*, `campaign-methods`, `prioritization-methods` và phần refit của `transfer-refit` vào phần 3A, đứng trước phần ứng dụng (theo D-R1) | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 4.2 | Sơ đồ quy trình nghiên cứu tổng thể | Nguồn (Zhang 2023, Voutsinos 2026, …) → dựng nhãn/QC → split W/T theo nhóm → arm B/D/E → họ model (ridge W5, frozen pLM, CNN/mCNN, LoRA) → OOF + calibration → refit cuối → chấm T một lần → model card → ứng dụng. Ghi rõ mốc **khoá protocol trước khi xem T** | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 4.3 | Sơ đồ kiến trúc LoRA-D đầy đủ | Đầu vào (tile WT + mutant), ESM2-35M với adapter, đặc trưng, head, ensemble 3 seed, calibrator 3 lớp; ghi kích thước tensor; khớp `model-card.json` và code (Q-5) | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 4.4 | Sơ đồ thiết kế thí nghiệm | Ma trận câu hỏi → so sánh ghép cặp → khoảng tin cậy (Bonferroni, bootstrap cụm); giúp đọc Ch.4A | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 4.5 | Viết theo khuôn "mục đích → luồng → kết quả trỏ Ch.4 → giới hạn" (học T3) | Mỗi thí nghiệm chính một đoạn ngắn; chi tiết vận hành (runner, checkpoint) chuyển Phụ lục A §campaign | 1 ngày | [x] 18/11 — `report/report-validation-2026-11-18-wave2.md` |

---

## 5. Chương 3B — Ứng dụng: chỉ tính năng chính · đợt 1

Chỉ đào sâu **5 tính năng mang luận văn** (đang có ở `sec:app-features`). Mỗi tính năng theo cùng khuôn:
mục đích/người dùng → luồng → quy tắc khoa học phải tôn trọng → bằng chứng (test/số đo) → ảnh chụp.

| # | Tính năng | Bổ sung | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- |
| 5.1 | Ma trận hiệu ứng + footprint | Sơ đồ luồng riêng: nhập → chuẩn hoá → cổng miền → chấm 532 ô → hiệu chuẩn → hiển thị (cảnh báo trước số) | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 5.2 | Cổng miền hai tầng R3 | Sơ đồ quyết định: tầng 1 (PSI đo) / tầng 2 (PSI dự đoán) → σ(…) → in/borderline/out → từ chối/override có ghi lại | 0,5 ngày | [-] 18/11 — bỏ theo yêu cầu của Trọng; cổng đã mô tả đủ bằng chữ |
| 5.3 | Xếp hạng, shortlist, panel top-k | Nối với kết quả replay ngân sách cố định ở Ch.4A; quy tắc chỉ xếp hạng trong một tile | 0,25 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 5.4 | Job bền (batch, cả protein) | Giữ sơ đồ sequence/state đã có (thuộc tính năng, không phải sơ đồ tổng thể); thêm hình chia tile bước 23 | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 5.5 | Provenance, export, import/so sánh | Giữ sơ đồ import–comparison; nêu ba quy tắc bắt buộc (không train lại, chỉ so endpoint tương thích, missing không thành 0) | 0,25 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |
| 5.6 | **Đóng băng sơ đồ tổng thể** | Use case tổng thể (Hình 3.1), kiến trúc/triển khai, CDM/LDM/PDM (bảng 19 bảng), §Local Execution View: giữ nguyên, thêm comment `% FROZEN until plan-system G-SYS` trong nguồn, không đầu tư thêm | 0,1 ngày | [x] 18/11 — `report/report-validation-2026-11-18-ch3.md` |

---

## 6. Đợt 3 — cập nhật sau khi hoàn thành hệ thống (cổng G-SYS)

**Cổng G-SYS:** [plan-system.md](plan-system.md) đạt mốc nghiệm thu của đợt được chọn đưa vào luận văn
(`system/app/acceptance-system-<ngày>.json` tồn tại). Trước cổng, không làm các mục dưới đây.

**Cập nhật 22/11/2026:** ba biên bản `acceptance-system-2026-11-18{,b,c}.json` đã tồn tại, nên cổng theo nghĩa
đen đã mở; nhưng **Trọng chốt "đợi hoàn thành hệ thống"** (P-7), không chốt phiên bản trung gian. Vì vậy cả §6
và P-8 nằm lại cho tới khi plan-system xong. Phần chưa có trong bản nộp hiện tại được trình bày như **phạm vi**
và **Future Work**, không mô tả như tính năng đã có.

| # | Việc | Chi tiết | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- |
| 6.1 | Use case tổng thể | Vẽ lại từ SRS mới (thêm use case của plan-system: chọn model, so sánh, báo cáo…; **30/11: ba actor Khách / Nhà nghiên cứu / Quản trị viên, UC-14…19**) | 0,5 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.2 | Kiến trúc hệ thống và triển khai | Từ `docker-compose.yml` và code thực tế; có thể theo kiểu C4 container như T2 | 1 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.3 | CDM/LDM/PDM | Chạy lại `dump_app_schema.py` → `build_app_assets.py`; migration mới `0005`…`0012` (0012 = bảng tài khoản) | 0,5 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.4 | Chương 1 đặc tả | Cập nhật use case/FR/NFR theo SRS mới; FR-20 giữ trạng thái retired | 1 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.5 | Ch.4B số test và hiệu năng | Generator đọc biên bản `acceptance-system-<ngày>.json` mới; giữ nguyên số cũ nếu đợt hệ thống không đổi chúng | 0,5 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.6 | Tính năng mới đủ quan trọng | Chỉ thêm vào 3B nếu là tính năng chính (ví dụ 1.3 phân tán seed, 2.1 footprint cấp protein); còn lại một dòng trong bảng chức năng | 1 ngày | [~] 30/11b — 18 dòng mới trong bảng chức năng; chưa đào sâu phân tán seed / footprint cấp protein (chờ Trọng) |
| 6.7 | Phụ lục A | Chụp lại ảnh bằng `e2e/screenshots.spec.ts` trên **bản sao** DB; cập nhật hướng dẫn | 0,5 ngày | [~] 30/11c — Phụ lục A thêm bước tài khoản + cấu hình công khai, 3 ảnh tài khoản (mock); ảnh kết quả/job/model card DOME chụp lại trên bản sao CSDL (pg_dump → project riêng), thêm Hình A.3 seed spread + footprint cấp protein; còn ảnh quản trị người dùng |
| 6.8 | *(30/11, khối D)* Kiến trúc triển khai hai profile | Bản local loopback (giữ nguyên) và profile `public`: Caddy TLS → nginx → API/worker → PostgreSQL, admin chỉ qua SSH tunnel, chỉ 80/443. Nguồn: `system/app/compose.public.yml`, `deploy/Caddyfile`, `system/DEPLOY.md`. Ghi rõ **chưa triển khai** | 0,5 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.9 | *(30/11)* Mô hình quyền và kiểm quyền ở API | Bảng actor × tài nguyên (SRS §3 "Access model"); sơ đồ luồng một request: quy tắc route → phiên → truy vấn lọc theo thành viên → 401/403/404/handler; vòng đời tài khoản (pending → active → locked/deleting, xác minh, quét 25/30 ngày) | 1 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.10 | *(30/11)* Kiểm thử bảo mật trong Ch.4B | AUTH-01…15, RBAC-01…13 (ma trận 79 route × 7 actor), SEC-06/07, PUB-01; kết quả rà bảo mật (2 lỗi sửa + 1 lỗi do e2e bắt) mô tả theo khái niệm (Q-12); số qua generator đọc `acceptance-system-2026-11-30b.json` | 0,5 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |
| 6.11 | *(30/11)* Future Work và giới hạn | Bỏ "accounts" khỏi Future Work; giữ **triển khai công khai thật** (đo trên ARM, TLS/e-mail thật, khôi phục trên máy mới) và đăng nhập cho CLI ở Future Work | 0,25 ngày | [x] 30/11b — `report/report-validation-2026-11-30.md` |

---

## 7. Chương 4A, mở đầu, kết luận, phần đầu · đợt 2

| # | Việc | Chi tiết | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- |
| 7.1 | Ch.4A theo câu hỏi nghiên cứu | Xếp lại kết quả theo câu hỏi (độ phủ nhãn, biểu diễn, LoRA, hiệu chuẩn, ưu tiên hoá, chuyển nguồn T); mỗi mục mở bằng câu trả lời ngắn có nhãn bằng chứng | 2 ngày | [x] 22/11b — xong qua RS-5: Part A xếp thành RQ1–RQ6 (phương án A), mỗi mục mở bằng câu trả lời ngắn in đậm; kiểm 913 dòng nội dung, 0 dòng mất |
| 7.2 | Giảm bảng trong mạch chính | Mục tiêu đề xuất: Ch.4 ≤ 30 bảng; bảng seed/epoch/inventory/kiểm tra phụ chuyển Phụ lục B; ưu tiên hình cho kết quả chính | 1,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-wave2.md` |
| 7.3 | Mở đầu (Part 1) | Mục tiêu, phạm vi, đóng góp khớp đúng những gì Ch.3/Ch.4 chứng minh; bỏ chữ "progress report" khi bản nộp chính thức | 0,5 ngày | [x] 22/11 — xong qua RS-3: ba tiêu đề mới, §Contributions gồm bảy đóng góp mỗi cái trỏ một mục chứng minh, hết chữ "progress report" |
| 7.4 | Kết luận (Part 3) | Đóng góp, giới hạn L1–L10, hướng phát triển (gồm nhóm 6 của plan-system) | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-wave2.md` |
| 7.5 | Metadata (D-2) | `\ThesisDate`, `\DefenseDate`, hội đồng | 0,1 ngày | [x] 22/11d — `\ThesisDate{12/2026}`; **30/11: Trọng chốt ngày báo cáo 15/12/2026** → `\DefenseDate{December 15, 2026}` (dòng *Reporting date* trang xác nhận chỉnh sửa); hội đồng và ngày ký vẫn là dòng chấm điền tay. Nếu có tên hội đồng trước khi in thì chỉ thay bốn macro trong `config/metadata.tex` |
| 7.6 | Abstract/Tóm tắt bản cuối | Viết lại sau 7.1–7.4; mỗi bản một trang | 0,5 ngày | [x] 22/11 — viết lại cả hai (bỏ mốc bằng chứng, bỏ câu về người quyết định); lần dựng đầu dòng *Keywords* tràn sang trang sau nên đã rút gọn, nay **mỗi bản đúng một trang**; rà lại ở RS-9 |
| 7.7 | Danh mục thuật ngữ và tài liệu tham khảo | Bổ sung thuật ngữ từ 3.11; kiểm mọi nguồn trích trong chú thích hình có trong `references.bib` | 0,5 ngày | [x] 18/11 — `report/report-validation-2026-11-18-wave2.md` |

---

## 7b. Rà soát toàn văn để chuyển sang bản nộp — 22/11/2026

Yêu cầu của Trọng ngày 22/11/2026: luận văn chuyển từ **báo cáo tiến độ** sang **bản hoàn thiện để nộp**. Mục này rà
lại toàn bộ nội dung và cách trình bày theo Q-1…Q-12. Không đổi số liệu, kết quả âm hay giới hạn bằng chứng (Q-2);
chỉ đổi cách viết, cấu trúc và phần hành chính.

### 7b.1 Kiểm kê ban đầu (đếm trên nguồn ngày 22/11, bỏ comment `%`)

> Đây là **ảnh chụp trước khi sửa**, giữ nguyên để đối chiếu. Số cuối cùng sau ba đợt rà soát:
> `check_submission_text.py` **0 chỗ chặn** (xem §12 và biên bản 22/11d). Tệp
> `sections/research-progress.tex` nhắc trong bảng nay đã đổi tên thành `sections/design-rationale.tex`.

| Nhóm | Hiện trạng | Vị trí chính |
| --- | --- | --- |
| Thẻ `[PENDING]` nguyên văn | **0** | — |
| Placeholder hành chính | `\ThesisDate{[MM/YYYY]}`, `\DefenseDate{[Month DD, YYYY]}`, 3 × `\CommitteeMember…{[Name], Ph.D.}`, `\SigningDate` để chấm | `config/metadata.tex` |
| Văn phong "báo cáo tiến độ" | Mục *Research Progress Status* riêng; "progress report"/"Progress Cutoff"/"evidence cutoff"/"this report" ở Abstract, Introduction (*Research Questions Organising This Progress Report*, *Structure and Status of This Report*), §question-assessment, Conclusion (*Provisional Findings at the Progress Cutoff*, *Priorities for the Next Research Phase*) | `frontmatter/research-status.tex`, `abstract.tex`, `introduction.tex`, `conclusion.tex`, `sections/question-assessment.tex` |
| Trạng thái "pending/open" trong thân bài | Nguồn ngoài và cấu trúc "remain pending"; GVHD "has not yet recorded"; tiểu mục *Remaining Evaluation* | `conclusion.tex:82`, Phụ lục A (dòng ~153, ~180), `abstract*.tex`, Ch.4 |
| Ngày thực hiện (Q-11) | Khoảng **50** lần trong thân bài + 7 trong `tab-app-tests`, 1 trong `app-numbers`; nhiều nhất Ch.4 (16), Phụ lục A (4), Ch.3, Introduction, các `sections/*` | toàn văn |
| Tham chiếu mã/phiên (Q-12) | Phụ lục A §*Offline Research Campaign Workflow*: `run-local.cmd`, `pause-local.cmd`, `analyze-local-output.py`, `research/output-review-2026-11-06/audit.py`, "session"; `cnn2w1` ở Ch.4; "Kaggle" 16, "Windows" 6, "runner" 13, "checkpoint" 26 lần; mã giới hạn "(L1)…(L10)" 8 lần; endpoint/bảng CSDL trong văn xuôi Ch.3 | Phụ lục A, Ch.3, Ch.4, `transfer-refit`, `tab-app-tests`, `transfer-numbers` |
| Mạch theo thời gian | §*Research Progress and Data Evolution* kể lại các giai đoạn; Ch.4A giữ thứ tự thời gian (7.1 `[~]`) | `sections/research-progress.tex`, Ch.4 |

### 7b.2 Xử lý từng nội dung pending — đề xuất

| # | Nội dung pending | Đề xuất xử lý | Cần ai | Trạng thái |
| --- | --- | --- | --- | --- |
| P-1 | Metadata bìa, ngày bảo vệ, hội đồng, ngày ký | Giữ placeholder đến khi có D-2 (7.5), **không tự điền**. Thêm vào kiểm tra cuối một bước quét PDF tìm `[MM/YYYY]`, `[Name]`, `[Month` để chặn nộp nhầm | Trọng (D-2) | [x] 22/11d — `\ThesisDate{12/2026}`; **22/11: Trọng chốt giữ trang xác nhận chỉnh sửa và điền tay**, nên ngày bảo vệ + ba thành viên hội đồng đổi thành dòng chấm (`\DottedField`) cùng kiểu `\SigningDate`. RS-1 còn **0 chỗ chặn** |
| P-2 | Mục *Research Progress Status* ở phần đầu | **Bỏ khỏi `main.tex`** ở bản nộp. Ranh giới bằng chứng trong đó đã có ở Ch.4 *Discussion* và Conclusion *Limitations*; rà lại để không mất ý nào (W/T/benchmark 91 peptide là ba câu hỏi khác nhau; ba seed không phải ba tập test; T không độc lập) | Claude | [x] 22/11 — bỏ khỏi `main.tex`, tệp giữ làm lịch sử có ghi chú RETIRED; ba ý đã được viết lại trong Conclusion §Limitations và Ch.4 §*What the Results Do Not Cover* |
| P-3 | "Reviewed external-source and structure inputs remain pending" | Viết lại thành **giới hạn phạm vi** (chưa đánh giá trên nguồn ngoài đã review và đặc trưng cấu trúc) ở Limitations, và thành một hướng ở Future Work. Phụ lục A bỏ mô tả trạng thái hàng đợi | Claude | [x] 22/11 — Conclusion §Limitations + §Future Work; `campaign-results` và Phụ lục A đã bỏ mô tả trạng thái hàng đợi |
| P-4 | "GVHD chưa ghi nhận" quyết định đóng mục tiêu development | Quy trình quyết định nội bộ không thuộc nội dung khoa học. **Đề xuất:** bỏ câu về người quyết định khỏi Abstract/Tóm tắt/Conclusion; chỉ giữ claim đúng phạm vi D-4 kèm giới hạn. Nếu GVHD xác nhận trước khi nộp thì có thể viết "the development-scope objective was met" | Trọng chọn (D-R2) | [x] 22/11 — bỏ câu về người quyết định ở Abstract, Tóm tắt, Introduction §Contributions, Conclusion và Ch.4 §*What this permits to be claimed*; thay bằng "within the development scope, the evidence supports …, subject to ten recorded limitations" (giữ `development_not_gate_closure`, Q-2) |
| P-5 | Tiểu mục *Remaining Evaluation*, *Priorities for the Next Research Phase*, *Contributions Achieved and Still Expected* | Đổi thành **Future Work** và **Contributions**. Việc chưa làm được trình bày như hướng phát triển hoặc giới hạn, không phải danh sách việc còn nợ | Claude | [x] 22/11 — *Remaining Evaluation* → Ch.4 §*What the Results Do Not Cover* (4 ranh giới) + Conclusion §*Future Work* (4 đoạn, không mất mục nào); *Priorities…* → §*Future Work*; *Contributions Achieved and Still Expected* → §*Contributions*, mỗi đóng góp trỏ mục chứng minh |
| P-6 | Biểu mẫu nhận xét GVHD, xác nhận chỉnh sửa, cam đoan | Giữ trống theo mẫu Khoa (điền tay khi bảo vệ). Đối chiếu `guideline-thesis/` xem bản nộp có cần ký trước không | Trọng | [x] 22/11d — thứ tự phần đầu **khớp bản gốc** `reportTemplate/main.tex`; bốn trang cần ký tay: nhận xét GVHD, lời cảm ơn, cam đoan, xác nhận chỉnh sửa |
| P-7 | Đợt 3 (6.1–6.7) chờ G-SYS; ảnh mới 06b/07b/08b của hệ thống | Chốt **phiên bản hệ thống đưa vào luận văn**. **22/11: Trọng chốt "đợi hoàn thành hệ thống"** — không chốt phiên bản trung gian, nên §6 và phần hệ thống của RS-6 nằm lại đến khi plan-system xong. Phần chưa xong → Future Work, không mô tả như tính năng đã có | Trọng (mốc chốt) | [-] chờ hệ thống |
| P-8 | Use case chỉ có actor *Researcher*; phạm vi "một người vận hành, không tài khoản" | Nếu plan-system nhóm 9 (phân quyền) được làm trước hạn nộp: cập nhật sơ đồ use case, đặc tả UC (actor Khách, Nhà nghiên cứu, Quản trị viên), NFR bảo mật, PDM và test case → gộp vào 6.1/6.4. Nếu không: giữ phạm vi local, đưa triển khai + phân quyền vào Future Work | Theo D-S1 (plan-system) | [x] 30/11b — use case ba actor, UC-14…19, bảng mô hình quyền, NFR/ràng buộc, PDM, kiểm thử bảo mật (`report/report-validation-2026-11-30.md`). Trước đó: **mở 30/11 — D-S1 = CÓ**, làm cùng 6.1/6.4 (giữ phạm vi local là cấu hình chuẩn; bản công khai chưa triển khai). Trước đó: [-] chờ hệ thống (P-7). Hiện bản nộp giữ phạm vi local: Ch.3B nói rõ một người vận hành, không tài khoản, là **quyết định phạm vi** chứ không phải tính năng thiếu; triển khai và phân quyền nằm ở Future Work |
| P-9 | Abstract/Tóm tắt bản cuối (7.6), mở đầu (7.3) | Viết lại sau P-2…P-5 và RS-2…RS-6, không còn "evidence cutoff"/"progress"; mỗi bản một trang | Claude | [x] 22/11c — Abstract, Tóm tắt và Introduction viết lại ở đợt 1, rà lại trong RS-9; mỗi bản đúng một trang, không còn "evidence cutoff"/"progress" |

### 7b.3 Quy tắc cần quyết định

| # | Câu hỏi | Đề xuất |
| --- | --- | --- |
| D-R2 | Có nhắc việc tác giả/GVHD quyết định đóng mục tiêu development trong luận văn không (P-4)? | Không nhắc; chỉ nêu claim và giới hạn. **22/11: Trọng cho bỏ câu đó trước; D-R2 (có nhắc lại hay không khi GVHD ghi nhận) quyết định sau** |
| D-R3 | Ngoại lệ của Q-12: lệnh cài đặt trong Phụ lục A và tên endpoint/bảng trong bảng thiết kế Ch.3 có được giữ không? | **✅ 22/11: giữ** hướng dẫn cài đặt và đặc tả thiết kế, bỏ khỏi văn xuôi; §*Offline Research Campaign Workflow* **rút gọn** (theo yêu cầu của Trọng) thành §*Reproducing the Research Results* ở mức khái niệm |
| D-R4 | Ch.4A xếp lại theo câu hỏi nghiên cứu (7.1) thay cho thứ tự thời gian? | **✅ 22/11: có**, và Trọng chốt **phương án A** cho bộ câu hỏi: giữ số RQ1–RQ4, đổi tên RQ3 → *Cross-endpoint pre-training*, tách RQ5 cũ thành RQ5 *Generalisation…* + RQ6 *Calibration and decision utility* ([rq-structure-decision-2026-11-22.md](report/rq-structure-decision-2026-11-22.md)). §*Research Progress and Data Evolution* đã rút thành *Design Rationale* |
| D-2 | Ngày trên bìa, ngày bảo vệ, hội đồng, ngày ký | **✅ 22/11: `\ThesisDate` = 12/2026** (chưa xác định ngày); **giữ trang *Thesis Revision Confirmation* trong bản nộp và điền tay** — ngày bảo vệ và ba thành viên hội đồng là dòng chấm `\DottedField`, không còn placeholder ngoặc vuông |
| P-7 | Phiên bản hệ thống nào được đưa vào luận văn | **✅ 22/11: đợi hoàn thành hệ thống**, không chốt bản trung gian dù ba biên bản `acceptance-system-2026-11-18*` đã có. §6 và P-8 nằm lại; phần chưa có được viết như phạm vi và Future Work |

**Tất cả quyết định của ngày 22/11 nằm trong bảng này; D-R2 là mục duy nhất còn mở và không chặn việc gì —
văn bản hiện tại đã không nhắc tới người quyết định.**

### 7b.4 Gói việc rà soát

| # | Việc | Chi tiết | Tiêu chí nghiệm thu | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| RS-1 | Kiểm kê tự động | Script `report/scripts/check_submission_text.py` (chỉ đọc): quét nguồn bỏ comment và văn bản PDF tìm ngày tháng, đường dẫn/tên tệp, hash, từ khoá tiến độ, placeholder; xuất `tệp:dòng` + ngoại lệ được phép trong `scripts/submission-text-allowlist.json` | Chạy được trên cả hai bản PDF; danh sách ngoại lệ ghi trong biên bản | 0,5 ngày | [x] 22/11 — 4 nhóm quy tắc, 2 mức (chặn/cảnh báo), khớp theo tệp + ngữ cảnh; `--pdf` quét cả hai bản; đầu vào 230 chặn → còn 67 sau đợt này |
| RS-2 | Phần đầu | P-2 bỏ *Research Progress Status*; Abstract/Tóm tắt viết lại (P-9); kiểm thứ tự trang theo mẫu Khoa | Không còn "progress"/"cutoff"; mỗi bản tóm tắt một trang | 0,5 ngày | [x] 22/11 — bỏ trang progress status; Abstract/Tóm tắt viết lại, **mỗi bản đúng một trang** (lần đầu bị tràn dòng Keywords sang trang 2, đã rút gọn); thứ tự trang phần đầu chờ P-6 |
| RS-3 | Introduction | Đổi tiêu đề *Research Questions Organising This Progress Report* → *Research Questions*; *Contributions Achieved and Still Expected* → *Contributions*; *Structure and Status of This Report* → *Thesis Organisation*; mục tiêu, phạm vi, đóng góp khớp đúng những gì Ch.3/Ch.4 chứng minh (7.3) | Mỗi đóng góp trỏ tới mục chứng minh | 0,5 ngày | [x] 22/11 — ba tiêu đề đã đổi; §Contributions viết lại, **7 đóng góp mỗi cái trỏ một mục**; §Thesis Organisation bỏ "status"; bỏ ngày nghiệm thu và mã đề tài khỏi phạm vi. Nội dung danh sách RQ chờ quyết định phương án |
| RS-4 | Ch.3A | D-R4: rút §*Research Progress and Data Evolution* thành lý do thiết kế; bỏ ngày (Q-11), "Kaggle/Windows/runner" khi không cần (Q-12); giữ khuôn mục đích → luồng → kết quả → giới hạn | Không còn kể theo mốc thời gian | 1 ngày | [x] 22/11b — tệp đổi tên `research-progress.tex` → `design-rationale.tex`, mục thành **Design Rationale**; Bảng 3.1 cột *Stage* → *Design step*, bỏ cả 9 mốc ngày và mọi mã nội bộ, thêm dòng refit khoá; thêm tiểu mục *What Was Fixed in Advance and What Was Exploratory* |
| RS-5 | Ch.4A | Hoàn tất 7.1 theo câu hỏi nghiên cứu; *Remaining Evaluation* → chuyển Future Work (P-5); thay "(L1)…(L10)" bằng câu giới hạn đầy đủ; bỏ `cnn2w1` và tên nội bộ; giữ kết quả âm gt5/Koren | Mỗi mục mở bằng câu trả lời ngắn; số liệu không đổi (so macro trước/sau) | 2 ngày | [x] 22/11b — Part A xếp lại thành 7 tệp mục (`evaluation-setup`, `rq1`…`rq6`), mỗi mục mở bằng câu trả lời ngắn; kiểm **913 dòng nội dung, 0 dòng mất**; bảng tổng hợp 6 dòng; bỏ hết mã G2/E2/P0/P1/P3/R0/R6 kể cả trong generator; giữ gt5 + Koren |
| RS-6 | Ch.3B, Ch.4B, Ch.1 | Bỏ ngày nghiệm thu khỏi văn xuôi và `tab-app-tests` (thay bằng "first release"); endpoint/bảng chỉ trong bảng thiết kế (D-R3); actor theo P-8 | RS-1 không báo lỗi ở các tệp này | 1 ngày | [x] 22/11 cho phần không chờ hệ thống — `build_app_assets.py` bỏ cột Date và tên tệp test; Ch.1/Ch.3B/Ch.4B dùng "the agreed scope"/"the acceptance run of the first release"; RS-1 sạch ở các tệp này. **Actor (P-8) chờ hệ thống** |
| RS-7 | Conclusion | *Provisional Findings at the Progress Cutoff* → *Findings*/*Contributions*; *Priorities for the Next Research Phase* → *Future Work*; Limitations giữ đủ 10 giới hạn bằng lời | Không còn "provisional"/"next phase" | 0,5 ngày | [x] 22/11 — *Findings*, *Limitations and Challenges* (thêm câu ba tập dữ liệu khác nhau + ba seed một partition), *Future Work* 4 đoạn gồm cả hướng của Ch.4 cũ và nhóm ngoài phạm vi |
| RS-8 | Phụ lục | A: giữ cài đặt + hướng dẫn dùng; xử lý §*Offline Research Campaign Workflow* theo D-R3. B: *Source Code and Data Availability* giữ mức khái niệm, không tên tệp | RS-1 sạch trừ ngoại lệ đã duyệt | 0,5 ngày | [x] 22/11b — §*Offline Research Campaign Workflow* → §*Reproducing the Research Results* (2 đoạn khái niệm, bỏ lệnh `.cmd`, tên script, "session", mốc 633 job); B giữ mức khái niệm; thư mục hình `campaign-2026-11-06` → `campaign`; Hình A.6 **vẽ lại bằng TikZ** (`assets/figures/campaign-lineage.tex`) ở đợt 22/11b: bỏ "Kaggle" và "Still required" trong ảnh, số 633 lấy từ macro |
| RS-9 | Đọc toàn văn và kiểm cuối | Đọc liền một lượt (sau 8.1) để bắt câu lặp, câu kiểu nhật ký, thuật ngữ không thống nhất; chạy RS-1 + quét placeholder (P-1) trước 8.2/8.3 | 0 vi phạm Q-11/Q-12 ngoài ngoại lệ; placeholder chỉ còn khi chưa có D-2 | 1 ngày | [x] 22/11c — `chktex` + quét trùng câu (1.894 câu, **0 trùng**) + quét thuật ngữ/văn phong; sửa 39 chỗ khoảng trắng cuối câu, lỗi "Tile Tile" ở bảng thuật ngữ, hai mục trùng tên "Design Rationale", câu trạng thái cũ ở Ch.1, câu P-4 sót ở Ch.3B, dẫn hồ sơ/phiên bản nội bộ (SRS, deviation record, scope v0.2, v3, runner), 4 câu nhật ký và 6 cặp thuật ngữ. Biên bản `report/report-validation-2026-11-22c.md` |

Thứ tự: RS-1 → (D-R2, D-R3, D-R4) → RS-2…RS-8 → 8.1 → RS-9 → 8.2 → 8.3. Kết thúc bằng biên bản **mới**
`report/report-validation-<ngày>.{md,json}` (Q-8), ghi rõ đây là kiểm hình thức, không phải nghiệm thu nghiên cứu.

---

## 8. Hình thức, ngôn ngữ, bàn giao

| # | Việc | Chi tiết | Ước lượng | Trạng thái |
| --- | --- | --- | --- | --- |
| 8.1 | Rà ngôn ngữ tiếng Anh | Thống nhất thuật ngữ (tile/window, arm, recipe); bỏ câu lặp và câu mang tính nhật ký ("this review", ngày tháng không cần thiết) | 2 ngày | [x] 22/11c — gộp vào RS-9: prototype→application, runner→research implementation, pre-training/pre-trained/dataset/fixed-in-advance thống nhất; tile vs window giữ theo định nghĩa ở bảng thuật ngữ |
| 8.2 | Rà bố cục cuối | Một mặt và hai mặt; trang có hình/bảng và trang liền kề; khoảng trống > 1/3 phải có lý do | 0,5 ngày | [x] 22/11d — `check_layout.py` trên bản dựng cuối: **0 chặn** (0 chữ ngoài lề, 0 float cắt đoạn); 24 cảnh báo khoảng trống = 12 trang × 2 bản, **tất cả** là biểu mẫu một trang hoặc trang cuối trước ranh giới `\clearpage` bắt buộc của mẫu Khoa |
| 8.3 | Biên bản validation cuối | `report/report-validation-<ngày>.{md,json}`, hash PDF | 0,25 ngày | [x] 22/11d — `report/report-validation-2026-11-22d.{md,json}` kèm hash cả ba PDF; bổ sung `.json` còn thiếu cho biên bản 22/11 |
| 8.4 | Đồng bộ tên trên slide (3.7 cũ) | Chỉ khi Trọng yêu cầu làm nhánh 4 (Q-10) | — | [ ] |

---

## 8b. Phản hồi trực quan và bố cục — 18/11/2026

Yêu cầu của Trọng ngày 18/11/2026 sau khi xem bản dựng đợt 1–2. Mục **V-3 mở ngoại lệ cho Q-6**: sơ đồ kiến trúc
tổng thể được làm lại ngay theo yêu cầu, không chờ G-SYS. Khi plan-system thêm thành phần mới, sơ đồ vẫn cập nhật
lại ở đợt 3 (6.2).

| # | Việc | Chi tiết | Tiêu chí nghiệm thu | Trạng thái |
| --- | --- | --- | --- | --- |
| V-1 | Trực quan hoá các khối chữ | (a) khối *Bounds* của Hình 2.5 → trục PSI 1–6 có PSI(WT) và đoạn ΔPSI khả dĩ; (b) khối *Thousands of cells…* của Hình 2.9 → minh hoạ ô so với nhóm và phép bootstrap theo nhóm; (c) Hình 3.1 → mỗi bước có biểu tượng (dữ liệu, ống nghiệm/đọc trình tự, cụm, mô hình, khoá, hộp model, ứng dụng); (d) Hình 3.2 → ma trận câu hỏi × yếu tố có biểu tượng "thay đổi/giữ cố định" | Ý chính đọc được từ hình, không chỉ từ chữ; không chồng chữ | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |
| V-2 | Vẽ lại Hình 3.3 (lỗi thời) | `nested-evaluation.pdf` (06/11, ghi "T chỉ đánh giá W5-D") → TikZ theo style chung; thêm nhánh refit LoRA-D chấm T một lần (17/11) | Khớp `EXECUTION-PROTOCOL.md` và `PROTOCOL.md` refit; nhãn `fig:campaign-nested` giữ nguyên | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |
| V-3 | Sơ đồ kiến trúc hệ thống chi tiết | Làm lại Hình kiến trúc: trình duyệt, nginx, API, worker, PostgreSQL/SQLite, volume, ETL, model registry (npz + LoRA-D), cổng R3, nguồn tham chiếu; **logo công nghệ** (React, Vite, nginx, FastAPI, Python, PostgreSQL, SQLite, Docker, PyTorch) vẽ từ dữ liệu SVG của Simple Icons (CC0) bằng TikZ `svg.path`; chú thích ghi logo là nhãn hiệu của chủ sở hữu | Khớp `docker-compose.yml` và code; vector; không chồng chữ | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |
| V-4 | Sửa chữ chồng và mũi tên nhỏ | Hình 3.8 (trạng thái job/item) và mọi sơ đồ TikZ cũ của Chương 3; đầu mũi tên chung ≥ 2,2 mm | Xem ảnh render từng hình ở cỡ đọc được | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |
| V-5 | Hình/bảng cắt ngang đoạn văn | Kiểm tự động bằng toạ độ dòng (`pdftotext -bbox-layout`): float nằm giữa hai phần của cùng một đoạn, trong trang hoặc qua ranh giới trang. Sửa bằng vị trí float trong nguồn, kích thước, hoặc chính sách float chung; không dùng `[H]` hàng loạt | 0 chỗ cắt đoạn còn lại, hoặc mỗi chỗ còn lại có lý do ghi trong biên bản | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |
| V-6 | Bảng tràn lề | Kiểm tự động mực ngoài vùng chữ (lề trái 3,5 cm, phải 2 cm) ở cả hai bản. Lần kiểm đầu: chỉ Bảng 4.29 (bộ test) tràn → chuyển sang `tabularx` có cột xuống dòng | 0 trang có mực ngoài vùng chữ, trừ bìa | [x] 18/11 — `report/report-validation-2026-11-18-visual.md` |

## 9. Tổng quan thứ tự và ước lượng

| Đợt | Mục | Ước lượng | Mốc | Trạng thái 19/11 |
| --- | --- | --- | --- | --- |
| **Đợt 1 — ngay** | 1.3 (D-R1), 2.0, 3.1–3.11, 4.1–4.5, 5.1–5.6 | ≈ 17 ngày | Ch.2 đủ hình; Ch.3 tách mạch; tính năng chính hoàn chỉnh | [x] xong 18/11; 5.2 `[-]` |
| **Đợt 2** | 7.1–7.4, 7.6, 7.7, 8.1 | ≈ 8 ngày | Mạch nghiên cứu gọn; mở đầu/kết luận khớp | [x] 22/11c — 7.2/7.4/7.7 xong 18/11; 7.1 qua RS-5, 7.3 qua RS-3, 7.6 qua P-9, 8.1 qua RS-9 |
| **Đợt 3 — sau khi xong hệ thống** | 6.1–6.7 (+ P-8) | ≈ 5 ngày | Phần hệ thống tổng thể cập nhật một lần | [ ] **chờ hoàn thành hệ thống** (P-7, 22/11); kiến trúc đã làm sớm ở V-3 |
| **Rà soát bản nộp** *(22/11)* | §7b: P-1…P-9, RS-1…RS-9 | ≈ 7,5 ngày | Không còn văn phong tiến độ; Q-11/Q-12 sạch | [x] 22/11c — **RS-1…RS-9 xong** (RS-6 trừ phần hệ thống, P-7/P-8 chờ hệ thống); RS-1 còn 4 chỗ chặn = placeholder chờ D-2 |
| Hoàn tất | 7.5, 8.2, 8.3 | ≈ 1 ngày | Bản nộp | [x] 22/11d — 7.5 xong (ngày bảo vệ/hội đồng điền tay), 8.2 và 8.3 chạy trên bản dựng cuối |

**Thứ tự cho phần việc còn lại: xem [§9b](#9b-thứ-tự-thực-hiện-tiếp-theo--chốt-22112026).**

**Tổng ≈ 31 ngày làm việc.** Đợt 1 có thể chạy song song với đợt 1 của plan-system, vì hai phần không chạm
cùng tệp. Nếu deadline gần: giữ 3.2, 3.4, 3.5, 3.7, 4.2, 4.3, 5.1–5.6 và 7.6; các hình còn lại của Ch.2 thay
bằng đoạn văn.

```text
D-R1 ──> 4.1 tách mạch ──> 4.2–4.5 ──> 7.1 Ch.4A theo câu hỏi ──> 7.3/7.4 ──> 7.6 Abstract cuối
2.0 style ──> 3.1–3.10 hình Ch.2 ──> 7.7 thuật ngữ/tham khảo
5.1–5.5 tính năng chính        G-SYS (plan-system) ──> 6.1–6.7
                                     D-2 ──> 7.5 ──> 8.2/8.3
```

---

## 9b. Thứ tự thực hiện tiếp theo — chốt 22/11/2026

Sau khi §7b và §8 đóng, phần còn lại của báo cáo gần như chỉ phụ thuộc hệ thống. Mục này ghi thứ tự đã thống
nhất với Trọng ngày 22/11.

**Con số quyết định cách xếp thứ tự:** luận văn đang mô tả **bản phát hành đầu** — 19 bảng, **4 migration** —
trong khi ứng dụng đã có **8 migration** (0005 seed spread, 0006 model comparison, 0007 worker heartbeat,
0008 job priority). Khoảng cách rộng thêm sau mỗi đợt hệ thống, và §6 phải làm lại **nguyên lô** mỗi lần.
Vì vậy câu hỏi không phải "làm §6 khi nào" mà **"đóng băng hệ thống ở đâu"**.

```text
D-S1 ─┬─ KHÔNG ─> 7.5 (kiểm tay + ảnh chuẩn) ─> nghiệm thu chốt ─> §6 một lượt (~5 ngày) ─> nộp
      └─ CÓ ────> 9.1–9.4 tài khoản ─> 8.3–8.6 triển khai ─> 9.7 ─> P-8 ─> §6 ─> nộp   (+~20 ngày)
```

**D-S1 là quyết định quyết định mọi thứ, không phải D-2.** Nó định đoạt §6 là việc 5 ngày hay 25 ngày, và là
thứ duy nhất chặn P-8.

### Giai đoạn 0 — hai quyết định (không tốn ngày công)

| # | Việc | Ai | Ghi chú |
| --- | --- | --- | --- |
| G0-1 | **D-S1**: có làm bản công khai + tài khoản/phân quyền không | Trọng + GVHD | Khi chưa biết D-2, cam kết thêm 20 ngày là rủi ro. Nếu **không**: P-8 tự giải quyết, use case giữ một actor, triển khai và phân quyền nằm ở Future Work — **đúng như bản nộp hiện tại, không phải sửa gì** |
| G0-2 | **D-R2**: có nhắc quyết định đóng mục tiêu phạm vi development không | Trọng | Văn bản hiện tại đã không nhắc; chỉ cần xác nhận "giữ nguyên" là đóng |

### Giai đoạn 1 — đóng băng hệ thống (việc nằm ở [plan-system.md](plan-system.md))

| # | Việc | Vì sao đứng trước |
| --- | --- | --- |
| G1-1 | **7.5** kiểm tay bàn phím, chạy lại Vitest/Playwright/axe, cập nhật 24 ảnh chuẩn | Cổng trực tiếp của **6.7** (ảnh Phụ lục A); cũng xoá "manual accessibility pass" khỏi Future Work của luận văn |
| G1-2 | **4.6** phần kiểm tay còn dở | Gộp luôn với G1-1 |
| G1-3 | **Cắt đợt 3 sang Hướng phát triển**: 2.4 UniProt features, 2.5 cấu trúc 3D, 3.1 MaveDB, 3.2 ClinVar snapshot, 3.6 gói `.zip`, 5.3 song ngữ | plan-system §1 đã có sẵn phương án này. Mỗi mục giữ lại là **một vòng §6 nữa** |
| G1-4 | Một **biên bản nghiệm thu chốt** | Là nguồn mà §6 trỏ tới |

### Giai đoạn 2 — §6 làm một lượt (≈ 5 ngày)

Thứ tự trong lô, vì các mục dùng chung nguồn:

| Thứ tự | Mục | Ghi chú |
| --- | --- | --- |
| 1 | **6.3** CDM/LDM/PDM | `dump_app_schema.py` → `build_app_assets.py`, migration 0005→0008. Làm trước vì 6.2 và 6.4 đọc kết quả |
| 2 | **6.2** kiến trúc và triển khai | Nếu D-S1 = không, hình V-3 hiện tại gần như giữ nguyên |
| 3 | **6.1 + 6.4 + P-8** | Use case và đặc tả Ch.1 theo SRS chốt |
| 4 | **6.5** Ch.4B | Generator đọc biên bản nghiệm thu mới; đây là chỗ số migration và số test đổi |
| 5 | **6.6** | Chỉ thêm vào Ch.3B nếu là tính năng chính (ứng viên: 1.3 phân tán seed, 2.1 footprint cấp protein) |
| 6 | **6.7** ảnh Phụ lục A | Chụp trên **bản sao DB**, sau khi UI chốt ở G1-1 |

### Giai đoạn 3 — khoá bản nộp (≈ 1 ngày)

| Thứ tự | Việc |
| --- | --- |
| 1 | Chạy lại RS-1, `check_layout.py`, `make all`/`check`, kiểm float — §6 vừa thêm hình/bảng nên phải soát bố cục lại |
| 2 | Biên bản validation mới kèm hash (lặp khuôn của 8.3) |
| 3 | **D-2** khi có: điền bốn macro trong `config/metadata.tex`, dựng lại |
| 4 | **8.4** đồng bộ tên trên slide — chỉ khi Trọng mở nhánh 4 (Q-10) |

### Nếu deadline gần

Chốt hệ thống ở trạng thái hôm nay: làm G1-1 rồi vào thẳng giai đoạn 2. Bản nộp hiện tại **đã hợp lệ về hình
thức** (RS-1 0 chặn, layout 0 chặn); nó mô tả bản phát hành đầu thay vì bản mới nhất, điều đó không sai, chỉ cũ
hơn thực tế. Việc duy nhất trong plan-report làm được ngay mà không chờ ai là **xác nhận D-R2**.


## 10. Rủi ro và phương án cắt

| Rủi ro | Phương án |
| --- | --- |
| Hình sinh học sai chi tiết cơ chế | Chỉ vẽ điều có nguồn; chú thích ghi "conceptual"; nhờ GVHD xem trước bộ hình Ch.2 |
| Sơ đồ model lệch code | Q-5: đối chiếu từng con số với `model-card.json`/code trước khi build |
| D-R1 chọn phương án B muộn | Viết nội dung theo đơn vị mục, nhãn ổn định, để chuyển chương chỉ là đổi `\include` |
| plan-system kéo dài, G-SYS không kịp | Bản nộp dùng sơ đồ tổng thể hiện có (đã khớp code ngày 17/11) và ghi phạm vi v0.2 |
| Thêm hình làm vỡ bố cục | Q-7, Q-8: xem ảnh render sau mỗi hình; ưu tiên chỉnh kích thước trước khi ép trang |
| Dùng Kroki.io làm lộ nội dung | Chỉ dùng bản tự host, hoặc giữ TikZ |

---

## 11. Mốc nghiệm thu

| Mốc | Điều kiện | Trạng thái 19/11 |
| --- | --- | --- |
| M-R1 (hết đợt 1) | D-R1 có quyết định; Ch.2 ≥ 8 hình theo Q-3/Q-4/Q-5; Ch.3 tách 3A/3B; 5 tính năng chính theo khuôn; biên bản validation mới | **Đạt 18/11** — D-R1 = A; Ch.2 có 10 hình; Part A/B; `report-validation-2026-11-18*.md` |
| M-R2 (hết đợt 2) | Ch.4A theo câu hỏi; Ch.4 ≤ 30 bảng (hoặc ghi lý do); mở đầu/kết luận/Abstract khớp; biên bản validation mới | **Đạt 22/11b** — Ch.4A xếp theo RQ1–RQ6, Ch.4 29 bảng, mở đầu/kết luận/Abstract đã viết lại; còn RS-9 (đọc toàn văn, gộp 8.1) |
| M-R3 (sau khi xong hệ thống) | 6.1–6.11 và P-8 xong; số liệu hệ thống trỏ biên bản nghiệm thu mới | **Gần đạt 30/11b** — 6.1–6.5, 6.8–6.11, P-8 xong; 6.6/6.7 một phần (đào sâu 2 tính năng, ảnh có số liệu trên bản sao CSDL). `report/report-validation-2026-11-30.md` |
| M-R4 (bản nộp) | D-2 điền; §7b xong (RS-1 không còn vi phạm Q-11/Q-12 ngoài ngoại lệ đã duyệt, không còn văn phong tiến độ); validation cuối PASS cả hai bản; hash PDF lưu | **Đạt 22/11d** cho phần báo cáo — RS-1 **0 chặn** kể cả trên PDF, 8.2 0 chặn, hash lưu ở `report-validation-2026-11-22d`. Còn D-R2 (tuỳ chọn) và phần hệ thống chờ plan-system |

---

## 12. Nhật ký thay đổi

| Ngày | Thay đổi | Người |
| --- | --- | --- |
| 18/11/2026 | Tạo biên bản: tách nhánh 3 khỏi [plan.md](plan.md). Tham khảo cấu trúc T1/T2/T3; đề xuất D-R1 phương án A; tìm công cụ vẽ (không có claude.ai skill phù hợp; plugin Diagrams/Kroki chỉ cho sơ đồ phần mềm và nên tự host; chọn TikZ/chemfig/pgfplots/matplotlib); sơ đồ ứng dụng tổng thể đóng băng đến G-SYS | Trọng + Claude |
| 18/11/2026 | **D-R1: Trọng chốt phương án A** (4 chương; 3A/3B, 4A/4B). Bắt đầu đợt 1: mục 2.0 style + preview, hình Ch.2 | Trọng + Claude |
| 18/11/2026 | Xong 2.0 và 3.1–3.11: style hình + `preview_figure.py`; Chương 2 từ 2 lên 10 hình tự vẽ (đối chiếu code cho PLM/LoRA/head) và bảng thuật ngữ; build/check/float PASS; biên bản `report/report-validation-2026-11-18.md` | Claude |
| 18/11/2026 | Chương 3 tách Part A/Part B; xong 4.1–4.4, 5.1, 5.3–5.6 (5 hình mới: quy trình nghiên cứu, thiết kế thí nghiệm, kiến trúc LoRA-D, luồng ma trận, chia tile); 4.5 một phần; 5.2 bỏ theo yêu cầu. Build/check/float PASS; biên bản `report/report-validation-2026-11-18-ch3.md` | Trọng + Claude |
| 18/11/2026 | Xong 4.5, 7.2 (Ch.4 còn 29 bảng), 7.4, 7.7 (11 thuật ngữ, `platt1999`); 7.1/7.3/7.6/8.1 một phần; Ch.4 tách Part A/B. Build/check/float PASS; biên bản `report/report-validation-2026-11-18-wave2.md` | Trọng + Claude |
| 18/11/2026 | Thêm §8b theo phản hồi của Trọng: V-1 trực quan hoá khối chữ và Hình 3.1/3.2, V-2 vẽ lại Hình 3.3, V-3 kiến trúc chi tiết có logo (ngoại lệ Q-6), V-4 chữ chồng/mũi tên, V-5 float cắt đoạn, V-6 bảng tràn lề | Trọng + Claude |
| 18/11/2026 | Xong V-1…V-6: biểu tượng và ma trận cho Hình 2.5/2.9/3.1/3.2, vẽ lại Hình 3.3, kiến trúc chi tiết có 11 logo (Simple Icons CC0), vẽ lại use case/sequence/trạng thái/CDM (sửa quan hệ CDM sai), 0 float cắt đoạn, 0 bảng tràn lề; số liệu hợp đồng API ghim ở bản nghiệm thu. Biên bản `report/report-validation-2026-11-18-visual.md` | Trọng + Claude |
| 19/11/2026 | Biên dịch lại theo yêu cầu: `make -C report all` exit 0; `make -C report check` PASS (168/168 trang, smoke 9); `check_float_references.py` PASS (41 hình, 64 bảng); nguồn không đổi so với biên bản V-1…V-6. SHA-256 PDF một mặt `6c37bdad…07aa`, hai mặt `d8e31355…190d`. Cập nhật cột trạng thái ở §9, §11 và tóm tắt đầu file | Trọng + Claude |
| 22/11/2026 | Đổi giai đoạn: báo cáo tiến độ → bản nộp. Thêm Q-11 (không ghi ngày thực hiện), Q-12 (không dẫn mã nguồn/phiên) và §7b: kiểm kê nguồn (0 thẻ `[PENDING]`; placeholder metadata; khoảng 50 mốc ngày; tham chiếu mã ở Phụ lục A/Ch.4), đề xuất P-1…P-9, quyết định chờ D-R2/D-R3/D-R4, gói RS-1…RS-9. Chưa sửa nguồn LaTeX | Trọng + Claude |
| 22/11/2026 | **Đợt rà soát 1.** Quyết định: D-R3 (giữ ngoại lệ, rút gọn §Offline Research Campaign Workflow), D-R4 (xếp lại theo câu hỏi, rà luồng logic câu hỏi trước), P-4 (bỏ câu về người quyết định ngay), P-7 (đợi hoàn thành hệ thống), `\ThesisDate{12/2026}`. Hai script mới: `check_submission_text.py` (RS-1, có allowlist) và `check_layout.py` (V-5/V-6/8.2). Bỏ trang *Research Progress Status*; viết lại Abstract/Tóm tắt (mỗi bản một trang); Introduction 3 tiêu đề mới + §Contributions trỏ mục chứng minh; *Remaining Evaluation* → Ch.4 §*What the Results Do Not Cover* + Conclusion §*Future Work*; Conclusion đổi tên mục; Phụ lục A rút gọn phần campaign; bỏ (L1)…(L10), `cnn2w1`, Kaggle/Windows, ngày nghiệm thu; bảng giới hạn đổi sang số 1–10; sửa tràn lề Hình 4.x. RS-1 230 → 67 chặn. 169 trang, build/check/float/layout PASS. Chờ phương án câu hỏi nghiên cứu (`report/rq-structure-decision-2026-11-22.md`) | Trọng + Claude |
| 22/11/2026b | **Đợt rà soát 2 (RS-4, RS-5).** Trọng chốt **phương án A**: RQ3 đổi tên *Cross-endpoint pre-training*, RQ5 cũ tách thành RQ5 *Generalisation across protein groups and to a held-out source* + **RQ6** *Calibration and decision utility*; Mở đầu nêu thang can thiệp RQ1–RQ4 và ghi rõ ứng dụng là Specific Objective 5. Ch.4 Part A xếp lại theo câu hỏi thành 7 tệp (`evaluation-setup`, `rq1-coverage`…`rq6-reliability`); `current-evidence`/`campaign-results` thành tệp trỏ; kiểm **913 dòng nội dung, 0 dòng mất**. §Research Progress → `design-rationale.tex` (*Design Rationale*), Bảng 3.1 bỏ 9 mốc ngày, thêm mục *What Was Fixed in Advance and What Was Exploratory*. Bảng `tab:question-assessment` 6 dòng; Hình 3.2 thêm dòng RQ6; Hình A.6 vẽ lại bằng TikZ (bỏ "Kaggle"/"Still required" trong ảnh); bỏ hết mã G2/E2/P0/P1/P3/R0/R6 kể cả trong generator; bỏ macro hash `\nTCampaign`. RS-1 67 → **4 chặn** (đều là placeholder chờ D-2). Biên bản `report/report-validation-2026-11-22b.md` | Trọng + Claude |
| 22/11/2026c | **RS-9 + 8.1 — đọc toàn văn và rà ngôn ngữ.** Chạy `chktex` (đã cài), quét trùng câu (1.894 câu, 0 trùng nguyên văn; 5 cặp gần trùng đã xem, 1 lặp có chủ đích), quét biến thể thuật ngữ và văn phong. Sửa: 39 chỗ `\@` cho khoảng trắng cuối câu sau chữ in hoa (chktex W13 còn 0 trên dấu chấm); lỗi "Tile Tile" nhân đôi ở bảng thuật ngữ; hai mục cùng tên *Design Rationale* (Ch.3B đổi thành *Technology Choices and Trade-offs*); câu trạng thái cũ ở Ch.1 ("flows still require implementation"); câu P-4 sót ở Ch.3B ("supervisor approval"); dẫn hồ sơ nội bộ (system SRS, deviation record, design note, container validation record) và phiên bản nội bộ (scope v0.2 ×2, v3 ×4), runner ×6; 4 câu nhật ký. Thống nhất 6 cặp thuật ngữ: prototype→application, research runner→research implementation, pretraining→pre-training, pretrained→pre-trained, data set→dataset, pre-registered→fixed in advance (kể cả trong generator). Biên bản `report/report-validation-2026-11-22c.md` | Trọng + Claude |
| 22/11/2026d | **P-6, D-2, 8.2, 8.3 — khép giai đoạn rà soát bản nộp.** P-6: thứ tự phần đầu khớp đúng `reportTemplate/main.tex`; bốn trang cần ký tay. **D-2: Trọng chốt giữ trang *Thesis Revision Confirmation* và điền tay** — bốn macro ngày bảo vệ/hội đồng đổi thành dòng chấm (`\DottedField`) cùng kiểu `\SigningDate`, nên **không còn placeholder ngoặc vuông nào**. Vá một lỗ hổng của RS-1: so khớp theo dòng bỏ sót cụm bị ngắt dòng ("the present / review"), script chuyển sang so khớp theo đoạn văn; thêm ngoại lệ cho mã băm trong URL trích dẫn. 8.2: **0 chặn**, 24 cảnh báo khoảng trống đều có lý do. 8.3: biên bản `report/report-validation-2026-11-22d.{md,json}`. **RS-1 qua bốn lượt: 230 → 67 → 4 → 0 chặn** (kể cả quét PDF). 171 trang, 41 hình, 64 bảng, 308/308 macro giữ nguyên | Trọng + Claude |
| 22/11/2026d | Thêm **§9b Thứ tự thực hiện tiếp theo** theo yêu cầu của Trọng: đối chiếu plan-report với plan-system để dựng đường găng. Ghi nhận luận văn đang mô tả bản phát hành đầu (19 bảng, 4 migration) trong khi ứng dụng đã có 8 migration, nên §6 phải làm lại nguyên lô mỗi lần hệ thống đổi. Bốn giai đoạn: (0) chốt D-S1 và D-R2; (1) đóng băng hệ thống qua 7.5/4.6 và cắt đợt 3 sang Hướng phát triển; (2) §6 làm một lượt theo thứ tự 6.3 → 6.2 → 6.1/6.4/P-8 → 6.5 → 6.6 → 6.7; (3) khoá bản nộp. **D-S1 là quyết định quyết định mọi thứ, không phải D-2** | Trọng + Claude |
| 30/11/2026 | **Mở cổng G-SYS.** Trọng tạm hoãn D11 và yêu cầu cập nhật báo cáo: hệ thống đóng băng ở trạng thái 30/11 (khối D đã cài đặt và kiểm thử, chưa triển khai). D-S1 = CÓ nên P-8 chuyển sang làm (use case ba actor). Thêm 6.8–6.11 cho khối D (kiến trúc hai profile, mô hình quyền và luồng kiểm quyền, kiểm thử bảo mật ở Ch.4B, Future Work). Nguồn số liệu: `system/app/acceptance-system-2026-11-30b.json`. Viết prompt cho Sonnet 5.5 ở `report/prompt-blockD-report-2026-11-30.md`. Chưa sửa nguồn LaTeX | Trọng + Claude |
| 30/11/2026b | **§6 làm một lượt (Sonnet 5.5).** R0 kiểm kê 18 khoảng cách; generator đọc cổng cuối `acceptance-system-2026-11-30b.json` + rà bảo mật + sizing + kiểm profile công khai, hợp đồng đóng băng mới (64 path/78 thao tác), schema 33 bảng/12 migration; vẽ lại use case (3 actor), kiến trúc, CDM (panel tài khoản); hình mới triển khai hai cấu hình, luồng kiểm quyền, vòng đời tài khoản; Ch.1 UC-11…19 + bảng quyền; Ch.3B mục tài khoản/kiểm quyền, Deployment View; Ch.4B kiểm thử bảo mật; Phụ lục A 3 ảnh tài khoản; mở đầu/kết luận/Abstract/Tóm tắt. Sửa mọi câu "ridge là mặc định của cấu hình giao" theo Q-2. 198 trang, 46 hình, 73 bảng; mọi kiểm tra 0 chặn. Còn mở: ảnh có số liệu trên bản sao CSDL, ảnh quản trị, đào sâu 6.6. Không commit | Claude |
| 30/11/2026c | Theo duyệt của Trọng: pg_dump chỉ đọc CSDL thật → project `degron-shots` (cổng 8090, LoRA-D) → chụp lại kết quả, job cả protein (BAX, partial), model card có DOME; thêm Hình A.3 (seed spread, footprint cấp protein); gỡ bản sao và xoá dump. 200 trang, 47 hình, 73 bảng; mọi kiểm tra 0 chặn. Ghi nhận stack thật ở 0012 và api/worker được tạo lại 04:03 UTC sau khi `docker-compose.yml` đổi (không do lượt này) | Claude |
| 30/11/2026d | Rà bản dựng 200 trang theo tip-report: `report/thesis-review-2026-11-30.md` (A-1…A-10, B-1…B-11, C-1…C-6). Kế hoạch sửa cho Sonnet 5.5 chia 6 phiên: `report/prompt-review-fixes-2026-11-30.md`. **Trọng chốt QĐ-1…QĐ-7 theo đề xuất**: mỗi RQ một mục Ch.4; duyệt brief; thêm Related Work; cắt ảnh model card; chụp lại ảnh trên bản sao CSDL; không đo lại hiệu năng; chuyển UC-14…19 sang Phụ lục A. Chưa sửa nguồn LaTeX | Trọng + Claude |
| 30/11/2026e | Theo chỉ đạo của Trọng: **không dồn nội dung vào Phụ lục A/B, chỉ giữ nội dung cần thiết, trình bày lại bảng Phụ lục B cho gọn**. Kế hoạch `report/prompt-review-fixes-2026-11-30.md` cập nhật: QĐ-7 đổi thành gộp gọn đặc tả UC-14…19 ngay trong Ch.1; thêm QĐ-8 và phiên **P5a** (tiêu chí giữ, mục tiêu A ≤ 8 và B ≤ 8 trang từ 14 và 16, mặc định giữ/gộp/bỏ từng bảng, quy tắc trình bày bảng); P5b chỉ chụp lại ảnh còn dùng; quy tắc chung cấm chuyển nội dung mới vào phụ lục. Chưa sửa nguồn LaTeX | Trọng + Claude |
| 30/11/2026f | **Sửa theo bản rà (nhóm A/B), một phiên Sonnet 5.5.** P1 (Abstract/Tóm tắt một trang, định dạng số trong generator, thuật ngữ, văn phong tiến độ), P2 (Ch.4 mỗi RQ một mục, 4.9 Assessment and Discussion), P3 (Discussion viết lại; Kết luận §1 Trọng tự viết), P4 một phần (14 mục .bib từ DOI/arXiv, mới trích DOME), P5a (Phụ lục A 14→7 trang, B 16→11 trang, UC-14…19 gộp trong Ch.1), P5b (model card cắt/che, bảng truy vết UC→test sinh từ SRS, câu hiệu năng, trang 54). 200→**186 trang**, 42 hình, 68 bảng; mọi kiểm tra 0 chặn; 0 macro mất. Chưa: A-3, phần A-4, A-6 (chờ xác nhận pg_dump), P6. Biên bản `report/report-validation-2026-11-30-review.md`. Không commit | Claude |
| 30/11/2026g | A-6: theo duyệt của Trọng, pg_dump chỉ đọc → project `degron-shots` (cổng 8090) → chụp lại ảnh 03, 08, 10 bằng script trong scratchpad (không ghi vào `system/`) → gỡ bản sao, xoá dump. Mọi ảnh đang dùng nay cùng phiên bản giao diện; ảnh 03 hết nhãn "R3 gate". 186 trang, mọi kiểm tra 0 chặn. Biên bản `report/report-validation-2026-11-30-review.md`. Không commit | Claude |
| 30/11/2026h | **Trọng chốt ngày báo cáo luận văn 15/12/2026.** `config/metadata.tex`: `\DefenseDate{December 15, 2026}` (in ở dòng *Reporting date* của trang xác nhận chỉnh sửa); `\ThesisDate` giữ `12/2026` trên bìa; hội đồng và ngày ký vẫn điền tay. RS-1 thêm một ngoại lệ Q-11 cho đúng chuỗi ngày này trên PDF. 186 trang; `make all`/`check`/float PASS, layout 0 chặn, RS-1 0 chặn. Hash một mặt `bef1f3d0…ce13`, hai mặt `25d61004…2e86`. Không commit | Claude |
| 30/11/2026i | **Thực hiện [revision-plan](report/revision-plan-2026-11-30.md).** Đã làm F-1, F-2, F-3 (UC-14…19 trả về khuôn `usecasespec`, Ch.1 +2 trang), F-5, C-3, C-4, C-5, C-8, C-9; một phần F-4, C-6 (Ch.3B 41 trang, chưa đạt 23), C-7 (hai hình forest), C-10 (102 macro mới, chuỗi in ra đối chiếu tự động). **C-1 (Kết luận) và C-2 (trích dẫn, Related Work) chưa làm: bộ lọc an toàn chặn.** 188 trang, 43 hình, 71 bảng; mọi kiểm tra 0 chặn, 0 macro mất. Biên bản `report/report-validation-2026-11-30-revision.{md,json}`. Không commit | Claude |
| 01/12/2026 | **C-1 và C-2 của [revision-plan](report/revision-plan-2026-11-30.md).** Kết luận §1.1 viết lại theo RQ1–RQ6 (mỗi RQ một kết quả then chốt) cộng một đoạn kỹ năng, bỏ lối kể theo thời gian; §1.2 mở bằng hai cấu hình ứng dụng; giữ đủ kết quả âm và giới hạn, giữ câu "acceptance of the software is not acceptance of the science". 13 mục `.bib` còn lại đã được trích (Ch.2 pLM và calibration, Mở đầu toolchain, bảng nguồn Ch.3); thêm tiểu mục Mở đầu 2.2 *Variant Effects, Shared Data and Evaluation Practice* khoảng một trang. Danh mục tham khảo 24 → **37 mục**; **191 trang**, 43 hình, 71 bảng; mọi kiểm tra 0 chặn, 0 macro mất, 0 tiêu đề đơn độc sau khi thêm bốn `\needspace`. Hash một mặt `5a8c2f5c…a516`, hai mặt `918bfc0b…9fbd`. Biên bản `report/report-validation-2026-12-01-c1c2.{md,json}`. Còn mở: C-6 (23 trang) và rà độc lập theo vai. Không commit | Claude |
| 01/12/2026b | **Rà độc lập theo vai (P6).** Bốn agent mới (hội đồng, người ngoài ngành, biên tập, Khoa) đọc bản dựng, chỉ báo lỗi: **106 phát hiện**, trong đó hội đồng 0 chặn nộp và xác nhận đủ sáu giới hạn bắt buộc. Đã sửa 39 mục: ngày trong Hình 3.3, mã L3/L4/L8 và FR-20 (Q-11/Q-12); "made the model worse" khi CI chứa 0; Abstract không còn gọi họ chín checkpoint là "controlled study"; RQ2 đổi "improves" thành "suggests a small advantage"; giới hạn dải identity trả lại Kết luận và Bảng 4.25; định nghĩa W3/W5, arm A–E, strata, synonymous, micro/macro, @k, PCA/DOME/FiLM/VAMP-seq/Swiss-Prot; thống nhất held-out source, equal-budget, artefact; dấu trừ và nhãn LoRA-B/D trong generator; dẫn Bảng 4.6 và B.2; float Bảng 3.4/3.5 và Hình A.1–A.4. **190 trang**, 0 chặn mọi kiểm tra, 0 macro/trích dẫn mất, 0 tiêu đề đơn độc, cảnh báo khoảng trống 22 → 14. Hash một mặt `555056a7…a456`, hai mặt `847089f3…9194`. **Còn 18 mục chờ Trọng**, hai mục Khoa xếp chặn nộp (trang xác nhận chỉnh sửa; vị trí Abstract/Tóm tắt). Biên bản `report/report-validation-2026-12-01-p6.{md,json}`. Không commit | Claude |
| 01/12/2026c | **Hai mục Khoa xếp chặn nộp — Trọng chốt "sửa cả hai".** (1) Trang *Thesis Revision Confirmation* giữ nguyên văn biểu mẫu Khoa; thêm công tắc `\ifPostDefence` trong `config/metadata.tex` (mặc định tắt) nên bản trước bảo vệ không in trang này, bản sau bảo vệ chỉ đổi một dòng; đã dựng thử bản bật. Hệ quả: dòng *Reporting date: December 15, 2026* chỉ có trên trang đó nên tạm không in; RS-1 còn 91 ngoại lệ. `check_template.py` chỉ kiểm mục này khi trang được in. (2) Đối chiếu mục lục của `reportTemplate/guideline-thesis/Thesis template_SE_English.pdf` (thuật ngữ x → TÓM TẮT xi → ABSTRACT xii): chuyển hai trang tóm tắt xuống sau glossary và đảo Tóm tắt trước Abstract; mỗi bản vẫn đúng một trang. **189 trang**, `make check` PASS, 0 overfull, layout 0 chặn/14 cảnh báo, RS-1 0 chặn, 0 macro/trích dẫn mất, 0 tiêu đề đơn độc. Hash một mặt `f56af6c8…e1a5`, hai mặt `ebd2c3dc…22df`. Còn 16 mục chờ Trọng. Phụ lục biên bản trong `report/report-validation-2026-12-01-p6.{md,json}`. Không commit | Claude |
| 02/12/2026 | **Bốn mục C của P6 theo quyết định của Trọng + migration 0013.** Mốc: dựng lại từ nguồn `40f28bc` ra 190 trang (`d4e2e45e…b114`), không tái lập được 189 trang của P6. (C-3) Bìa in tên đề tài viết hoa qua `\MakeUppercase` trong `\ThesisCoverTitle`; trang cam kết, metadata PDF giữ cách viết đã đăng ký như mẫu. (C-17) Quy tắc IEEE ≤ 6 tác giả liệt kê đủ, ≥ 7 tác giả đầu + et al. (`minbibnames=1`); Koren và Zhang Mendeley liệt kê đủ 6 tác giả; [13] Degformer thêm năm 2026 theo ngày commit đã ghim; [29] scikit-learn thêm vol. 12, no. 85, pp. 2825–2830 (JMLR). (C-18) Chú thích và dòng *Use case name* của 19 UC ở Ch.1 khớp tên SRS (UC-06, UC-10, UC-19 và 13 tên rút gọn); `build_app_assets.py` dừng nếu lệch. (C-4) Sơ đồ use case tổng thể vẽ lại (19 ellipse, 3 actor, 3 gói, 9 include/extend) và chuyển từ Hình 3.5 sang Hình 1.1 trước Bảng 1.1; Ch.3 dẫn chiếu lại. Migration 0013: schema dump lại, `\nAppMigrations` 12→13, PDM +1 cột ở ba bảng, generator chỉ nhận migration sau cổng khi được khai báo; Ch.3 ghi 0013 sau lượt nghiệm thu. Phân tích sơ đồ chi tiết `report/uc-diagram-options-2026-12-02.md` (đề xuất theo gói, chờ Trọng). **192 trang**, mọi kiểm tra 0 chặn, 0 macro/trích dẫn mất, 0 tiêu đề đơn độc. Hash một mặt `8bc02716…baba`, hai mặt `5002e260…aca8`. Biên bản `report/report-validation-2026-12-02.{json,md}` (agent đợt 1 chỉ ghi được `.json`; bản `.md` do phiên sửa đợt 2 viết và đối chiếu hash với tệp thật trên đĩa). Không commit | Claude |
| 02/12/2026b | **Đợt sửa 2 theo master session (nhóm A–D), phiên Sonnet 5.5.** (A) Viết `report/report-validation-2026-12-02.md` từ `.json` của đợt 1, đối chiếu hash với tệp trên đĩa (192 trang, `8bc02716…baba`). (B) Số liệu theo quyết định của Trọng: mục 9 giữ nguyên; mục 10 liệt kê đủ 8 lỗi nghiệm thu và Kết luận nêu "8 + 3", assert trong generator; mục 11 làm rõ 9,48 ms (API trực tiếp trên host) và 20,2 ms (qua container), không tính lại 1938; mục 12 thêm tỉ lệ nhóm/peptide 0,94 và 0,52 bằng macro; mục 13 thêm mệnh đề điều kiện (inner validation toàn dải ở cả hai arm) vào Abstract, Tóm tắt, Kết luận, vẫn đúng một trang; mục 14 thêm câu thứ tự thời gian chọn arm D, không thêm L11; mục 15 Brier 4 chữ số bằng macro; mục 16 đánh † hai hàng trùng ở B.7 và ghi "88 hàng, 86 đặc tả", assert; sửa Tóm tắt "có đối chứng" và "Held-Source". (C) Bốn sơ đồ use case theo gói (Hình 1.2–1.5) và sơ đồ tổng thể bốn gói, style dùng chung ở `style.tex`; Ch.1 chia nhóm, UC hạ một cấp; assert nhãn sơ đồ khớp SRS; Ch.1 21 → 24 trang. (D) Chế độ accounts của stack local ở mở đầu, Ch.1, Ch.3, Ch.4, Kết luận, Phụ lục A, hình triển khai; không viết "đã triển khai". **197 trang**, 47 hình, 71 bảng; mọi kiểm tra 0 chặn, 0 macro/trích dẫn mất; layout 18 cảnh báo. Hash một mặt `0489dd0e…64a2`, hai mặt `d0c4c0ac…4717`. Mục cần Trọng xem ở cuối biên bản (không in 23–27%, số e2e accounts, thuật ngữ "public configuration"). Không commit | Claude |
| 05/12/2026 | **Đợt báo cáo 05/12 theo master session.** Lời cảm ơn dựng và xem ảnh (chỉ sửa chính tả Anh–Anh); Kết luận và ô RQ5 của bảng đánh giá câu hỏi nêu seed spread là cờ yếu chưa hiệu chuẩn; ddof ở phân tích sai số và ở ứng dụng cùng bằng 0, thứ hạng không đổi; BibTeX dự phòng dựng được (208 trang); `ThanhTrong-Report-Thesis.pdf` không được git theo dõi, chưa xoá (lệnh bị từ chối). Chờ đầu vào: hình quy trình ML, JSON e2e accounts. `\PostDefencetrue` giữ nguyên, bản dựng cuối với giá trị này. **207 trang**, 51 hình, 75 bảng, mọi kiểm tra 0 chặn. Hash một mặt `205471dd…c793`, hai mặt `6353065b…a2be`. Biên bản `report/report-validation-2026-12-05.{md,json}`. Không commit | Claude |
| 06/12/2026 | **Khép đợt 05/12.** Bước 4: Bảng 4.28 đọc `acceptance-system-2026-12-02.json` qua generator (e2e accounts 16 pass + 2 skip; backend host 585/3 và 565/23). Bước 3: `slide-0-overview` thay hình mười bước ở đầu §3.2 (cắt lề, chữ nhỏ nhất ≈ 7,4 pt; chú thích nêu minh hoạ không phải dữ liệu); ba hình còn lại để dành cho slide. Thêm `\needspace` trước *System Architecture*. **208 trang**, 51 hình, 75 bảng, 0 chặn mọi kiểm tra. Hash một mặt `9fb34510…e156`, hai mặt `89dd1f64…e9c1`. `\PostDefencetrue` giữ nguyên. Biên bản `report/report-validation-2026-12-05.{md,json}` (mục cập nhật lượt hoàn tất). Không commit | Claude |
| 06/12/2026b | **Đợt 06/12 theo lựa chọn của Trọng.** Biên tập: tách câu dài, gỡ cặp lặp (chưa hết toàn văn); §4.11 thêm *Communication Among Stakeholders* và *Training*; Phụ lục A 7 → 6 trang, B vẫn 11; §3.6 thêm *Seed Spread and the Protein-Level Footprint*; Ch.2 phân biệt screen PSI và intrinsic WT PSI; `research/inner-validation-exposure-2026-12-06` cho kết quả 23–26% (in qua macro). `\PostDefence` chốt `true`, hội đồng bổ sung sau. **207 trang**, 51 hình, 75 bảng, 0 chặn mọi kiểm tra. Hash một mặt `0b362d7d…425d4`, hai mặt `d5953d12…ad1c9`. Biên bản `report/report-validation-2026-12-06.{md,json}`. Không commit | Claude |
| 06/12/2026c | **Chụp lại ảnh và biên tập (đợt 3).** Bốn ảnh mới chụp trên bản sao CSDL (project `degron-shots`, cổng 8090; pg_dump chỉ đọc, gỡ bản sao và xoá dump sau khi chụp): ảnh quản trị tài khoản mới (Hình 3.18, e-mail giả, ẩn cột *Last seen*), Hình A.1 và A.4 cắt đúng vùng ở 2×, ma trận kết quả chụp trọn (Hình 3.11). Biên tập có mục tiêu: tách 37 câu dài, bỏ giọng tiến độ ("frozen for this thesis", "later additions"), một biến thể thuật ngữ, dẫn chéo RQ6; **chưa có lượt đọc tuần tự toàn văn**. 209 trang, 53 hình, 75 bảng; mọi kiểm tra 0 chặn. Hash một mặt `1af9ca9a…57f2`, hai mặt `fa91cd83…0d0c`. Biên bản `report/report-validation-2026-12-06-screenshots-edit.md`. Không commit | Claude |
| 06/12/2026d | **Vẽ lại sáu hình và đọc Mở đầu/Ch.1/Ch.2 (đợt 4).** Hình 2.6, 2.7, 3.3, 3.4, 3.19 giãn khoảng cách để mũi tên hiện rõ; Hình 3.5 vẽ lại (một hàng dịch vụ, worker dưới api, nhóm volume, không chồng chéo). Đọc tuần tự Mở đầu và Ch.2 (hết) và phần lời Ch.1; gộp định nghĩa hai chế độ về Ch.1 §1.1, dẫn chéo từ Mở đầu và ràng buộc; bỏ vài cụm tiến độ. Chưa đọc từng ô bảng use case. 209 trang, 53 hình, 75 bảng; 0 chặn. Hình 2.8 sửa thêm sau đó. Hash một mặt `0081119b…f0a`, hai mặt `f3d6a821…6084`. Biên bản `report/report-validation-2026-12-06-figures-reading.md`. Không commit | Claude |
