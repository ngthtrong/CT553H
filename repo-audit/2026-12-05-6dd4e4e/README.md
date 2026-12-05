# Kiểm kê trạng thái và ứng viên dọn dẹp CT553H

## Mốc và cách đọc

- Mốc cây Git được kiểm kê là `main` tại `6dd4e4e6eb087594b2a87dc744380896d34e47d6`. Danh sách bao gồm 19 ref trong checkout, gồm 5 nhánh local và 14 remote-tracking ref, trong đó một alias, tương ứng 13 commit đầu nhánh. Các ref `origin/*` là remote-tracking có trong checkout tại thời điểm kiểm kê.
- `coverage.tsv` có 55.236 vị trí tệp theo từng ref, cùng metadata của các nhóm ignored và tệp local. Các ref trùng commit vẫn có dòng riêng, nên số vị trí không phải số tệp khác nhau. Nhóm ignored được Git thu gọn theo thư mục, không phải tổng số file vật lý.
- Đã quét tự động 580 blob Markdown/RST/AsciiDoc và phân tích 1.921 blob JSON ứng viên theo tên và 1.446 blob JSON bổ sung ngoài tập đó, gồm `fit.json`, `test.json` và `model-card.json`. Hai tập đều ở ngoài hai cây skill. Có thêm 15 blob CSV/JSON/văn bản được kiểm cấu trúc. Mỗi blob trùng chỉ được đọc một lần; `coverage.tsv` giữ các vị trí tương ứng. Các con số dòng/khóa trích xuất thể hiện phép tìm tự động, không phải số quyết định độc lập.
- Các đoạn trạng thái, kết quả và quyết định của 296 Markdown trên main đã được các lượt rà đọc theo nhóm, gồm 126 `research/`, 11 `data/`, 60 `system/`, 55 `report/`, 7 `presentation/`, 24 `resources/`, 3 `reportTemplate/` và 10 tệp gốc. Đây là đọc các đoạn liên quan, chưa phải đọc tuyến tính toàn văn mọi tài liệu. Các nhánh cũ được rà theo blob và mức chi tiết ghi ở từng phần dưới.
- `status.tsv` có 12.523 dòng, gồm 58 dòng `M-` đã đối chiếu chọn lọc và 160 dòng `P-` theo từng mục kế hoạch. Các dòng `M-` là đối chiếu chọn lọc, `T-` là dòng văn bản khớp từ khóa, `J-` và `O-` là khóa JSON được trích, `P-` là trạng thái theo từng mục kế hoạch, `A-` là cấu trúc nguồn phụ. `T-`, `J-`, `O-`, `P-`, `A-` cần đọc ngữ cảnh trước khi coi là trạng thái hiện hành. Cột `nguon` dùng `commit:path`, cột `vi_tri` là dòng hoặc JSON Pointer. Có thể dùng `git show <commit>:<path>` để đọc bản đã ghim.
- `cleanup.tsv` là danh sách ứng viên và điều kiện, không phải danh sách đã được phép xóa. Cột số byte của nhóm trùng là kích thước bản sao logic tại các đường dẫn, không phải số dung lượng Git hay ổ đĩa chắc chắn thu hồi được.

Các file chi tiết gồm [độ phủ](coverage.tsv), [sổ trạng thái](status.tsv) và [ứng viên dọn dẹp](cleanup.tsv).

## Những kết quả cần chú ý

1. **PDF một mặt hiện bị lỗi cấu trúc.** `pdfinfo report/build/content/content.pdf` trả exit 1 vì không tìm được trailer/xref. File được Git theo dõi và hiện có SHA-256 `b69aa4dd24c763335cd051ccdba5b7e60b638ab7a278297e5b8a914e3cbed571`. Biên bản 05/12 ghi một bản kiểm thành công với SHA-256 `205471dded4d926ef54dc7c8b05d9c11e7c638d7f6c60e8aec0216c97d04c793`. Hai bản này có hash khác nhau. [Biên bản 05/12](../../report/report-validation-2026-12-05.md)
2. PDF hai mặt hiện đọc được bằng `pdfinfo`, có 208 trang và SHA-256 `22a141be300994130204e1ba93f2c6c16bd296dc82a17514dfd077dd281f60bd`. Biên bản 05/12 ghi 207 trang và hash `6353065b0b5ee9aa18fa3ac67e7aacb6c547b537848f53b3269c2c12adeda2be`. Các kiểm tra ghi trong biên bản gắn với bản dựng đã ghi, cần kiểm lại khi có bản dựng cuối.
3. `report/build/content/ThanhTrong-Report-Thesis.pdf` là file local 190 trang, 1.882.469 byte, SHA-256 `8cb89535b4d3ec76a57411f53703890ca5d14f08db27536ffe2ee282dbd3a9e3`. Hash này chính là hiện vật được biên bản rà số liệu dẫn tới. Giữ file hoặc một bản lưu cùng hash và provenance trước khi cân nhắc dọn. [Biên bản rà số liệu](../../report/numeric-issues-options-2026-12-02.md)
4. Biên bản 05/12 từng ghi chờ thư mục hình ML và JSON nghiệm thu accounts. Hai đầu vào này hiện có trong Git. README của hình vẫn ghi chưa tích hợp vào `.tex`, còn việc đưa số e2e vào bảng đích cần kiểm tiếp. [Biên bản](../../report/report-validation-2026-12-05.md), [hình ML](../../report/assets/figures/ml-pipeline/README.md), [nghiệm thu accounts](../../system/app/acceptance-system-2026-12-02.json)
5. D-4 ghi tác giả đóng G2 trong phạm vi development, GVHD chưa ghi nhận tại thời điểm lập. G3 và `scientific_status` của campaign giữ phạm vi riêng. Chỉ mục nghiên cứu còn mô tả trước D-4 và serving 18/11. [D-4](../../research/g2-acceptance-2026-11-07/d4-decision-2026-11-17.md), [chỉ mục nghiên cứu](../../research/README.md)
6. Kết quả phần mềm ngày 02/12 và kiểm tay ngày 05/12 là các mốc khác nhau. Biên bản 02/12 ghi Vitest toàn bộ bị timeout khi máy tải, chạy lại riêng 77/77; lượt 05/12 ghi axe/bàn phím nhưng chưa dùng NVDA/Orca. Mã tại HEAD có xử lý A-1/A-2; tài liệu đang sửa local ghi thêm kết quả và cần được đối chiếu sau khi phiên khác hoàn tất. [Nghiệm thu](../../system/app/acceptance-system-2026-12-02.md), [kiểm tay](../../system/app/manual-checks-2026-12-05.md)

## Nội dung cần cập nhật hoặc đánh dấu lại mốc

| Vị trí | Kết quả đối chiếu | Đề xuất khi xử lý tài liệu |
| --- | --- | --- |
| `README.md:7-16` | Chỉ mục còn các mốc cũ về G2, migration `0010`, D-S1 và báo cáo | Cập nhật phần chỉ mục hiện hành, giữ ngày và bằng chứng của các snapshot |
| `research/README.md:3` và README roadmap | Nêu G2 chưa có quyết định, serving cũ | Bổ sung D-4 và dẫn biên bản serving riêng |
| `system/README.md:5,13,29,84`, `system/app/README.md:8` | Còn mô tả baseline và accounts chưa vào phạm vi | Đối chiếu SRS, mã, plan và nghiệm thu 02/12 trước khi cập nhật |
| `system/test-plan.md:3`, `plan-system.md:387,610-627,689-702` | Tổng kết/pending cũ hơn các mục và biên bản phía sau | Sửa phần tổng kết theo evidence có ngày, giữ nhật ký và các biên bản cũ |
| `data/README.md:13` | Header ghi thao tác gần nhất 17/11 nhưng cùng sổ có nhật ký 23/11 | Đối chiếu sổ và dữ liệu trước khi cập nhật metadata |
| `report/README.md:22-27,115-128`, `plan-report.md` phần mở đầu | Đầu mục luận văn chưa phản ánh đầy đủ đợt 05/12 | Bổ sung status cùng hash và phạm vi bản dựng đã kiểm |
| `presentation/research-report/README.md:13-24`, `report/thesis-terms.md:34` | Nguồn tên/thuật ngữ cấu hình chưa theo mốc mới | Đối chiếu generator, deck thực tế và cấu hình local accounts |
| `tmp.md:29-55,116-125` | Ghi chú điều phối cũ nằm cùng ghi chú và ảnh của tác giả | Chỉ tách/đánh dấu phần trạng thái sau khi kiểm từng nội dung |
| `report/assets/diagrams/diagram-index.md:72-83` | Bảng hình là snapshot cũ; V6 có trạng thái hoàn thành 23/10 và các PNG V2/V6 hiện được theo dõi | Bổ sung dẫn chiếu mốc mới, giữ biên bản thiết kế gốc |

Các biên bản nghiệm thu, protocol, manifest và quyết định có ngày cần được giữ theo vai trò provenance. Ví dụ phần cũ của `research/lora-refit-transfer-2026-11-16/README.md:30-34` đã được chính đầu file đánh dấu là lịch sử, còn checklist hoàn tất nằm ở cuối file.

## Nhóm ứng viên file và thư mục

- Năm đường dẫn cache đã kiểm tra Git ignore là `.ruff_cache/`, `system/app/.ruff_cache/`, `system/app/.pytest_cache/`, `system/app/backend/api/__pycache__/` và `research/lora-refit-transfer-2026-11-16/__pycache__/`. Đây là ứng viên có thể tạo lại khi công cụ chạy. Cần chọn đúng thư mục và kiểm hoạt động cùng thời điểm trước khi dọn.
- Có 3.324 cặp cùng đường dẫn tương đối, cùng Git blob và mode giữa `.agents/skills/` và `.claude/skills/`. Còn 8 cặp khác, 2 file riêng cây `.agents` và 74 file riêng cây `.claude`. Hai cây thuộc hai nơi tìm skill, vì vậy từng cặp trong `cleanup.tsv` đang ở mức **cần xác minh consumer**.
- Ngoài hai cây skill, có 110 nhóm trùng blob và mode tại HEAD, trong đó một nhóm file rỗng. Có thêm 91 nhóm đường dẫn trùng ở các tip lịch sử mà cấu hình nhóm đó không có ở HEAD. Mỗi nhóm được liệt kê trong `cleanup.tsv`; một số là manifest campaign, template, ảnh báo cáo hoặc test có vai trò riêng.
- `data/`, `research/*/output/`, `research/*/local/`, `system/app/.data/`, `.venv/` và `node_modules/` có dữ liệu, checkpoint, môi trường hoặc phụ thuộc vận hành. Các nhóm này cần kiểm provenance, consumer và khả năng phục hồi trước khi chọn file cụ thể. Số `du` quan sát được gồm `.venv/` khoảng 2,0 GiB, `system/app/.data/` khoảng 2,2 GiB và `node_modules/` khoảng 336 MiB.
- Hai PDF sơ đồ cũ trong `report/assets/diagrams/campaign/` đã được thay trong phần luận văn, nhưng README còn liên kết và script validation còn duyệt chúng. Các PDF trong `report/build/` và `reportTemplate/build/` có file được Git theo dõi, nên cần xét từng file.
- Các tip cũ chứa 40 đường dẫn `:Zone.Identifier` duy nhất. Không có đường dẫn dạng này được theo dõi tại HEAD. Những file này thuộc các tip lưu trữ, việc thay tip hay lịch sử cần được xác định riêng.

## Độ phủ và giới hạn

Các đoạn trạng thái trong 126 Markdown `research/` và 11 Markdown `data/` trên main được rà theo nhóm. Với archive `backup-before-clean`, lượt rà đã xem các đoạn status/decision/result của 43 Markdown khác blob hoặc chỉ có tại archive. Với nhánh `report`, lượt rà đã xem 39 blob khác main, trong đó có 6 blob trùng archive. Với `origin/run`, đã so ba blob Markdown khác main. Các đầu nhánh lịch sử khác đã được liệt kê trong `coverage.tsv`; phần diễn giải chọn lọc và trạng thái chưa đối chiếu được đánh dấu ở `status.tsv`.

Tám tip `origin/claude/*` có 489 lượt đường dẫn Markdown/JSON ngoài cây công cụ, tương ứng 102 blob. Lượt rà xem tiêu đề và tối đa bốn dòng trạng thái mỗi blob, đọc sâu hơn các quyết định và kết quả tiêu biểu về SIRT, RTK–ATP, TME senescence và quản lý chi tiêu. Có 23 blob chỉ xuất hiện ở một trong tám tip. Các ghi chú nghiên cứu phụ trợ và cấu trúc JSON ngoài những khóa đã nêu còn cần đọc sâu nếu dùng làm căn cứ.

Các JSON đã được parse và trích các khóa trạng thái thường gặp. Con số, bảng CSV, notebooks, binary, dữ liệu ignored, phụ thuộc động và runtime chưa được đối chiếu toàn diện. Không kiểm tra trực tiếp remote, Docker, tiến trình Windows, thiết bị đọc màn hình hoặc tính tái tạo của mọi artifact. Kết quả đo và nghiệm thu nêu trên là bằng chứng có sẵn, trừ các phép đọc `pdfinfo`, SHA-256, Git và metadata được ghi rõ trong lượt này.

Ở lần kiểm worktree sau, đã quan sát hai tệp sửa đổi `system/app/DEVIATIONS.md` và `system/app/tests/test_properties.py`, cùng file untracked `system/app/tests/results/projects-listing-perf-2026-12-05b.json`. `coverage.tsv` ghi snapshot SHA-256 của các file này ở thời điểm đọc. Mốc main đã ghim và nội dung local có thể tiếp tục thay đổi.

## Prompt và phân công đã dùng

Ba lượt rà dùng **GPT-6 Luna** theo ba phạm vi độc lập là nghiên cứu/dữ liệu, hệ thống, và nhánh lịch sử/ứng viên trùng lặp. Phần báo cáo, trình bày và các nguồn còn lại được giao tiếp cho Luna sau lượt hệ thống. Nội dung chung của prompt yêu cầu đọc `AGENTS.md` và `CLAUDE.md`, chốt SHA từng tip, so blob để tránh đọc lặp, đối chiếu trạng thái đến dòng hoặc khóa JSON, ghi rõ phần chưa đọc và kiểm phụ thuộc trước mọi đề xuất dọn. Các agent chỉ đọc và gửi bằng chứng về phiên điều phối. Phiên điều phối tạo bốn file của bộ kiểm kê và kiểm tra lại các phát hiện trọng yếu.

## Trạng thái Git và worktree

Lúc bắt đầu ngày 05/12 lúc khoảng 14:47 Asia/Taipei, `main` ở commit đã ghim và có một tệp untracked `system/app/tests/results/projects-listing-perf-2026-12-05b.json`.

Lúc kiểm lại 05/12/2026 15:09:49 CST:

```text
## main...origin/main
 M system/app/DEVIATIONS.md
 M system/app/tests/test_properties.py
?? repo-audit/
?? system/app/tests/results/projects-listing-perf-2026-12-05b.json
```

`repo-audit/` là hồ sơ của lượt kiểm kê này. Hai tệp `system/app/` được quan sát ở trạng thái sửa đổi khi kiểm lại, không do lượt kiểm kê sửa. Mốc hash của chúng và của JSON untracked được ghi ở `coverage.tsv`.

```text
worktree /home/ngthtrong/CT553H
HEAD 6dd4e4e6eb087594b2a87dc744380896d34e47d6
branch refs/heads/main
```

## Các ref tại mốc kiểm kê

| Ref trong checkout | Commit | Ghi chú |
| --- | --- | --- |
| `refs/heads/backup-before-clean` | `b4fada8b0ee63712844e2162e8f42b082744cf31` | ref trực tiếp |
| `refs/heads/claude/frosty-chatterjee-c704a0` | `40f28bcea25cf01bb1bebeed52a223e22445227a` | ref trực tiếp |
| `refs/heads/clean` | `b4fada8b0ee63712844e2162e8f42b082744cf31` | ref trực tiếp |
| `refs/heads/main` | `6dd4e4e6eb087594b2a87dc744380896d34e47d6` | ref trực tiếp |
| `refs/heads/report` | `0c75af1ae28aa6a68a88464e3ca05be5c456e541` | ref trực tiếp |
| `refs/remotes/origin/HEAD` | `6dd4e4e6eb087594b2a87dc744380896d34e47d6` | alias của `refs/remotes/origin/main` |
| `refs/remotes/origin/backup-before-clean` | `b4fada8b0ee63712844e2162e8f42b082744cf31` | ref trực tiếp |
| `refs/remotes/origin/claude/fix-topic-recommendation` | `cf9c3bcc1b168ebf920011af1c56b51803faa8e6` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-69ub32` | `5d3e99c30c84c616886b96d743762ffa3d2629fe` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-j3gtjc` | `92411530772dc804e5641d36d0e401a03f50fa43` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-l271f1` | `8da01f7dcc0e96b15a36a110aefc93e778a5d271` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-lt4kyx` | `9d71ca44dc8122f27feb666edc64c6b402f84aa3` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-n1hgtw` | `b8447eb21667c576d128bc920221bea15bdeb755` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-wqsa6w` | `583e7834cb6c99d3d704cf6243a00d0e06663d19` | ref trực tiếp |
| `refs/remotes/origin/claude/project-thread-xp2nyo` | `966a68c7e5e8ec541829ae472703a506eede385d` | ref trực tiếp |
| `refs/remotes/origin/clean` | `b4fada8b0ee63712844e2162e8f42b082744cf31` | ref trực tiếp |
| `refs/remotes/origin/main` | `6dd4e4e6eb087594b2a87dc744380896d34e47d6` | ref trực tiếp |
| `refs/remotes/origin/report` | `0c75af1ae28aa6a68a88464e3ca05be5c456e541` | ref trực tiếp |
| `refs/remotes/origin/run` | `b8872c9492a34772626bb26980d9730a4eceedd3` | ref trực tiếp |
