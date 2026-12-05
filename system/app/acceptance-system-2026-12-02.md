# Biên bản nghiệm thu bổ sung — stack Docker chạy chuẩn ở `accounts` — 02/12/2026

Số liệu máy đọc: [acceptance-system-2026-12-02.json](acceptance-system-2026-12-02.json). **Đây là hồ sơ ghi lại các số
đã đo ngày 02/12** (DEVIATIONS §42, plan-system §10), **không phải lượt đo mới**; số đo lại ngày 05/12 nằm ở mục riêng
bên dưới, không trộn. Biên bản [30/11b](acceptance-system-2026-11-30b.md) và các biên bản cũ giữ nguyên. Phần mềm,
chưa triển khai; D11 tạm hoãn. Không đổi `scientific_status` (`development_not_gate_closure`) hay model mặc định.

| Nhóm | Kết quả `[ĐO]` 02/12 |
| --- | --- |
| Tĩnh | `tsc`, ESLint sạch |
| Host pytest `local` / `accounts` | **585** pass, 3 skip / **565** pass, 23 skip; 0 fail |
| `test_deploy_config.py` | **10/10** (thêm test mặc định của stack) |
| Vitest | toàn bộ khi máy tải nặng (load ~70): 14–16 ca hết thời gian chờ; chạy lại riêng 6 tệp có ca hỏng **77/77**; lượt này không đụng `src/` hay `tests/` — **chưa có lượt sạch toàn bộ trên máy rảnh** |
| E2E thật ở `accounts` (đăng nhập `e2e@localhost`, LoRA-D mặc định) | lượt 1 bị gián đoạn vì stack bị dừng từ ngoài lúc ~16:48Z (9 pass, không phải lỗi chức năng); lượt 2 **16 pass + 2 skip** (share link — `/v1/runs` tắt ở accounts; NF-06 — mặc định LoRA-D), 4,8 phút |
| E2E thật ở `local`, ngay sau nâng `0012` → `0013` | 17 pass + 1 skip (5,3 phút) |
| CSDL | schema **`0013`**; 113 dự án: 109 thuộc `admin@localhost`, 4 thuộc `e2e@localhost`, 0 không chủ |

## Đo lại riêng ngày 05/12/2026 (không phải số của ngày 02/12)

Stack đã dừng khoảng 40 giờ (api exit 137). `make docker-up` (không migrate): 4 container healthy; `/healthz`
`model_loaded: true`, mặc định `esm2-35m-lora-d-aa4fc2b7`, `weights_sha256` `d6729faf…303f`; log **api và worker** đều
có dòng `default model: esm2-35m-lora-d-aa4fc2b7 … weights_sha256=d6729faf…` — không có `MODEL_NOT_FOUND` hay
"none serving"; alembic `0013` (khởi động lại không áp migration); 113 dự án, cùng cách chia 109/4/0; `GET /v1/auth/me`
không phiên → `AUTH_REQUIRED` (chế độ `accounts`). Đây chỉ là kiểm khởi động, không chạy lại pytest/e2e.

## Kiểm tay cùng ngày 05/12/2026

Axe + bàn phím các màn tài khoản/quản trị (0 vi phạm axe, 5 điểm cần sửa), hiệu năng danh sách dự án trên bản sao cô lập, xem 3D AlphaFold (20/20 kiểm đạt) và rà bảo mật thủ công: [manual-checks-2026-12-05](manual-checks-2026-12-05.md). Đây không phải số của 02/12.

## Chưa kiểm

Triển khai công khai (D11); số đo trên ARM; bước mã hoá `age` và khôi phục trên máy mới; kiểm tay bằng trình đọc màn hình thật
các màn tài khoản (đã có lượt axe + bàn phím ngày 05/12); 23 câu giới hạn tiếng Việt mới chờ duyệt; W-6 (ghi công nguồn dạng ngắn) chờ Trọng; lượt Vitest sạch
toàn bộ trên máy rảnh sau thay đổi 02/12; ca share link ở `accounts` (tính năng tắt theo thiết kế). Không commit.
