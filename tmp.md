Các mục `[PENDING]` còn lại và mức nghiệm thu thì tôi chưa kiểm lại. Hai điểm lệch so với thông lệ cần biết:

* Chương 3 mở đầu bằng tiến trình nghiên cứu rồi mới vào thiết kế phương pháp.

Cần sơ đồ luồng hoặc đối chiếu với `guideline-thesis` của Khoa thì cho tôi biết.

# App

* 
* xem xét cập nhật thông tin chi tiết khi chọn vào một điểm trên ma trận (đầy đủ thông tin của một điểm hơn)
* đánh giá hiện tại là ui đang quá nhiều text mô tả, kiểm tra lại từng text (hiện khi chọn layer view) (đặc biệt là trang kết quả) sau đó mới gợi ý cho tôi nên chỉnh sửa theo hướng nào
* lỗi: giao diện khi bật layer UniProt (những trường hopjwj có)=> lưới thông tin chi tiết bị kéo dài
* 
* ![1795943585403](image/tmp/1795943585403.png)
* thẻ  	evalution ở trang model/ bị khéo dài
* navbar
* kiểm tra lại giao diện ở trang kết quả,
* ![1796300692825](image/tmp/1796300692825.png)

# Report

- Kéo giãn ảnh -> hiện mũi tên
- 

# Present

[note]: lớn đến nhỏ

Lượt nghiệm thu PostgreSQL cho hai bản sửa gộp hôm nay (ký tự điều khiển, migration `0011`) **chưa xong**: nó bị ngắt khi phiên trước kết thúc, ở khoảng 45 % số test. Tới đó chưa có test nào hỏng. ruff, mypy và `openapi.yaml` đều sạch. Biên bản nghiệm thu và việc cập nhật §10/§11 của plan-system vẫn chưa làm.

Dưới đây là toàn bộ việc còn lại, gom từ 3 file plan và 2 file tip.

## Tổng quan

| Nhánh                                   | Đã xong                                                                          | Còn lại                                                          |
| ---------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| **1. Thực nghiệm** (plan.md §4) | Đủ 17/17 mục, D-4 đã chốt                                                    | Chỉ còn chờ GVHD ghi nhận                                      |
| **2. Hệ thống** (plan-system)    | Nhóm 1–4 và 10 xong; nhóm 5 xong 3/4 (còn 5.3); nhóm 7 xong 4/5              | Một số việc nhỏ, phần kiểm tay, và nhóm 8–9 nếu có D-S1 |
| **3. Báo cáo** (plan-report)     | Bản nộp đã hợp lệ về hình thức: 171 trang, RS-1 và bố cục 0 lỗi chặn | §6 (6.1–6.7) và P-8, chờ chốt hệ thống                      |
| **4. Slide** (plan.md §7)         | 4.1; trong git đã có commit "update slide" nhưng plan chưa ghi nhận          | 4.2–4.5, chỉ làm khi bạn mở nhánh này                       |

## Đường găng

```text
[A] Hoàn tất nghiệm thu bản sửa hôm nay
        │
[B] Việc hệ thống trong phạm vi (H-4, H-5, 5.3?)  +  [C] kiểm tay a11y (4.6/7.5)
        │
   ── D-S1? ──┬── KHÔNG ──> [E] biên bản nghiệm thu chốt ──> [F] báo cáo §6 (~5 ngày) ──> [G] khoá bản nộp
              └── CÓ ────> [D] nhóm 9 rồi nhóm 8 (~20 ngày) ──> [E] ──> [F] + P-8 ──> [G]
                                                                          │
                                                                   [H] slide (khi bạn mở nhánh 4)
```

**D-S1 là quyết định chi phối mọi thứ.** Nó quyết định phần còn lại là khoảng 1–2 tuần hay khoảng 5 tuần.

## Chi tiết từng khối

**[A] Nghiệm thu hai bản sửa vừa gộp** (Claude làm, khoảng 0,5 ngày)

- Chạy lại `make docker-test` trên PostgreSQL và SQLite.
- Viết biên bản `acceptance-system-<ngày>`.
- Cập nhật plan-system §10/§11 cho head `0011`.

**[B] Việc hệ thống Claude làm được ngay**

- **H-4**: thêm mục DOME vào model card và phụ lục, 0,5 ngày.
- **H-5**: mở rộng test Hypothesis cho chuỗi đầu vào, 0,5 ngày.
- **5.3**: song ngữ Anh–Việt, 4 ngày. Plan xếp mục này vào loại cắt đầu tiên; nếu cắt thì chuyển sang Future Work.
- Tuỳ chọn: tăng tốc LoRA-D bằng ONNX hoặc GPU (1.4 bước c/d).

**[C] Việc chỉ người làm được**

- Kiểm tay accessibility (4.6/7.5): bàn phím K1–K12, trình đọc màn hình S1–S6, màu C1–C4, kể cả khung xem 3D.
- Bật 6 luồng và gộp LoRA trong `.env`, ghi một dòng vào biên bản phục vụ.
- Chép ảnh mới vào `report/assets/screenshots/`.
- Quyết định có commit các skill trong `.claude/skills/` và `.impeccable/` không.

**[D] Chỉ làm nếu D-S1 = CÓ** (khoảng 20 ngày)

- Nhóm 9, tài khoản và phân quyền: 9.1 bảng quyền → 9.2 xác thực → 9.3 kiểm quyền ở API → 9.4 migration → 9.5 giao diện → 9.6 test ma trận quyền → 9.7 đồng bộ luận văn.
- Nhóm 8, triển khai: 8.1 chọn nhà cung cấp → 8.2 đo tài nguyên → 8.3 profile `public` có TLS → 8.4 quyền riêng tư và giấy phép dữ liệu → 8.5 vận hành và billing alarm → 8.6 kiểm thử trên môi trường thật → 8.7 viết `DEPLOY.md`.
- H-7: skill deploy, làm sau khi đã triển khai tay ổn định.
- Bạn tạo tài khoản đám mây và tên miền (R-12).

**[E] Biên bản nghiệm thu chốt**

- Một biên bản `acceptance-system` cuối cùng, chạy đủ cổng §8 của plan-system: hai backend, Vitest, Playwright, e2e với hai model.
- Biên bản này là nguồn số liệu cho báo cáo.

**[F] Báo cáo §6, chờ hệ thống** (khoảng 5 ngày nếu không có D-S1). Thứ tự:

1. 6.3 CDM/LDM/PDM. Luận văn đang mô tả 4 migration, app nay đã có 11.
2. 6.2 sơ đồ kiến trúc.
3. 6.1, 6.4 và P-8: use case và đặc tả ở Chương 1.
4. 6.5 số test ở Chương 4B.
5. 6.6 bổ sung tính năng chính vào Chương 3B.
6. 6.7 chụp lại ảnh Phụ lục A trên bản sao DB.

Lưu ý: §9b của plan-report từng đề xuất cắt đợt 3 (2.4, 2.5, 3.1, 3.2, 3.6) sang Future Work. Thực tế các mục đó **đã làm xong**, nên §6 phải mô tả cả chúng. Khối lượng của §6 vì thế lớn hơn ước lượng ban đầu.

**[G] Khoá bản nộp** (khoảng 1 ngày)

- Chạy lại RS-1, `check_layout`, `make all` và `make check`, kiểm float.
- Viết biên bản validation mới kèm hash PDF.
- Khi có D-2 thì điền bốn macro ngày bảo vệ và hội đồng.

**[H] Slide** (nhánh 4, chỉ khi bạn yêu cầu)

- 4.2 cài lại LibreOffice.
- 4.3 dàn ý khoảng 22 slide (bạn duyệt trước khi dựng).
- 4.4 dựng slide.
- 4.5 rà ảnh render.
- 8.4 đồng bộ tên đề tài.

## Quyết định và ghi nhận đang chờ

| Việc                                                                                                | Ai          | Ảnh hưởng                                                                                                       |
| ---------------------------------------------------------------------------------------------------- | ----------- | ------------------------------------------------------------------------------------------------------------------ |
| **D-S1**: có làm bản công khai và phân quyền không                                     | Bạn + GVHD | Chặn [D], P-8, và quyết định độ dài §6                                                                    |
| Chốt "hệ thống đã hoàn thành" để mở §6 (P-7)                                              | Bạn        | Mở khối [F]                                                                                                      |
| D-2: ngày bảo vệ và hội đồng                                                                  | Bạn        | Chỉ cần thay macro, không chặn gì                                                                             |
| D-R2: có nhắc tới người quyết định đóng mục tiêu không                                  | Bạn        | Văn bản hiện tại đã không nhắc, chỉ cần xác nhận                                                       |
| `validate_campaign_report.py` FAIL do hash `integrity-recheck.json` lệch sau commit `1dd827a` | Bạn        | Số liệu luận văn không đổi, nhưng hở một mắt xích truy vết hồ sơ nghiên cứu; tôi không tự sửa |
| GVHD ghi nhận D-3 (tên tiếng Việt), D-4 (G2), 1.6 (cổng miền)                                  | GVHD        | Không chặn việc nào                                                                                            |

## Không làm trong luận văn này

F-3 đến F-7 (suy luận bệnh/E3, tự train lại, đa đột biến, int8, nguồn bị chặn giấy phép) cùng gnomAD chỉ nằm ở phần Future Work. G3 vẫn mở, trạng thái giữ `development_not_gate_closure`.

**Thứ tự tôi đề xuất:** làm xong [A], rồi H-4 và H-5. Sau đó bạn quyết D-S1 và có làm 5.3 không. Nếu D-S1 là "không" thì đi thẳng [E] → [F] → [G], tổng khoảng 1,5–2 tuần công việc của Claude, cộng phần kiểm tay của bạn.
