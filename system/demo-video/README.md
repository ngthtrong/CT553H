# Video demo ứng dụng (người dùng và quản trị viên)

`degron-footprint-demo.mp4` (1920×1080, phụ đề tiếng Việt gắn cứng, có chapter) và `degron-footprint-demo.srt`.
Video không lên git (`.gitignore`). Kịch bản quay tự động nên có thể quay lại khi giao diện đổi.

Video quay trên một stack Docker **riêng** (project `df-demo`, cổng 8090, CSDL và volume riêng), chế độ
`accounts`, thư để ở `outbox` (không gửi đi). Tài khoản là giả lập; số trong tệp nhập là số giả lập, không phải
phép đo. Đây là bản minh hoạ phần mềm, không phải bằng chứng nghiệm thu hay kiểm chứng sinh học.

## Quay lại

Cần: Docker với ảnh `degron-footprint/{backend,web}` đã build, `npm ci` trong `app/frontend` (Playwright),
và một ffmpeg có libx264 + libass (ví dụ gói pip `imageio-ffmpeg`).

1. Tạo tệp env cho stack demo, **ngoài repo** (mode 600), với: `POSTGRES_PASSWORD`, `WEB_PORT=8090`,
   `DF_ALLOWED_ORIGINS=["http://127.0.0.1:8090"]`, `DF_PUBLIC_ORIGIN=http://127.0.0.1:8090`, `DF_AUTH_MODE=accounts`,
   `DF_MAIL_BACKEND=outbox`, `DF_DEMO_TILES=["A6NMZ7:28"]`, `WITH_LORA=1`,
   `DF_DEFAULT_MODEL_ID=esm2-35m-lora-d-aa4fc2b7`, `DF_RATE_LIMIT_PREDICT=600`, `DF_RATE_LIMIT_REFERENCE=1200`,
   `CLINVAR_SCOPE=in-tiles`, `TOPIC_DIR=../..`.
2. Dựng và nạp dữ liệu (nạp mất khoảng 20 phút; API chỉ healthy sau khi nạp xong):

```bash
cd system/app && docker compose -p df-demo --env-file "$DEMO_ENV_FILE" up -d db api
```

```bash
cd system/app && docker compose -p df-demo --env-file "$DEMO_ENV_FILE" --profile tools run --rm etl
```

```bash
cd system/app && docker compose -p df-demo --env-file "$DEMO_ENV_FILE" restart api && docker compose -p df-demo --env-file "$DEMO_ENV_FILE" up -d --wait db api worker web
```

3. Xoá dữ liệu người dùng của stack demo, tạo tài khoản, quay và ghép:

```bash
cd system/demo-video && node setup.mjs --reset && node record.mjs && FFMPEG=/path/to/ffmpeg python3 assemble.py
```

4. Dọn stack demo (xoá cả CSDL demo, không đụng stack `degron-footprint`):

```bash
cd system/app && docker compose -p df-demo --env-file "$DEMO_ENV_FILE" down -v
```

`setup.mjs --reset` chỉ chạy lệnh trong project `df-demo`.

Giao diện vừa đổi mà chưa muốn thay ảnh web của stack thật: build thành tag riêng, rồi đặt
`DEMO_COMPOSE_OVERRIDE` trỏ tới một tệp compose chỉ đổi `services.web.image` sang tag đó.

```bash
cd system/app && docker build -t degron-footprint/web:demo --target runtime ./frontend
```

## Tệp

- `record.mjs` — các cảnh và phụ đề (sửa câu chữ ở đây).
- `lib.mjs` — bộ quay (khung hình từ CDP screencast, con trỏ giả, đoạn chờ được rút ngắn).
- `setup.mjs` — tài khoản demo; mật khẩu ngẫu nhiên trong `.work/creds.json`.
- `assemble.py` — ghép MP4, phụ đề, chapter.
- `live-check.mjs` — không phải video: chuẩn bị dữ liệu và chạy thử luồng demo **trực tiếp** trên stack thật (`:8080`);
  xem [../app/DEMO.md](../app/DEMO.md).
