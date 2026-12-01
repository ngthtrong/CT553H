# Biên bản nghiệm thu bổ sung — cổng cuối khối D sau D8–D10 — 30/11/2026 (b)

Số liệu máy đọc: [acceptance-system-2026-11-30b.json](acceptance-system-2026-11-30b.json). Biên bản D2–D6
[acceptance-system-2026-11-30](acceptance-system-2026-11-30.md) giữ nguyên; biên bản này ghi lượt chạy lại toàn bộ
sau D8–D10 (profile `public`, cổng giấy phép công khai PUB-01, quét tài khoản 30 ngày AUTH-11, script sao lưu).
**Phần mềm, chưa triển khai; D11 tạm hoãn theo quyết định của Trọng.** Không đổi `scientific_status`, không đổi
model mặc định của bản local; CSDL ứng dụng thật vẫn `0011`.

| Nhóm | Kết quả `[ĐO]` |
| --- | --- |
| Tĩnh | ruff, mypy 71 tệp, `openapi.yaml`, TRACE 5/5, `tsc`, ESLint, `check:api` sạch |
| Host nhanh `local` / `accounts` | **566** pass, 1 skip / **546** pass, 21 skip (20 ca `local_only`) |
| Docker PostgreSQL / SQLite / PostgreSQL `accounts` | **563**/20 skip · **582**/1 skip · **543**/40 skip |
| Vitest | **319/319** |
| Playwright mock | 50/50 (lượt D5; sau đó frontend chỉ đổi `nginx.conf`, mock không dùng) |
| E2E thật trên bản sao CSDL `0012` | LoRA-D 17 + 1 skip; npz (2 nhân/12 GB) 18/18 |

Chưa kiểm: triển khai công khai (D11), số đo trên ARM, bước mã hoá `age` và khôi phục trên máy mới, kiểm tay trình
đọc màn hình các màn tài khoản, 23 câu giới hạn tiếng Việt mới. Không commit.
