# Phương án sơ đồ use case chi tiết đi kèm bảng đặc tả — 02/12/2026

Tài liệu phân tích để Trọng chọn; **chưa vẽ** sơ đồ chi tiết nào. Lượt 02/12 chỉ thêm sơ đồ use case
**tổng thể** vào Ch.1 (`fig:app-usecases`, nguồn `report/assets/figures/app-usecases.tex`, chuyển từ
Hình 3.5 cũ; xem [report-validation-2026-12-02.md](report-validation-2026-12-02.md)). Không đổi số liệu,
giới hạn bằng chứng hay trạng thái `development_not_gate_closure`.

## 1. Căn cứ

**Mẫu Khoa** (`reportTemplate/guideline-thesis/Thesis template_SE_English.pdf`, mục lục và trang 2):
Ch.1 §2 "Các chức năng của hệ thống" chia theo **nhóm chức năng** ("2.2 Chức năng …"); mỗi nhóm có
`<Vẽ sơ đồ Usecase>` rồi mới đến bảng "Mô tả chức năng". Danh mục hình mẫu ghi ba hình *Sơ đồ Use case
Phần cứng / Dịch vụ bản đồ / Giao diện người dùng*, tức **một sơ đồ cho mỗi nhóm chức năng (gói)**. Bảng
đặc tả mẫu có dòng Association / Include / Extend / Generalization, nên sơ đồ cần thể hiện các quan hệ
này.

**Ba luận văn tham khảo** (`resources/reference-theses/`, đọc bằng `pdftotext` ngày 02/12):

| Luận văn | Cách trình bày use case |
| --- | --- |
| Nguyễn Duy Khánh, BioFlow-Scope (212 tr.) | Hình 1.1 sơ đồ tổng thể (tr.10), thêm ba sơ đồ **theo actor** không đánh số hình (Guest/AI Assistant/Scheduler tr.11, Researcher tr.12, Owner/Administrator tr.13), Hình 1.2 sơ đồ 45 use case (tr.14), rồi 24 bảng đặc tả use case cốt lõi; không có sơ đồ riêng cho từng bảng |
| Thạch Thanh Nhi (142 tr.) | Không có sơ đồ use case; Bảng 4.5 tóm tắt 4 use case, bốn bảng đặc tả và ma trận truy vết (Bảng 4.31) |
| Hồ Quốc Bảo, Hybrid Cascade (96 tr.) | Không có phần use case (luận văn thiên về mô hình) |

Không bài nào vẽ một sơ đồ cho mỗi bảng đặc tả. Ba sơ đồ theo actor của bài BioFlow-Scope không có số
hình, trái quy tắc "mỗi hình được đánh số và dẫn trong nội dung" của `report/`.

**Hiện trạng của luận văn này:** 19 bảng đặc tả UC-01…UC-19 trong Ch.1 (mỗi bảng một tiểu mục), bảng
mô hình truy cập của cấu hình công khai, ba actor (Khách, Nhà nghiên cứu, Quản trị viên). Sơ đồ tổng thể
mới có ba gói: *Analysis and evidence* (12 UC), *Accounts and sharing* (UC-14, 15, 18; UC-19 đứng riêng
cạnh Khách), *Operate and administer* (UC-13, 16, 17), và 9 quan hệ include/extend lấy đúng từ dòng
Relationships của các bảng. Bản dựng 02/12 dài 192 trang (Ch.1 trang 10–30; 19 bảng đặc tả ở trang 13–27).

## 2. Bốn phương án

Ước lượng trang dựa trên cỡ chữ và mật độ của sơ đồ tổng thể (15,5 cm × ~14 cm cho 19 UC, khoảng 0,7
trang kể cả chú thích); sơ đồ nhỏ 3–6 UC khoảng 6–9 cm cao kèm chú thích. Đây là ước lượng, chưa dựng
thử; float có thể làm tăng thêm trang trắng phải xem lại.

| | (a) Mỗi bảng đặc tả một sơ đồ | (b) Mỗi gói chức năng một sơ đồ | (c) Mỗi actor một sơ đồ | (d) Chỉ sơ đồ tổng thể + bảng |
| --- | --- | --- | --- | --- |
| Số hình thêm | 19 | 4 (tách gói *Analysis and evidence* thành hai: dự đoán–xếp hạng UC-01/02/04/08/11 và bằng chứng–không gian làm việc UC-03/05/06/07/09/10/12; cộng Accounts gồm UC-19; Operate) | 3 (Nhà nghiên cứu 15 UC, Khách 2 UC, Quản trị viên 3 UC) | 0 |
| Trang tăng ước lượng | +5 đến +7 | +2 đến +3 | +1,5 đến +2 | 0 |
| Công cụ | TikZ, cùng style `app-usecases.tex` (actor, `uc`, `rel`) | Như (a); nên tách các node chung vào một tệp style để bốn hình dùng chung | Như (a) | Đã có |
| Rủi ro bố cục | Cao: 19 float xen giữa 19 longtable, dễ trôi hình qua bảng kế tiếp; cần `\FloatBarrier` ở mỗi tiểu mục, nhiều khoảng trống cuối trang phải ghi lý do; trùng lặp nặng (UC-01 xuất hiện trong ~7 hình vì quan hệ extend) | Trung bình: 4 float, mỗi hình đặt ở đầu nhóm trước bảng đầu tiên; cần thêm cấp tiêu đề nhóm (§1.2.1 … §1.2.4) và dời 19 tiểu mục UC xuống một cấp, đổi mục lục | Trung bình: sơ đồ Nhà nghiên cứu gần như trùng sơ đồ tổng thể; actor không khớp cách chia tiểu mục hiện tại (UC-14 có hai actor) | Thấp: không thêm float |
| Phù hợp mẫu Khoa | Thấp: mẫu vẽ theo nhóm, không theo từng UC | **Cao**: đúng cấu trúc "2.2 Chức năng … → sơ đồ → bảng" và danh mục hình mẫu | Trung bình: có tiền lệ BioFlow-Scope (cùng GVHD) nhưng ở đó hình không đánh số | Trung bình: có sơ đồ trước bảng như mẫu yêu cầu, nhưng không có sơ đồ cho từng nhóm |
| Phù hợp luận văn tham khảo | Không bài nào làm | Gần cách tổ chức của BioFlow-Scope (tổng thể + sơ đồ phụ + bảng) | Đúng cách BioFlow-Scope | Nhiều hơn Thạch Thanh Nhi; ít hơn BioFlow-Scope |
| Giá trị thông tin thêm | Thấp: mỗi hình chỉ lặp dòng Actor/Relationships của bảng | Vừa: chữ lớn hơn, vẽ được cả quan hệ "uses/supplies" trong nhóm mà sơ đồ tổng thể bỏ | Thấp–vừa: cho thấy quyền theo actor, nhưng bảng mô hình truy cập đã nói điều này đầy đủ hơn | — |

## 3. Đề xuất

**Phương án (b), bốn sơ đồ theo gói**, nếu Trọng muốn bám sát mẫu Khoa hơn mức hiện tại. Lý do: đúng
cấu trúc nhóm chức năng của mẫu và danh mục hình mẫu; số hình và số trang tăng vừa phải; mỗi hình nhỏ
đủ chỗ cho chữ lớn hơn sơ đồ tổng thể và cho các quan hệ "uses/supplies" hiện chỉ nêu trong bảng.

Điều kiện kèm theo khi làm (b):

1. Thêm bốn tiêu đề nhóm trong §1.2 và dời 19 tiểu mục UC xuống một cấp; tên nhóm trùng tên gói trong
   sơ đồ tổng thể. Khi đó sơ đồ tổng thể nên tách gói *Analysis and evidence* thành hai gói cho khớp.
2. Mỗi sơ đồ nhóm đặt sau đoạn mở đầu nhóm, trước bảng đặc tả đầu tiên, `\FloatBarrier` ở cuối nhóm;
   rà khoảng trống trang trước/sau theo quy tắc bố cục 07/11.
3. Tên UC trong sơ đồ lấy đúng tên SRS (generator `build_app_assets.py` đã kiểm tên trong bảng Ch.1 khớp
   SRS; nên mở rộng kiểm này cho nhãn trong các tệp sơ đồ).
4. Quan hệ vẽ trong sơ đồ nhóm phải là quan hệ ghi trong dòng Relationships; quan hệ sang nhóm khác vẽ
   thành use case viền nét đứt của nhóm kia, không vẽ lại cả nhóm.

Nếu ưu tiên giữ số trang (C-6 của revision-plan còn mở) thì **(d)** — giữ nguyên hiện trạng — là phương
án chấp nhận được: sơ đồ tổng thể đã đứng trước các bảng đặc tả như mẫu yêu cầu. Không đề xuất (a) vì
trùng lặp và rủi ro bố cục cao; (c) chỉ đáng làm nếu GVHD yêu cầu sơ đồ theo actor.

## 4. Chưa xác minh

- Chưa dựng thử phương án nào; số trang là ước lượng.
- Chưa hỏi GVHD mẫu Khoa có bắt buộc sơ đồ theo từng nhóm hay chỉ cần một sơ đồ trước bảng.
