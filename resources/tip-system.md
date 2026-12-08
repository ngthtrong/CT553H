# Skill và mẹo hoàn thiện hệ thống Degron Footprint bằng agent

Tổng hợp ngày **22/11/2026** theo yêu cầu của Trọng. Bối cảnh: luận văn chỉ trình bày chi tiết các **tính năng
chính**, nhưng ứng dụng `system/app/` (React + FastAPI + PostgreSQL, worker, ETL, model npz và LoRA-D) sẽ được phát
triển thành một hệ thống hoàn chỉnh theo [plan-system.md](plan-system.md): từ phân tích yêu cầu, xác nhận, phát
triển, kiểm thử đến triển khai. Đây là hệ thống **dùng model dự đoán để phục vụ nghiên cứu sinh học**: dry lab (chấm
điểm, xếp hạng, so sánh) và cầu nối sang wet lab (shortlist để đo, nhập kết quả đo để đối chiếu).

**Mức tin cậy.** Nguồn chủ yếu là tài liệu Claude Code, danh mục skill, blog của người dùng, khuyến nghị DOME và vài
bài báo. Tôi **chưa mở mã nguồn** các skill bên ngoài; đọc toàn bộ `SKILL.md` và script trước khi cài. Nguồn ở cuối
file. Bản đi kèm cho phần luận văn: [tip-report.md](tip-report.md).

---

## 1. Nguyên tắc dùng agent cho hệ thống này

| #   | Nguyên tắc                                                                           | Vì sao                                                                                                                                                                                               | Hiện trạng CT553H                                                                                                                                                                                            |
| --- | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A-1 | **Spec là nguồn sự thật, code đi sau**                                      | Spec-driven development (GitHub spec-kit): nguyên tắc → đặc tả → làm rõ → kế hoạch → task → phân tích → cài đặt. Agent viết code đúng hơn khi có đặc tả kiểm tra được | Đã có `srs.md`, `openapi.yaml` (contract-first, R-4), `test-plan.md`, `db-design.md`, `ui-design.md`. Giữ thứ tự: sửa spec → sinh client → viết code                                       |
| A-2 | **Tách khám phá và thực thi**                                               | Tài liệu Claude Code: để agent nhảy thẳng vào code dễ giải sai bài toán; dùng plan mode để khám phá chỉ đọc trước                                                                | Mỗi gói việc mới (nhóm 7–9) bắt đầu bằng plan mode, ra kế hoạch có tiêu chí nghiệm thu, rồi mới sửa                                                                                         |
| A-3 | **Cho agent cách tự kiểm, và đòi bằng chứng**                            | Tài liệu Claude Code: xem bằng chứng nhanh hơn tự chạy lại; cộng đồng: "không tuyên bố xong khi chưa có bằng chứng"                                                                 | Mỗi đợt kết thúc bằng `acceptance-system-<ngày>.json` với số case thực tế (R-9, R-10). Giữ nguyên                                                                                               |
| A-4 | **Việc bắt buộc thì đặt vào hook, không chỉ ghi trong CLAUDE.md**       | CLAUDE.md là lời khuyên; hook chạy chắc chắn                                                                                                                                                    | **Đã cài 22/11/2026** ở `.claude/settings.json` + `.claude/hooks/`: `PreToolUse` chặn sửa `data/raw/`, `output/official/`, `.env`, và **phép gán** `DF_DEFAULT_MODEL_ID` từ code/test (R-8, CON-9) — chú thích và dòng log chỉ nhắc tên biến thì vẫn cho; `PostToolUse` chạy `ruff` trên tệp `.py` vừa sửa và `tsc` cho `.ts/.tsx` (async nên không làm chậm). Đã kiểm 8 payload và kiểm hook chặn thật |
| A-5 | **Subagent cho việc nhiều nhiễu, agent rà độc lập cho việc quan trọng** | Subagent giữ đầu ra tìm kiếm dài ngoài ngữ cảnh chính; agent rà không mang ngữ cảnh người viết nên ít bỏ qua lỗi                                                                 | Explore cho tra mã; một agent rà riêng cho bảo mật, một cho tính đúng khoa học (§4)                                                                                                                |
| A-6 | **TDD ở những chỗ có đáp án xác định**                                 | Red–green–refactor giữ agent không "sửa test cho khớp code"                                                                                                                                     | Parity điểm số (≤ 1e-5), export, giới hạn tài nguyên, phân quyền: viết test hỏng trước                                                                                                           |
| A-7 | **Thay đổi nhỏ, mỗi lần một gói việc**                                   | Phiên dài làm agent quên ràng buộc đầu phiên                                                                                                                                                 | Một mục plan-system mỗi phiên; kết thúc bằng diff + test + cập nhật §11                                                                                                                              |
| A-8 | **Người quyết định những việc không đảo ngược**                      | Đổi model phục vụ, đổi phạm vi, triển khai công khai, tạo tài khoản đám mây                                                                                                            | Đã có: serving policy (R-8), D-S1, R-12. Agent soạn biên bản, Trọng ký                                                                                                                                 |

---

## 2. Theo từng giai đoạn

### 2.1 Phân tích yêu cầu

| Việc                                       | Cách dùng agent                                                                                                                                                                                      | Công cụ/skill                                                                        |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| Thu thập yêu cầu từ người dùng thật | Agent soạn bộ câu hỏi phỏng vấn cho nhà nghiên cứu dry lab và wet lab (họ chọn đột biến thế nào, cần xuất gì, đo ra sao, định dạng dữ liệu nào); **người** đi hỏi | `academic-research-suite` (đã có) cho phần tra tài liệu                        |
| Viết và làm rõ đặc tả                | Theo pha *specify → clarify* của spec-kit: agent liệt kê điểm mơ hồ, câu hỏi mở, giả định; Trọng trả lời; cập nhật `srs.md`                                                     | spec-kit hoặc skill bọc spec-kit (chưa cài; có thể làm tay theo cùng các pha) |
| Ràng buộc khoa học thành yêu cầu      | Mỗi giới hạn bằng chứng (L1–L10, cổng miền, "không phải xác suất bệnh") thành một NFR có ID và test                                                                                   | Đã có NFR-15, R-1; giữ cách làm này cho mọi tính năng mới                   |
| Truy vết                                   | Bảng UC → FR/NFR → endpoint → test ID; agent kiểm còn yêu cầu nào không có test                                                                                                             | `test-plan.md`; nên có script đối chiếu tự động                              |

### 2.2 Xác nhận yêu cầu (validation)

- **Prototype trước khi code:** Workspace UI v2 là ví dụ tốt. Với tính năng mới, dựng prototype bằng Artifact hoặc
  HTML fixture, cho một nhà nghiên cứu thử theo tác vụ thật, ghi lại chỗ vướng.
- **Kiểm đặc tả bằng agent phản biện:** một agent mới đọc `srs.md` với vai *nhà nghiên cứu wet lab* và một với vai
  *người duyệt khoa học*, chỉ báo yêu cầu mơ hồ, mâu thuẫn hoặc hứa vượt bằng chứng.
- **Xác nhận phạm vi bằng biên bản**: mọi đổi phạm vi (D-S1 cho triển khai và phân quyền) ghi thành biên bản trước khi
  agent được viết code.

### 2.3 Phát triển

| Việc                      | Mẹo                                                                                                                       |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Contract-first             | Sửa `openapi.yaml` → `npm run gen:api` → code; agent không được viết kiểu tay thay cho kiểu sinh             |
| Migration                  | Mỗi thay đổi CSDL là migration có số, up/down sạch trên SQLite và PG 16 (R-5); agent viết test migration trước |
| Một đường chấm điểm | CLI, API, worker, báo cáo dùng chung gói `degron_footprint` (D-9); cấm agent viết lại logic chấm ở chỗ khác   |
| Giữ giao diện khoa học  | Thang màu, nhãn trước số, banner miền là quy tắc cứng (R-1, R-2); đưa vào brief mọi task UI                   |
| Skill UI                   | `ui-ux-pro-max`, `design-system` (đã có); xem plan-system §6b                                                      |
| Ghi lệch thiết kế       | Agent ghi `DEVIATIONS.md` cùng commit với thay đổi                                                                   |

### 2.4 Kiểm thử

| Lớp                              | Công cụ                                                                                                                           | Ghi chú cho hệ thống ML sinh học                                                                                                                                |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Đơn vị, contract, migration    | pytest, Vitest, `ruff`, `mypy`, `tsc`                                                                                         | Đã có (khoảng 344–363 case backend)                                                                                                                            |
| **Parity model**            | Fixture `.npz` cố định, so điểm từng ô                                                                                     | Điểm của triển khai phục vụ phải khớp triển khai nghiên cứu; mọi tối ưu (gộp LoRA, ONNX, int8) qua parity trước, vượt ngưỡng là model id mới |
| **Golden sample khoa học** | Tile đã biết kết quả: WT trùng train → cảnh báo; ngoài miền → bị chặn; ô WT → không có điểm                     | Học từ luận văn T3 (kiểm thử golden sample)                                                                                                                   |
| Đầu vào bất thường          | Test dựa trên tính chất (property-based) cho chuỗi: ký tự lạ, độ dài sai, chữ thường, FASTA nhiều bản ghi           | Có thể dùng Hypothesis; agent viết bộ sinh dữ liệu                                                                                                           |
| E2E, giao diện                   | Playwright + axe (đã có); skill chính thức `webapp-testing` của Anthropic (Playwright Python, quản lý vòng đời server) | Ảnh hồi quy UX-01; kiểm nhãn giới hạn nằm trước số trong DOM                                                                                              |
| Hiệu năng                       | `measure_latency_lora.py`, p50/p95                                                                                                | Ghi số thật kể cả khi không đạt                                                                                                                              |
| Bảo mật                         | `/security-review` có sẵn trong Claude Code; Semgrep/CodeQL (plugin bảo mật của Trail of Bits)                               | Bắt buộc trước khi công khai (nhóm 8–9): IDOR, CSRF, CORS, secrets, header                                                                                   |
| Rà mã                           | skill `/code-review` có sẵn                                                                                                     | Chạy trên diff của mỗi gói việc                                                                                                                               |

### 2.5 Triển khai

- **Một image, nhiều profile:** local loopback là chuẩn; `public` là profile riêng (R-11). Agent viết cấu hình,
  Trọng tạo tài khoản đám mây và bấm triển khai (R-12).
- **Skill triển khai riêng cho dự án:** quy trình build → test → staging → smoke → production nên viết thành skill
  `.claude/skills/deploy/` sau khi chạy tay ổn định vài lần, để lần sau không bỏ bước.
- **Không triển khai khi** ma trận phân quyền (plan-system 9.6) và `/security-review` chưa sạch.
- **Môi trường và dữ liệu có phiên bản:** Docker cho môi trường; dữ liệu tham chiếu ghim SHA-256 (đã có ở ETL); có thể
  cân nhắc DVC nếu dữ liệu đổi thường xuyên.
- **Gỡ bỏ được:** tài liệu xoá toàn bộ tài nguyên đám mây để không phát sinh phí.

---

## 3. Riêng cho hệ thống dùng model dự đoán phục vụ sinh học

| #   | Mẹo                                                                                                                                                     | Nguồn/ý                                                                                     | Áp dụng                                                                          |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| B-1 | **Báo cáo model theo DOME** (Data, Optimization, Model, Evaluation): dữ liệu và cách chia, tối ưu siêu tham số, model, đánh giá       | Khuyến nghị cộng đồng ELIXIR, *Nature Methods* 2021; có DOME Registry                 | Bổ sung một mục DOME vào model card `/model/:id` và phụ lục luận văn    |
| B-2 | **Model card hiển thị trong ứng dụng**: mục đích sử dụng, miền áp dụng, giới hạn, hash trọng số, lineage                           | Model card; hướng dẫn FAIR của SciLifeLab Serve                                           | Đã có model card; kiểm card khớp L1–L10                                      |
| B-3 | **Cổng miền áp dụng là tính năng, không phải chi tiết**                                                                                  | Model chỉ đáng tin trong miền huấn luyện                                                | Cổng R3, cảnh báo `TRAINING_PEPTIDE`; 1.6 chờ quyết định, không tự nới |
| B-4 | **Tách điểm thô, xác suất hiệu chuẩn và độ phân tán seed**; ghi rõ cái nào không phải khoảng tin cậy                           | Người dùng wet lab dễ đọc điểm như xác suất thành công                           | Đã tách; giữ nhãn "không phải khoảng tin cậy"                             |
| B-5 | **Provenance đủ để tái lập một kết quả**: model id, hash, calibrator, phiên bản nguồn, phiên bản code trong mọi export và snapshot | Reproducibility trong sinh học tính toán                                                   | Đã có; thêm vào gói dự án (3.6)                                            |
| B-6 | **Vòng phản hồi wet lab tách khỏi huấn luyện**                                                                                              | Đưa dữ liệu người dùng vào train làm mất khả năng tái lập và rò rỉ benchmark | R-7, F-4; dữ liệu nhập chỉ để so sánh                                       |
| B-7 | **Theo dõi trôi dữ liệu, nhưng không tự sửa model** | Dữ liệu tham chiếu đổi phiên bản (ClinVar, UniProt) làm chú giải và cổng miền đổi theo | 3.2 nạp snapshot song song và báo cáo khác biệt; 4.4 chỉ cảnh báo, không tự đổi model (R-7, R-8) |
| B-8 | **Nhãn giới hạn đứng trước số, kể cả trong báo cáo và export** | Người đọc nhớ con số và quên cảnh báo đặt sau nó | R-1, NFR-15; test kiểm thứ tự trong DOM |

---

## 4. Agent rà độc lập cho việc quan trọng

Theo A-5: agent viết code không phải agent rà. Ba vai nên chạy **riêng ngữ cảnh**, mỗi vai một lượt, trên diff của gói
việc vừa xong:

| Vai | Hỏi gì | Công cụ |
| --- | --- | --- |
| Bảo mật | Phân quyền ở tầng API hay chỉ ẩn nút ở giao diện? IDOR, CSRF, CORS, secrets trong image, header? | `/security-review`, Semgrep/CodeQL |
| Tính đúng khoa học | Nhãn có đứng trước số? Claim nào vượt giới hạn L1–L10? Có suy ngưỡng mới từ bảng số không so sánh được? | Đọc `srs.md` và biên bản nghiên cứu, **không** đọc commit message của lượt vừa làm |
| Nhà nghiên cứu wet lab | Màn hình này đã trả lời được "tôi nên đo đột biến nào" chưa? Thuật ngữ nào không hiểu? | Prototype hoặc ảnh, không đọc mã |

Quy tắc: agent rà **chỉ báo vấn đề**, không sửa; người chọn vấn đề nào sửa (như lượt 7.3 → 7.4). Biên bản rà phải ghi
rõ vấn đề nào **không áp dụng** vì chạm R-1/R-2.

---

## Nguồn

Tài liệu Claude Code và skill:

- [Claude Code docs](https://docs.claude.com/en/docs/claude-code/overview) · [best practices](https://www.anthropic.com/engineering/claude-code-best-practices)
- [anthropics/skills](https://github.com/anthropics/skills) — `webapp-testing`, `frontend-design` (Apache-2.0, commit `e4bb5d9`)
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable) — commit `b49177d`, Apache-2.0
- [GitHub spec-kit](https://github.com/github/spec-kit) — các pha specify → clarify → plan → tasks → analyze → implement

Báo cáo model và tái lập:

- DOME: Walsh et al., *Nature Methods* 18 (2021) 1122–1127 · [DOME Registry](https://registry.dome-ml.org/)
- Model cards: Mitchell et al., FAT* 2019
- [SciLifeLab Serve — hướng dẫn FAIR](https://serve.scilifelab.se/)

Kiểm thử:

- [Hypothesis](https://hypothesis.readthedocs.io/) — **đã có** trong `system/app/backend/requirements-dev.txt` (6.170.5) và đã dùng ở `tests/test_unit.py`
- [axe-core](https://github.com/dequelabs/axe-core) · [Playwright](https://playwright.dev/)
- [Semgrep](https://semgrep.dev/) · [CodeQL](https://codeql.github.com/)

**Ghi chú 22/11/2026.** Dòng B-7 của bảng §3 trong bản gốc bị cắt (chỉ còn hai ký tự "Th") và tệp kết thúc ở đó: §4
cùng mục Nguồn được nhắc trong phần mở đầu nhưng chưa tồn tại. B-7 và B-8 ở trên **không phải phục hồi nguyên văn** —
chúng được viết lại từ các ràng buộc đã có trong [plan-system.md](plan-system.md) (R-1, R-7, R-8, mục 3.2 và 4.4). §4
và mục Nguồn bổ sung cùng ngày, theo cấu trúc của [tip-report.md](tip-report.md).
