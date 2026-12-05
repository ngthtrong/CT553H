# Kế hoạch tổng thể hoàn thiện hệ thống trước bảo vệ 15/12/2026

> Người thực hiện theo từng gói dùng `superpowers:subagent-driven-development`. Mỗi gói có phạm vi tệp, điều kiện bắt đầu, đầu ra và kiểm tra riêng. Đây là kế hoạch điều phối từ snapshot ngày 05/12/2026.

**Mục tiêu.** Có một bản Docker local ở `accounts` với bằng chứng nghiệm thu của cùng một phiên bản mã. Chốt phạm vi chỉnh UI trước 08/12 và bàn giao hồ sơ phù hợp cho luận văn.

**Cách tổ chức.** Một người điều phối xác nhận baseline, tích hợp diff và sở hữu lượt nghiệm thu cuối. Các gói rà tài liệu, thu bằng chứng tĩnh và rà nội dung song ngữ có thể chạy song song. Các lượt dùng chung Docker, trình duyệt, ảnh chuẩn hoặc build luận văn chạy tuần tự.

**Stack.** FastAPI, PostgreSQL 16, Docker Compose, React/TypeScript/Vite, pytest/Hypothesis, Vitest, Playwright và axe.

**Nguồn phạm vi.** [Kế hoạch hệ thống](../plan-system.md), [kế hoạch UI P0–P5](plan-ui-review-2026-12-05.md), [bàn giao master](../handoff-master-2026-12-05.md), [bàn giao khối D](handoff-blockD-2026-11-30.md), [nghiệm thu 02/12](app/acceptance-system-2026-12-02.md) và [kiểm tay 05/12](app/manual-checks-2026-12-05.md).

## 1. Baseline và phạm vi

- `HEAD` khi lập kế hoạch là `6dd4e4e`. A-1/A-2 và tối ưu đếm dự án đã có mã và test ở commit này. Ghi chú “chưa sửa” trong kế hoạch UI và biên bản kiểm tay là trạng thái trước bản mã đó. P0 chỉ đóng sau khi S0 xác nhận bằng chứng trên bản thử. Worktree còn thay đổi trong `app/DEVIATIONS.md`, `app/tests/test_properties.py` và JSON đo hiệu năng lượt b. Gói P0 đối chiếu chúng với phiên đang sở hữu thay đổi trước khi cập nhật.
- Stack Docker local chuẩn ở `accounts`, schema `0013`, LoRA-D làm model mặc định theo biên bản local. Khóa một phiên bản ứng dụng cho bản nộp, giữ dữ liệu và cấu hình phục vụ của stack chính. E2E npz dùng cấu hình của stack thử.
- Giữ thứ tự DOM của nhãn miền/giới hạn trước giá trị, tên biến cố cạnh xác suất, thang màu khoa học, ghi công và miễn trừ trong export. W-6 dạng ghi công ngắn đã duyệt. Dùng component/token hiện có. Khi thực sự cần đổi API, cập nhật `openapi.yaml` trước rồi chạy `npm run gen:api`.
- D11 vẫn tạm hoãn. Giữ `scientific_status` và các quyết định phục vụ. Công việc trên dữ liệu thật, commit/push và thu hồi hạ tầng theo đúng phạm vi đã được Trọng cho phép.

**Phương án đề xuất.** Hoàn tất P0 và lấy bằng chứng P1–P2 cho cả EN/VI, sau đó quyết định P3–P4 dựa trên những lỗi làm gián đoạn tác vụ, gây hiểu sai kết quả hoặc ảnh hưởng khả năng truy cập. Phương án dừng ở P2 vẫn có hồ sơ P0 và backlog xếp hạng. Phương án tới P4 chọn tối đa 5–8 mục sau P2 và giữ đủ thời gian kiểm hồi quy. Phạm vi chính thức, phương án NVDA/Orca và việc thay ảnh luận văn do Trọng chốt.

## 2. Lịch dự kiến

| Mốc | Công việc | Điều kiện chuyển bước |
| --- | --- | --- |
| 05–06/12 | P0 xác nhận bản sửa, xác định stack thử. Rà `PROP-04`, F1–F3 và tài liệu hiện trạng song song. | Có commit và môi trường kiểm gắn với bằng chứng. Có người sở hữu stack thử. |
| 06–08/12 | P1 chụp hiện trạng khi P0 đã có biên bản và phạm vi EN/VI đã chốt. P2 lập backlog từ ảnh và kết quả kiểm. Soát bản dịch song song nếu EN/VI được chọn. | Trước 08/12 chốt dừng P2 hay làm P4, cách kiểm trình đọc màn hình và ảnh luận văn. Nếu tiếp tục, Trọng duyệt danh sách P3 từ backlog. |
| 09–11/12 | Sửa các mục P3 đã chọn theo nhóm tệp. Hoàn tất các hạng mục E2E đã chọn trước khi khóa phiên bản. | Mỗi sửa đổi có kiểm tra tái hiện, bằng chứng trước/sau và diff đã rà. |
| 12–13/12 | P4 chạy hồi quy, kiểm ảnh chuẩn và E2E hai cấu hình model. Ghi biên bản mới. | Chốt mã, bộ ảnh và số đo cùng phiên bản. Khoảng thời gian này là cửa sổ dự kiến, gồm phần đệm cho lượt chạy lại. |
| 14/12 | P5 kiểm người dùng và bàn giao ảnh/biên bản cho phiên luận văn đã được chọn. | Ảnh khớp bản đã khóa. Nếu có cập nhật báo cáo, kiểm PDF và dẫn chiếu hình. |
| 15/12 | Bảo vệ với bản đã xác nhận. | Nếu lượt cuối bị chặn, ghi tính năng/ca còn thiếu bằng chứng và dùng bản có hồ sơ phù hợp gần nhất cho demo. |

Cộng theo từng pha UI cho kết quả **1,75 ngày công** đến P2, **4,75 ngày công** đến P4 và **5,25 ngày công** nếu tính thêm 0,5 ngày của P5. Con số 5,25 trong kế hoạch UI ban đầu được đặt ở mốc P0–P4. Đây là ước lượng công, chưa dự báo thời gian chờ duyệt, lịch dùng máy và thời gian chạy lại. Phần server, bảo mật E2E và D11 có khối lượng riêng.

## 3. Gói việc server và vận hành

### S0 — Nghiệm thu P0 và hiệu năng danh sách dự án

**Tệp.** `app/backend/api/workspace_store.py`, `app/tests/test_workspace_schema.py`, `app/tests/results/projects-listing-perf-2026-12-05b.json`, `app/frontend/src/components/{AdminUsers.tsx,ui/index.tsx}`, `app/frontend/tests/auth.test.tsx`, biên bản ngày 05/12.

- [ ] Ghim commit bằng `git rev-parse HEAD`. Ghi ID ảnh của API/worker/web bằng `docker inspect --format '{{.Image}}' <container>`, model ID và hash từ `GET /healthz`, chế độ accounts từ `GET /v1/auth/me` và schema qua truy vấn chỉ đọc bảng `alembic_version`. Đối chiếu dữ liệu đã lưu ngày 05/12 trước khi quyết định đo lại.
- [ ] Để dựng bản thử, dùng thủ tục Compose có project chỉ định, volume, tag ảnh và cổng loopback riêng. Trong override thử, API/worker/ETL dùng cùng tag backend riêng, web dùng tag riêng vì Compose gốc ghim tag dùng chung. Đặt `DF_PUBLIC_ORIGIN` và `E2E_BASE_URL` khớp cổng thử. Xác nhận project, volume, cổng, DB đích và đường dẫn artifact trước lệnh build/chạy test/dọn tài nguyên. Các target mặc định `docker-up`/`docker-down` điều khiển stack chính nếu gọi trực tiếp. Dùng fixture hoặc bản sao đã được phép.
- [ ] Từ `system/app`, chạy `PYTHONPATH=backend DF_TEST_BACKEND=sqlite .venv/bin/python -m pytest -q tests/test_workspace_schema.py::test_project_list_counts_a_page_in_three_statements_and_agrees_with_the_per_project_count`. Chạy lại ca này với `DF_TEST_BACKEND=postgresql` và `DF_TEST_PG_URL` của PostgreSQL thử, theo `tests/conftest.py`. Ca này kiểm số đếm từng dự án và 4 câu đếm (một đếm tổng, ba đếm theo trang); tổng 5 lệnh cả trang và các chế độ sắp xếp lấy từ JSON đo.
- [ ] Từ `app/frontend`, chạy `npm test -- tests/auth.test.tsx`, `npm run typecheck` và `npm run lint`. Kiểm trình duyệt ở Accounts bằng bàn phím, Tab đến nút đã có tên theo tài khoản, Enter mở Limits, Escape trả focus đúng nút. Kiểm Cancel/Save trên dữ liệu thử và ghi kết quả axe sau bản sửa.
- [ ] Chốt P0 bằng biên bản gắn với commit/image và đường dẫn kết quả. Ghi rõ số đo **77 → 5 lệnh**, **108 → 12 ms** là trên bản sao cho trang mặc định 113 dự án, trung vị của 7 lượt đo mã API và CSDL. Ghi kết quả A-1/A-2 ở biên bản mới và dẫn chiếu từ mục theo dõi. Theo dõi `sort=analyses` ở quy mô lớn, dùng schema `0013`.

### S1 — Chất lượng test backend

**Tệp.** `app/tests/test_properties.py`, ca `test_prop04_predict_answers_200_or_a_coded_422_never_5xx`.

- [ ] Rà diff có sẵn cùng chủ sở hữu. Đối chiếu trường hợp chuỗi ngắn trùng nội dung thông báo cố định với một chuỗi nhận diện đủ dài. Giữ các kiểm 200/422, mã lỗi và yêu cầu đầu vào không bị phản hồi.
- [ ] Chạy `PYTHONPATH=backend .venv/bin/python -m pytest -q tests/test_properties.py` ở `system/app`. Khi tích hợp, ghi kết quả từng chế độ auth đã chạy và dùng fixture database riêng. Đầu ra là kết luận rõ phần nào là sửa phép kiểm, phần nào có bằng chứng lỗi API nếu phát hiện.

### S2 — F1/F2/F3 và rà bảo mật phòng thủ

**Tệp.** `app/Makefile`, `app/frontend/e2e/real-auth.ts`, `app/frontend/playwright.config.ts`, `app/frontend/e2e/real.spec.ts` và hướng dẫn E2E trong `app/README.md`.

- [ ] **F1** giữ quyền tệp phiên 0600 và thư mục riêng. Xác định cơ chế dọn sau lượt chạy, kiểm bằng hai lượt thử thành công và thất bại. Kiểm phạm vi dọn chỉ gồm artifact phiên của lượt thử; log và ảnh có thể dùng để điều tra vẫn còn.
- [ ] **F2** chốt định dạng tệp và thứ tự ưu tiên: đề xuất biến môi trường đã đặt được ưu tiên, tệp ngoài repo chỉ bổ sung giá trị còn thiếu. Dùng cách đọc giá trị dữ liệu trực tiếp cho `E2E_EMAIL`/`E2E_PASSWORD` và cập nhật hướng dẫn tương ứng. Dùng fixture giả có khoảng trắng, dấu nháy, ký tự đặc biệt, dòng trống và tệp thiếu để xác nhận giá trị đi nguyên vẹn tới harness. Kiểm cả đường local không có tệp.
- [ ] **F3** lập bảng ca nào cần quyền quản trị theo thao tác thật trong test. Chạy ca nghiên cứu với vai trò Nhà nghiên cứu trên stack thử. Dùng tài khoản Admin riêng cho ca cần quyền Admin nếu có. Xác nhận phân quyền và dữ liệu dự án thử đúng mong đợi trước khi đưa vào lượt tích hợp.
- [ ] Đối chiếu diff phạm vi review, xác thực/phân quyền, vòng đời tệp phiên và cấu hình E2E. Nếu session có skill `security-review`, ghi phiên bản mã và kết quả đúng tên quy trình đã chạy. Lượt quét phụ thuộc hoặc công cụ phân tích tĩnh chỉ ghi ở mức đã thực hiện và trong phạm vi được giao.
- [ ] Kiểm `npm run typecheck`, `npm run lint` và `make -C system/app docker-e2e E2E_BASE_URL=<url-stack-thử>` với fixture và thông tin đăng nhập thử. Chạy E2E ghi dữ liệu trên stack thử nêu ở S0, dùng bản checkout thử cho lượt có NF-06 như U4. Bàn giao diff theo phạm vi đã chọn, ca thiếu bằng chứng và các lý do nếu còn mở.

### S3 — Tài liệu và trạng thái nghiệm thu

**Tệp.** `system/README.md`, `app/README.md`, `test-plan.md`, `../plan-system.md`, `app/DEVIATIONS.md`.

- [ ] Cập nhật phần tổng kết theo bằng chứng có ngày. Phân biệt stack Docker local ở `accounts`, chế độ `local` cho dev/test và profile `public` đã kiểm local. Ghi cổng miền A+B đã có trong ứng dụng và trạng thái ghi nhận của GVHD theo hồ sơ hiện có.
- [ ] Giữ biên bản đo lịch sử, kiểm đường dẫn và các số liệu được trích. Sau P4, một người tích hợp log nghiệm thu và các cập nhật `DEVIATIONS.md`. Nếu chọn dừng P2, log rõ phạm vi đã chạy cùng backlog.

### S4 — D11 khi Trọng mở lại

- [ ] Đối chiếu [bàn giao khối D](handoff-blockD-2026-11-30.md) và [runbook](DEPLOY.md). Chốt máy, biên bản model, tài khoản dịch vụ, tên miền/DNS, SMTP, cảnh báo chi phí và tile Guest.
- [ ] Sau cấu hình thử, kiểm HTTPS, e-mail, phân quyền từ ngoài, hiệu năng ARM; thử `age` và khôi phục trên máy khác. Đầu ra là `acceptance-deploy-<ngày>.{md,json}`. Phạm vi CLI/client xác thực và mở rộng hạn mức là quyết định riêng nếu cần.

## 4. Gói việc giao diện

### U1 — P1 kiểm kê và chụp

**Đầu ra.** `app/docs/ui-review-2026-12-05/{index.md,axe.json,ảnh}`. Công cụ chính là Playwright, axe và `webapp-testing` nếu session thấy skill. Mã chụp và mock hiện có nằm trong `app/frontend/e2e/`.

- [ ] Lập ma trận màn, 1440/768/390/360 px, theme sáng/tối, ngôn ngữ được chọn và trạng thái. Ưu tiên **Guest**, **Admin 390 px** và **bản Việt nếu được chọn**. Mỗi hàng ghi URL/luồng, fixture, viewport, theme, ngôn ngữ, môi trường và liên kết ảnh. Đánh dấu phần chưa chạy.
- [ ] Chụp luồng tạo phân tích/tile, kết quả và shortlist, job + footprint, Import/Compare, Projects/Project, Model/Evaluation, xác thực, Account/Admin, Privacy/Terms, Guest và Styleguide theo ma trận. Dùng route trong `src/App.tsx`, gồm `/` với ngữ cảnh Khách cho Guest, `/admin` với Admin, `/result/uniprot/:acc/:n` cho kết quả tile và `/jobs/:id` cho footprint. Dùng `npm run dev:mock` từ frontend cho lỗi, tải lâu, partial và dữ liệu dài. Styleguide thuộc môi trường dev và nằm ngoài phạm vi i18n.
- [ ] Dùng Playwright với script chụp riêng cho ma trận U1. Script nhận URL mock/stack thử, thư mục đầu ra U1, viewport và ngôn ngữ theo hàng. Dùng các browser context riêng cho Khách và Admin, xác minh ngôn ngữ trên `html[lang]` trước khi chụp và ghi thông báo sau thao tác quản trị trên dữ liệu thử. Đo tương phản trên trình duyệt vì test màn VI trong jsdom tắt quy tắc này. Các spec `visual.spec.ts` và `screenshots.spec.ts` chỉ là nguồn kịch bản có sẵn cho một phần phạm vi. `make docker-e2e` chạy `real.spec.ts`.
- [ ] Kiểm tải danh sách dự án sau S0, thông báo Admin sau thao tác, 3D với tile nhỏ trong protein dài và ca fragment nếu fixture có sẵn. Đối chiếu lỗi console, trạng thái DOM và phần màn bị che/tràn.

### U2 — P2 xếp hạng và duyệt nội dung

**Đầu ra.** `app/ui-review-2026-12-05.md` và ghi chú duyệt tại `app/i18n-review-2026-11-29.md` khi Trọng duyệt.

- [ ] Dùng `impeccable`, `ui-ux-pro-max` và `design-system` đối chiếu Workspace UI v2 và `app/frontend/src/styles/tokens.css`. Mỗi mục gồm tác vụ, điều kiện tái hiện, ảnh, mức ảnh hưởng, tệp có thể sửa và ca kiểm dự kiến. Xem A-3/A-4/A-5, 3D, tràn chữ, thông báo Admin, focus theme tối và trạng thái Projects theo bằng chứng. Khi mức ảnh hưởng thấp hoặc hành vi được chấp nhận, ghi lý do giữ.
- [ ] Soát 174 câu khoa học/cảnh báo và 23 câu mới về tài khoản/quyền riêng tư. Khoanh câu còn tiếng Anh theo `tx()`/`useT()`, thuật ngữ quanh `public configuration` và chỗ tràn chữ. Đưa câu giữ nguyên nghĩa và danh sách chờ duyệt cho Trọng; cập nhật từ điển sau khi câu đã được duyệt.
- [ ] Nếu tiếp tục P3, chốt danh sách tối đa 5–8 mục. Với mỗi mục lập checklist tệp, hành vi mong đợi, ảnh đối chiếu và test trước khi giao agent sửa.

### U3 — P3 sửa mục đã chọn

- [ ] Trong `system/app/frontend`, giao nhóm Account/Admin vào `src/components/AdminUsers.tsx`, `src/pages/AccountPages.tsx`, `tests/auth.test.tsx` khi phù hợp. Giao 3D vào `src/components/StructureViewer.tsx` và `tests/structure.test.tsx` nếu nằm trong danh sách. Để một người sở hữu các file CSS chung và từ điển `src/i18n/vi/*.json`. Gói Projects dùng `src/pages/ProjectsPage.tsx` và test workspace tương ứng.
- [ ] Mỗi thay đổi chạy test liên quan và chụp ảnh trước/sau cùng fixture theo tiêu chí bằng chứng của UX-11. Tái sử dụng ca UX-11/UX-12 theo phạm vi hiện có trong [test-plan](test-plan.md). Khi cần ca hồi quy mới, đặt tên theo hành vi và đăng ký mã riêng nếu thêm vào bảng truy vết. Với ca 3D, kiểm chế độ tô, lựa chọn hai chiều giữa cấu trúc và ma trận, các trạng thái cấu trúc vắng và fragment trong phạm vi fixture. Với sửa nội dung và bố cục, kiểm nhãn giới hạn đứng trước điểm, xác suất có tên biến cố, dữ liệu/ghi công vẫn hiện đầy đủ. Gửi người điều phối tích hợp theo từng nhóm tệp.

### U4 — P4 kiểm tích hợp và cập nhật ảnh chuẩn

- [ ] Từ `app/frontend`, chạy `npm run typecheck`, `npm run lint`, `npm run check:api`, `npm test`, `npm run e2e` tuần tự khi máy rảnh. Từ gốc repo chạy `make -C system/app contract` và kiểm pytest backend trên môi trường test. Nếu Vitest timeout, ghi ca, thời lượng, tải máy, chạy chọn lọc để chẩn đoán rồi chạy toàn bộ lại. Ghi riêng kết quả chọn lọc và toàn suite.
- [ ] Xem diff từ `npm run e2e -- e2e/visual.spec.ts --project=chromium-desktop` ở các viewport/theme liên quan, sau đó cập nhật có chủ đích từng ảnh cần thay và chạy lại kiểm ảnh. Xác nhận Playwright dùng Vite mock đúng cổng trước khi chạy vì cấu hình cho phép dùng lại server. Kiểm axe trên các màn P1/P3 cùng phương thức và dữ liệu tương đương. Ghi kết quả UX-12 theo tiêu chí 0 vi phạm serious/critical trong phạm vi đã kiểm.
- [ ] Chạy `docker-e2e` ở `accounts` hai lượt trên cấu hình thử: LoRA-D mặc định và ridge npz mặc định, có hai model khả dụng cho MSEL/CMP. Ghim model từ `/healthz` từng lượt và ghi lý do các ca skip. NF-06 ghi cứng vào `app/tests/results/nf06-real.json` và chạy với mặc định npz, nên chạy lượt npz trong bản checkout thử để số lịch sử ở cây chính được giữ. Lưu bản ghi mới theo ngày cùng thông tin môi trường thực tế. Ghi rõ môi trường nếu chỉ chạy được một cấu hình.
- [ ] Lập `app/acceptance-system-<ngày>.{md,json}` mới với commit/image, auth/schema/model, test chạy/bỏ qua/lỗi, tải máy, ảnh và mục còn mở. Dùng biên bản đã lưu cho truy vết luận văn và demo.

### U5 — P5 kiểm người dùng và bàn giao luận văn

- [ ] Trọng chọn NVDA/Orca hoặc mức kiểm thay thế. Kiểm luồng đăng nhập → ô ma trận → shortlist → Accounts, đọc banner/nhãn trước số và thông báo trạng thái. Nếu dùng axe, bàn phím và cây truy cập, ghi phạm vi chấp nhận và để A11Y-03 (S1–S6) `NOT_RUN` cho đến khi dùng trình đọc màn hình thật. Ghi tình trạng màu/focus, 3D và các ca bàn phím thật ở lượt kiểm mới, đối chiếu [biên bản accessibility](app/a11y-manual-2026-11-29.md).
- [ ] Nếu Trọng chọn cập nhật ảnh, chụp ảnh quản trị và các hình 3.12/3.14/3.18, A.1–A.4 bị ảnh hưởng trên bản đã khóa. Cho bộ ảnh 1440 px sáng/tối có sẵn, dùng `SCREENSHOTS=1 E2E_REAL=1 E2E_BASE_URL=<url-stack-thử> npx playwright test --project=chromium-desktop e2e/screenshots.spec.ts` từ frontend của bản checkout thử với tài khoản thử đã cấp qua môi trường. Spec ghi vào `app/docs/screenshots/` và tạo dữ liệu trên backend đích. Dùng script U1 đã điều chỉnh cho ảnh Admin hoặc kích thước khác khi cần. Giao phiên báo cáo chọn ảnh, cập nhật dẫn chiếu, chạy `make -C report all`, `make -C report check` và kiểm PDF theo `CLAUDE.md`. Số E2E accounts 02/12 đã có trong bảng sinh tự động; cập nhật thêm khi biên bản mới được chọn để đưa vào luận văn.

## 5. Giao subagent và kiểm soát chi phí

Bảng sau là phân công đề xuất cho đợt thực hiện này theo yêu cầu dùng subagent chi phí thấp. Phiên hệ thống và phiên báo cáo trong hồ sơ bàn giao vẫn là đầu mối điều phối tài nguyên và thay đổi đang làm dở.

| Gói | Model đề xuất | Phạm vi giao và cách nhận đầu ra |
| --- | --- | --- |
| S0/S1 | `gpt-6-luna`, effort medium | Giao một agent kiểm baseline, lệnh kiểm chọn lọc và diff backend. Agent trả bảng commit, ca kiểm, kết quả và giới hạn. Người điều phối dùng Docker khi tới lượt stack thử. |
| U1 | `gpt-6-luna`, effort medium | Giao một agent sở hữu lượt Playwright và thư mục ảnh khi đã chốt phạm vi. Đầu ra là ma trận, ảnh và axe. |
| U2 | `gpt-6-luna`, effort max | Giao bằng chứng P1, quy tắc UI và phạm vi, lấy backlog có dẫn ảnh và phạm vi sửa. Soát ý nghĩa khoa học và cam kết riêng tư với Trọng. |
| S2 hoặc U3 | `gpt-6-luna`, effort medium; max cho gói nhiều phụ thuộc | Sau khi chốt từng gói, gửi đúng tập tệp, baseline, hành vi và lệnh test. Agent bàn giao diff và log tối thiểu. Người điều phối rà thay đổi về quyền, cấu hình hoặc hợp đồng trước khi tích hợp. |
| S3 | `gpt-6-luna`, effort low | Giao đối chiếu tài liệu khi dữ kiện đã chốt, song song với kiểm soát chất lượng. Một người hợp nhất những tệp log chung. |
| U4/U5/S4 | Người điều phối, Trọng và phiên báo cáo theo phạm vi | Giữ một lượt kiểm tích hợp và một bộ bằng chứng chính. Dùng agent cho phân tích log hoặc rà ảnh theo phần độc lập khi cần. |

Mỗi agent nhận gói nhỏ và đường dẫn trực tiếp, với ngữ cảnh riêng. Gộp việc gần nhau theo cùng tập tệp để tránh chuyển ngữ cảnh lặp. Tối đa hai gói song song theo đề xuất chi phí và tài nguyên. Một agent dùng Docker/Playwright tại một thời điểm. Dùng worktree riêng hoặc diff bàn giao nếu nhiều agent cần chỉnh mã và môi trường cho phép. Khi có tệp giao nhau, giao cùng một người theo thứ tự.

Một gói chỉ được giao thực thi sau khi checklist chi tiết của chính gói đó đã có. Với gói chờ quyết định, giao phần rà chỉ đọc trước khi có quyết định, rồi giao thực thi sau khi phạm vi tương ứng được chốt. Người điều phối kiểm diff, ca lỗi và kết quả đầu ra, cập nhật mốc nghiệm thu.
