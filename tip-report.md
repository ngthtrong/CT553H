# Skill và mẹo viết, kiểm tra luận văn LaTeX bằng agent

Tổng hợp ngày **22/11/2026** theo yêu cầu của Trọng, cho bối cảnh của CT553H: luận văn tiếng Anh viết bằng LaTeX,
khoảng 170 trang, hơn 40 hình và 60 bảng, nhiều số liệu sinh từ JSON, viết và sửa bằng Claude Code qua nhiều phiên.

**Mức tin cậy.** Nguồn chủ yếu là trang danh mục skill, blog của người dùng và vài bài arXiv. Tôi **chưa mở mã nguồn**
của các skill bên dưới. Trước khi cài skill nào, đọc toàn bộ `SKILL.md` và script đi kèm, vì skill chạy với quyền của
phiên làm việc. Nguồn ở cuối file.

---

## 1. Nguyên tắc cốt lõi

| # | Nguyên tắc | Vì sao | Áp dụng cho CT553H |
| --- | --- | --- | --- |
| N-1 | **Giữ file hướng dẫn agent ngắn, chi tiết để ở file riêng** | Agent đọc CLAUDE.md/AGENTS.md mỗi phiên. Một bài arXiv dẫn khuyến nghị dưới khoảng 300 dòng; blog thực hành ghi nhận chỉ dẫn ở giữa file dài dễ bị bỏ qua | `CLAUDE.md` hiện dài. Có thể tách quy tắc `report/` sang `report/WRITING-RULES.md` và để CLAUDE.md chỉ trỏ tới |
| N-2 | **Số liệu không do agent gõ** | Agent dễ chép sai hoặc làm tròn khác nhau giữa các chương | Đã làm: macro `\n...` sinh từ JSON qua generator (Q-1). Giữ nguyên |
| N-3 | **Mỗi mục có một "brief" riêng**: một luận điểm chính và giới hạn độ dài | Khi không có luận điểm cho từng mục, model tự nghĩ ra giữa chừng; khi không có giới hạn độ dài, mục phình ra | Viết brief cho từng mục trước khi sửa: câu trả lời chính, bằng chứng (macro/hình/bảng), giới hạn bắt buộc, độ dài mục tiêu |
| N-4 | **Làm theo đợt**: dữ liệu → văn xuôi → ghép và kiểm tham chiếu chéo | Văn xuôi cần số liệu có trước; ghép cần văn xuôi có trước | Generator chạy trước, sau đó sửa chương, cuối cùng `make all` + kiểm float |
| N-5 | **Lưu kết quả sau mỗi bước, kiểm giữa các bước** | Nghiên cứu của Microsoft (qua IT Brew) cho thấy tài liệu mất nội dung dần khi bị sửa nhiều lượt mà không kiểm | Mỗi lượt kết thúc bằng diff có thể đọc được và biên bản validation mới (Q-8) |
| N-6 | **Người viết và người rà là hai agent khác nhau** | Agent tự rà bài mình viết thường bỏ qua lỗi; workflow cộng đồng dùng agent phản biện viết "harsh findings" | Sau khi sửa một chương, mở agent rà mới (không mang ngữ cảnh viết), chỉ báo lỗi kèm bằng chứng, không sửa |
| N-7 | **Kiểm bằng công cụ xác định trước, rồi mới dùng LLM** | Công cụ không đoán; LLM có thể "xác nhận" sai | Build, chktex, kiểm chính tả/ngữ pháp, kiểm trích dẫn bằng DOI chạy trước; LLM rà lập luận sau |
| N-8 | **Không để agent tạo trích dẫn** | Trích dẫn bịa là lỗi phổ biến của LLM; arXiv đã siết chính sách với tài liệu tham khảo bịa | Chỉ thêm mục vào `references.bib` từ DOI/arXiv ID qua tra cứu xác định; agent chỉ được dùng key đã có |

---

## 2. Skill cộng đồng đáng tham khảo

| Skill | Làm gì | Hợp với CT553H | Lưu ý |
| --- | --- | --- | --- |
| **ccam80/thesis-writer** (`claude-thesis-writer`) | Chuỗi planner → writer → figure → **formatter** → **reviewer**. Formatter sửa định dạng LaTeX (vị trí hình, `align`, `siunitx`, `booktabs`, `cleveref`) mà không đổi nội dung. Reviewer kiểm tuân thủ kế hoạch, cấu trúc, độ chính xác kỹ thuật, trích dẫn, văn phong; chỉ báo vấn đề, không viết lại | Cao nhất cho bước rà. Mượn **cách viết prompt reviewer** (báo vấn đề + bằng chứng + cách giải quyết, không trấn an) | Gắn với Zotero và kiểu IEEE; lệnh `init` tạo CLAUDE.md riêng, **không chạy** trên repo này vì sẽ ghi đè quy tắc hiện có |
| **bahayonghang/academic-writing-skills** (`latex-thesis-zh`, `latex-paper-en`) | Trợ lý cho dự án luận văn LaTeX đã có: chẩn đoán lỗi build, cấu trúc template/chương, thống nhất thuật ngữ | Trung bình: phần thống nhất thuật ngữ và chẩn đoán build dùng được; `latex-paper-en` cho văn phong tiếng Anh | Viết cho luận văn Trung Quốc; cài vào `.claude/skills` của dự án |
| **JakobThumm/proofreading** | Đọc soát theo checklist: cấu trúc, ký hiệu toán, ý nghĩa thống kê, hình/bảng, ngữ pháp, viết tắt; trích nhận xét từ PDF có chú thích | Cao cho 8.1/RS-9 (rà ngôn ngữ toàn văn); hữu ích nếu GVHD góp ý trên PDF | Kiểm checklist có hợp quy ước Khoa không |
| **lingzhi227/agent-research-skills** (`latex-formatting`) | Script kiểm trước khi nộp: số từ, mục bắt buộc, dấu TODO, môi trường không khớp, thống kê nội dung | Trung bình: ý tưởng trùng với RS-1 (`check_submission_text.py`) | Có thể mượn danh sách kiểm, tự viết bản phù hợp Q-11/Q-12 |
| **K-Dense-AI scientific-writing / peer-review** | Viết bản thảo bằng đoạn văn đầy đủ (không gạch đầu dòng); skill peer review riêng | Thấp–trung bình: dùng làm checklist peer review cho Ch.4 | `SKILL.md` dài khoảng 700 dòng, tốn ngữ cảnh |
| **ScholarAIO writing-polish** | Bỏ dấu vết văn phong AI, làm rõ câu | Trung bình cho lượt cuối 8.1 | Không để nó làm mềm các câu giới hạn khoa học |
| **pedrohcgs/claude-code-my-workflow** | CLAUDE.md + vài skill (`/compile-latex`, `/proofread`), quality gate, agent phản biện | Tham khảo **cách tổ chức**: bắt đầu bằng CLAUDE.md và 2–3 skill nhỏ | Chủ yếu cho Beamer/R |
| **Imbad0202/academic-research-skills** | Chuỗi tìm kiếm → viết → rà → sửa → hoàn thiện | Repo đã có bản tương tự: `.agents/skills/academic-research-suite` (dùng cho tra cứu wet lab 07/11) | Dùng skill sẵn có trước khi cài thêm |

**Skill đã có trong repo:** `academic-research-suite` (rà bản thảo, kiểm trích dẫn, peer review), `drawio-skill`
(sơ đồ), `ui-ux-pro-max`, `design-system`. Tìm trong danh mục skill claude.ai của tài khoản không có kết quả cho
LaTeX/thesis.

---

## 3. Công cụ kiểm tra không dùng LLM

| Công cụ | Kiểm gì | Trạng thái trên máy | Ghi chú |
| --- | --- | --- | --- |
| `make -C report all/check`, `check_float_references.py` | Build lặp đến ổn định, overfull box, ký tự thiếu, nhãn trùng, tham chiếu, A4, phông, danh mục hình/bảng | **Có**, đang dùng | Giữ là cổng bắt buộc |
| `validate_*_report.py`, generator `assets/ch4/*.py` | Số trong PDF khớp JSON | **Có** | Chạy lại sau mỗi lần sửa chương có số |
| **chktex** | Lỗi kiểu LaTeX: khoảng trắng trước `\ref`, dấu gạch, dấu ngoặc kép, `~` | Chưa thấy trên PATH | Trọng tự cài: `sudo apt install chktex` (hoặc qua TeX Live) |
| **TeXtidote** | Ngữ pháp/chính tả qua LanguageTool, ánh xạ lỗi về đúng dòng `.tex`; có từ điển riêng `--dict` | Chưa cài; Java đã có | Bản phát hành cũ đi kèm LanguageTool 4.x: kiểm phiên bản trước khi dùng. Chạy offline, không gửi văn bản ra ngoài |
| **LTeX (ltex-ls)** | Như trên, dạng language server, offline, không cần Java | Chưa cài | Tiện nếu sửa trong VS Code |
| **latexindent** | Định dạng nguồn thống nhất, diff dễ đọc | Chưa thấy | Chỉ chạy một lần trên toàn bộ nguồn, commit riêng, để không lẫn với sửa nội dung |
| **Kiểm trích dẫn theo DOI** (clibib, CheckIfExist, RefChecker…) | Mục `.bib` có tồn tại, metadata đúng | Chưa dùng | Ưu tiên tra cứu xác định theo DOI/arXiv ID. Một trích dẫn tồn tại **không** chứng minh nó ủng hộ câu được gắn; phần đó phải đọc |
| `pdftotext` + grep | Từ khoá cấm trong PDF (Q-11/Q-12, placeholder) | Có (Poppler) | Nền của RS-1 |

---

## 4. Quy trình đề xuất cho CT553H

```text
brief từng mục ──> generator số liệu ──> sửa một chương (agent viết)
      ──> cổng tự động: make all/check, float, validate_*, chktex, TeXtidote, RS-1
      ──> agent rà độc lập (ngữ cảnh mới, chỉ báo lỗi) ──> sửa theo danh sách
      ──> xem ảnh render các trang đổi ──> biên bản validation mới
```

1. **Một chương mỗi lượt.** Không để agent sửa nhiều chương trong một phiên dài. Ngữ cảnh đầy làm agent quên quy tắc
   đã đọc đầu phiên.
2. **Bảng "nguồn sự thật" dùng chung**: thuật ngữ (tile/window, arm, recipe, W/T), viết tắt, tên câu hỏi nghiên cứu
   (RQ1…RQ5), câu claim được phép và L1–L10 viết bằng lời. Agent viết và agent rà đều đọc bảng này trước.
3. **Brief trước khi viết.** Ví dụ cho mục *Transfer result*: luận điểm "LoRA-D thấp hơn frozen-D và W5-D trên T";
   bằng chứng `\nTLoraMae`, bảng `tab:transfer-main`; giới hạn bắt buộc (T đã từng được xem; gt5 tệ hơn zero);
   khoảng 250 từ.
4. **Diff nhỏ, đọc được.** Yêu cầu agent nêu từng thay đổi và lý do; từ chối diff thay cả file khi chỉ cần sửa vài câu.
5. **Kiểm lại số sau mỗi lượt.** So danh sách macro dùng trong chương trước và sau khi sửa; một macro biến mất có thể
   là một kết quả bị xoá.
6. **Rà phản biện theo vai.** Mỗi lượt rà chỉ đóng một vai, để không loãng:
   - *hội đồng*: lập luận, đóng góp, claim vượt bằng chứng;
   - *người đọc ngoài ngành*: Ch.2 có đủ để hiểu Ch.3/Ch.4 không;
   - *biên tập*: ngôn ngữ, thuật ngữ, câu lặp, câu kiểu nhật ký;
   - *Khoa*: đúng mẫu, đánh số, danh mục.
7. **Xem PDF bằng mắt** ở các trang có hình/bảng và trang kề (CLAUDE.md đã quy định). Agent đọc được ảnh render:
   dùng `pdftoppm` xuất trang rồi đưa cho agent xem.

---

## 5. Checklist mỗi lượt sửa chương

- [ ] Brief của các mục đã sửa có sẵn và được tuân theo.
- [ ] Không có số gõ tay; macro trước/sau khớp hoặc có lý do.
- [ ] Không thêm trích dẫn mới ngoài `references.bib`; key mới có DOI đã tra.
- [ ] Không có ngày thực hiện, đường dẫn, tên tệp, hash, mã hồ sơ (Q-11, Q-12).
- [ ] Không có văn phong tiến độ ("progress", "cutoff", "pending", "has not yet").
- [ ] Kết quả âm và giới hạn vẫn còn (gt5, Koren, T không độc lập).
- [ ] `make -C report all` và `make -C report check` PASS; kiểm float PASS; chktex/TeXtidote không có lỗi mới.
- [ ] Đã xem ảnh render các trang thay đổi, cả bản một mặt và hai mặt.
- [ ] Agent rà độc lập đã chạy và mọi phát hiện đã được xử lý hoặc ghi lý do bỏ qua.

---

## 6. Prompt mẫu

**Viết/sửa một mục**

> Đọc `CLAUDE.md` (phần report), `plan-report.md` §0 và §7b, bảng thuật ngữ và brief của mục *X*. Chỉ sửa
> `report/chapters/...` trong phạm vi mục *X*. Không gõ số tay, không thêm trích dẫn, không đổi kết quả hay giới hạn.
> Sau khi sửa: chạy `make -C report all` và `make -C report check`, liệt kê từng thay đổi kèm lý do.

**Rà độc lập (agent mới)**

> Bạn là thành viên hội đồng chấm luận văn, chưa đọc bản thảo. Đọc `report/build/content/content.pdf` chương *N* và
> `plan-report.md` §0. Chỉ báo vấn đề, không viết lại. Mỗi vấn đề gồm: trang/mục, trích nguyên văn, vì sao là vấn đề,
> mức độ (chặn nộp / nên sửa / nhỏ), cách giải quyết. Ưu tiên: claim vượt bằng chứng, mâu thuẫn giữa các chương,
> thuật ngữ không thống nhất, vi phạm Q-11/Q-12. Không trấn an, không khen.

**Kiểm nhất quán toàn văn**

> Liệt kê mọi lần xuất hiện của từng thuật ngữ trong bảng thuật ngữ và các biến thể của chúng trên toàn bộ
> `report/chapters` và `report/appendices`. Báo chỗ dùng biến thể khác với bảng. Không sửa.

---

## 7. Rủi ro khi dùng agent cho luận văn

| Rủi ro | Dấu hiệu | Cách phòng |
| --- | --- | --- |
| Trích dẫn bịa hoặc gắn sai | Key mới, năm/tác giả lạ | N-8; kiểm DOI; đọc đoạn được trích |
| Claim bị làm mềm hoặc thổi phồng khi "đánh bóng" văn phong | Câu giới hạn ngắn đi, "demonstrates" thay "suggests" | So diff riêng các câu có từ khoá giới hạn; rà vai *hội đồng* |
| Nội dung mất dần qua nhiều lượt sửa | Macro, hình hoặc đoạn biến mất | N-5; so macro và nhãn trước/sau |
| Quên quy tắc ở phiên dài | Lỗi lặp lại đã sửa trước đó | Một chương mỗi phiên; N-1 |
| Văn phong AI đồng điệu | Câu mở đầu giống nhau, liệt kê ba ý, từ sáo | Lượt biên tập cuối; đọc to một số trang |
| Lộ nội dung chưa công bố | Dán bản thảo vào dịch vụ trực tuyến | Dùng công cụ offline (TeXtidote/LTeX); kiểm trích dẫn chỉ gửi DOI |

---

## 8. Việc có thể làm ngay

1. Cài `chktex` (Trọng chạy `sudo apt install chktex`); thử TeXtidote offline trên một chương.
2. Viết bảng thuật ngữ/claim dùng chung và brief cho các mục sẽ sửa trong §7b của `plan-report.md`.
3. Viết RS-1 (`check_submission_text.py`), mượn danh sách kiểm của `latex-formatting`.
4. Tạo prompt agent rà độc lập theo mẫu §6, dựa trên cách viết reviewer của `thesis-writer`. Có thể đặt thành skill
   dự án `.claude/skills/thesis-review/` sau khi thử vài lượt.
5. Đọc `SKILL.md` của `proofreading` trước khi quyết định có cài không.

---

## Nguồn

Skill và workflow:
- [ccam80/thesis-writer — reviewer](https://www.claudepluginhub.com/skills/ccam80-claude-thesis-writer/reviewer) · [formatter](https://skillsmp.com/creators/ccam80/thesis-writer/dist-claude-thesis-writer-skills-formatter) · [tổng quan plugin](https://www.claudepluginhub.com/plugins/ccam80-thesis-writer-dist-claude-thesis-writer)
- [bahayonghang/academic-writing-skills — latex-thesis-zh](https://claudemarketplaces.com/skills/bahayonghang/academic-writing-skills/latex-thesis-zh) · [latex-paper-en](https://claudemarketplaces.com/skills/bahayonghang/academic-writing-skills/latex-paper-en)
- [JakobThumm/proofreading](https://github.com/JakobThumm/proofreading)
- [lingzhi227 latex-formatting](https://www.skills.sh/lingzhi227/agent-research-skills/latex-formatting)
- [K-Dense-AI scientific-writing](https://www.skills.sh/k-dense-ai/claude-scientific-skills/writing) · [peer review](https://tessl.io/registry/skills/github/K-Dense-AI/claude-scientific-skills/scientific-writing/review)
- [ScholarAIO writing guide](https://zimoliao.github.io/scholaraio/guide/writing)
- [pedrohcgs/claude-code-my-workflow](https://psantanna.com/claude-code-my-workflow/workflow-guide)
- [Imbad0202/academic-research-skills](https://weihaoqu.github.io/learnAIDoc/wiki/academic-research-skills-imbad0202/)
- [David-Saeteros/claude-skills](https://github.com/David-Saeteros/claude-skills)
- [Claude Code Skills for Academic Research](https://lcrawfurd.github.io/claude-skills/)

Mẹo viết tài liệu dài với agent:
- [Agent configuration files (arXiv 2605.10039)](https://arxiv.org/pdf/2605.10039)
- [CLAUDE.md as codebase API](https://tianpan.co/blog/2026/04/13/claude-md-as-codebase-api)
- [Harvard Agentic Science — first project](https://ai.physics.harvard.edu/get-set-up/first-project)
- [Per-section briefs (DEV Community)](https://dev.to/lukasz_blania_4b7d226fa2a/per-section-briefs-how-to-stop-ai-agents-losing-the-plot-at-2000-words-431o)
- [Microsoft: LLMs degrade documents during long workflows (IT Brew)](https://www.itbrew.com/stories/microsoft-says-llms-degrade-documents-during-long-workflows)
- [WriteHERE: heterogeneous recursive planning (arXiv 2503.08275)](https://arxiv.org/html/2503.08275v3)

Công cụ kiểm tra:
- [TeXtidote](https://sylvainhalle.github.io/textidote/) · [releases](https://github.com/sylvainhalle/textidote/releases)
- [LTeX for VS Code](https://github.com/valentjn/vscode-ltex)
- [CheckIfExist (arXiv 2602.15871)](https://arxiv.org/abs/2602.15871)
- [BibTeX citation hallucinations, clibib (arXiv 2604.03159)](https://arxiv.org/pdf/2604.03159)
- [HALLMARK (arXiv 2607.18360)](https://arxiv.org/pdf/2607.18360)
- [arXiv tightens policy on hallucinated references (SMU Libraries)](https://library.smu.edu.sg/topics-insights/arxiv-tightens-policy-hallucinated-references-what-researchers-should-know-about)
