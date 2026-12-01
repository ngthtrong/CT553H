# Chọn nơi chạy bản demo công khai — 30/11/2026 (khối D, Phase D7, plan-system 8.1)

Theo [plan-blockD-2026-11-29.md](plan-blockD-2026-11-29.md) §9 và biên bản D-S1
[scope-change-2026-11-29.md](scope-change-2026-11-29.md) (Q1 demo có hạn, Q5 npz mặc định, chạy **đến khi hết free
tier**). Mọi con số dưới đây đọc từ trang chính thức của nhà cung cấp ngày **30/11/2026** qua công cụ tìm kiếm
(đoạn trích của trang, không phải bản sao toàn trang); free tier đổi thường xuyên nên **Trọng kiểm lại trang ngay
trước khi tạo tài khoản**. Claude không tạo tài khoản nào (R-12).

## 1. Nhu cầu đo được của ứng dụng

| Thứ | Giá trị | Nguồn |
| --- | --- | --- |
| Volume CSDL PostgreSQL (ClinVar 2,3 triệu dòng, UniProt feature, tile, dự án) | **5,1 GB** | `du` trên bản sao volume `dbdata`, 30/11 |
| Volume model (npz + LoRA-D + cổng R3) | 133 MB | `du` trên bản sao volume `models` |
| Image backend có LoRA (`WITH_LORA=1`, có torch) | xem `tests/results/deploy-sizing-*.json` (D7 8.2) | — |
| RAM mỗi worker LoRA-D | ≈ 500 MiB (đo cũ, plan-system 8.2) | `latency-lora-after.json` |
| Thời gian LoRA-D | p95 ≈ 28,1 s/tile (6 luồng, x86) | `tests/results/latency-lora-after.json` |
| Cổng mở ra Internet | 80/443 (Caddy, TLS tự động) | profile `public` (D8) |

Tối thiểu hợp lý: **≥ 2 GiB RAM** cho PostgreSQL + API + 1 worker với npz; **≥ 4 GiB** nếu bật LoRA-D; **≥ 15 GB
đĩa** (CSDL 5,1 GB + image + sao lưu cục bộ + dư địa).

## 2. Bảng so sánh

| Ứng viên | CPU / RAM miễn phí | Đĩa | Thời hạn miễn phí | IP / TLS | Docker Compose / arm64 | Rủi ro bị tính tiền | Hợp? | Điều khoản (kiểm 30/11/2026) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Oracle Cloud Always Free — Ampere A1** | **2 OCPU, 12 GB** (1 500 OCPU-giờ + 9 000 GB-giờ/tháng; giảm từ 4/24 theo thông báo cộng đồng tháng 8/2026) | 200 GB block volume (gồm boot) + 5 bản sao lưu volume | **Không hết hạn** | IP công khai; TLS tự lo (Caddy) | Máy ảo đầy đủ: Docker Compose chạy được; **arm64** — phải build image arm64 | Thấp nếu **không** nâng lên Pay-As-You-Go; vượt hạn mức A1 thì instance bị tắt rồi xoá sau 30 ngày; Oracle có thể thu hồi máy Always Free để rỗi | **Có** (dư cho cả LoRA-D) | [Always Free Resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [Free Tier FAQ](https://www.oracle.com/cloud/free/faq/), [thông báo cộng đồng về hạn mức A1](https://community.oracle.com/customerconnect/discussion/970310/oci-always-free-updated-ampere-a1-compute-allocation) |
| AWS Free plan (tài khoản mới sau 15/7/2025) | t3.micro / t4g.micro (1 GiB), t3.small (2 GiB) nằm trong danh sách | EBS (theo credit) | **6 tháng hoặc hết credit** ($100 + tới $100), không gia hạn; sau đó tài khoản đóng, giữ dữ liệu 90 ngày | Elastic IP; TLS tự lo | Máy ảo: Compose chạy được; t4g là arm64 | Thấp trong Free plan (không tự chuyển sang trả phí); vượt thì tính theo giá thường nếu đã nâng | Có, sát nút RAM (t3.small 2 GiB chỉ đủ npz) | [Choosing a plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), [Free Tier FAQ](https://aws.amazon.com/free/free-tier-faqs/), [EC2 Free Tier usage](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html) |
| Google Cloud Free Tier — e2-micro | e2-micro (≈ 0,25–2 vCPU chia sẻ, **1 GB**) ở us-west1/us-central1/us-east1 | 30 GB-tháng đĩa chuẩn | Không hết hạn (có thể đổi, báo trước 30 ngày) | IP; TLS tự lo; chỉ 1 GB egress/tháng | Compose chạy được, x86 | Trung bình: vượt egress/đĩa tính tiền ngay | **Không** — 1 GB RAM không đủ PostgreSQL 5 GB + API | [Free Google Cloud features](https://docs.cloud.google.com/free/docs/free-cloud-features) |
| Hugging Face Spaces — CPU Basic | 2 vCPU, 16 GB | 50 GB **không bền**; lưu bền là gói trả phí | Miễn phí nhưng **ngủ sau 48 giờ** rỗi | Tên miền HF, TLS có sẵn | Docker Space cần gói trả phí để tạo (theo tài liệu hiện hành); một container, không Compose, không PostgreSQL | — | **Không** — không có CSDL bền, không Compose | [Spaces Overview](https://huggingface.co/docs/hub/spaces-overview) |
| Render — Free | Web service 512 MB, 0,1 CPU, ngủ sau 15 phút | Postgres free **1 GB, hết hạn sau 30 ngày** | 750 giờ/tháng | Tên miền Render, TLS có sẵn | Một service một container; không Compose | Thấp | **Không** — CSDL 1 GB/30 ngày không chứa được 5,1 GB | [Platforms with a real free tier](https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026), [Your first deploy](https://render.com/docs/your-first-deploy) |
| Fly.io — Free plan | $5 sử dụng/tháng (cần thẻ); thử nghiệm $1/7 ngày | Volume tính vào $5 | Hằng tháng | Tên miền fly.dev, TLS có sẵn | Machine; không Compose | **Cao**: vượt $5 là tính **toàn bộ** tháng theo giá thường, không trần mềm | **Không** — 5 GB CSDL + RAM vượt $5 | [Free plan](https://docs.fly.io/about/free-plan), [Cost management](https://docs.fly.io/about/cost-management) |

## 3. Đề xuất và lựa chọn

**Đề xuất: Oracle Cloud Always Free, một máy Ampere A1 2 OCPU / 12 GB, Ubuntu, Docker Compose, profile `public`.**
Lý do: là ứng viên duy nhất vừa đủ RAM cho PostgreSQL 5 GB + API + worker (kể cả LoRA-D nếu sau này muốn), vừa
không hết hạn, vừa chạy nguyên `docker-compose.yml` hiện có. Hệ quả phải làm: image **arm64** (`docker buildx`,
torch có wheel arm64 cho Linux — kiểm khi build); hạn mức A1 vừa bị giảm nên phải giữ đúng ≤ 2 OCPU / 12 GB.

**Phương án dự phòng:** AWS Free plan t3.small (2 GiB, x86) trong 6 tháng — chỉ npz, phải bật swap; tài khoản tự đóng
khi hết hạn, khớp lựa chọn "chạy đến khi hết free tier".

**Lựa chọn:** Trọng uỷ quyền ngày 30/11/2026 "dùng phương án đề xuất" cho toàn khối D → **Oracle Always Free A1**.
Trọng vẫn là người tạo tài khoản, chọn region còn máy A1 và bật cảnh báo chi phí (D10).

## 4. Rủi ro riêng của gói đã chọn

| Rủi ro | Phòng |
| --- | --- |
| Không còn máy A1 ở region đã chọn ("out of capacity") | Thử region khác lúc tạo tài khoản (home region không đổi được sau này) |
| Oracle thu hồi máy Always Free để rỗi | Healthcheck + một tác vụ nhẹ định kỳ không đủ để tránh hẳn; chấp nhận vì là demo có hạn; sao lưu ra ngoài (D10) để dựng lại |
| Lỡ nâng lên Pay-As-You-Go | Không nâng; nếu buộc phải nâng để giữ máy, đặt budget alarm mức thấp nhất (D10) |
| Hạn mức A1 đổi tiếp | Ghi ngày kiểm; theo dõi email của Oracle |
| Image arm64 khác hành vi x86 | Chạy lại parity/test trong container arm64 trước khi mở cổng (D8/D11) |
