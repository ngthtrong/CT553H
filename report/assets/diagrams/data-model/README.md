# CDM, LDM, PDM của ứng dụng — vẽ lại ngày 07/12/2026

Vẽ bằng skill `cdm-ldm-pdm` (ký pháp chân chim). Nhãn tiếng Anh theo luận văn.
**Đã chèn vào báo cáo ngày 07/12/2026**: `cdm` và `pdm-workspace` ở Chương 3 (Hình 3.12, 3.13), 12 hình còn lại
ở Phụ lục B §B.8. Hình CDM TikZ cũ (`assets/figures/app-cdm.tex`) và hai ERD cũ đã xoá. PNG không còn chú giải
trong ảnh (ký pháp nằm ở thân bài và chú thích) và được cắt lề trắng; SVG giữ nguyên lề.

## Nguồn

`pg-schema.json`: PostgreSQL 16 tạm, `alembic upgrade head` (migration `0001`–`0013`), đọc từ `pg_catalog`.
CSDL Docker đang dùng không bị đọc hay sửa. Tên khái niệm, động từ quan hệ và lưới do người viết đặt trong
`build_models.py`; bảng, cột, kiểu, khóa và lực lượng lấy từ schema.

## Hình

Mỗi hình có `.json` (model), `.svg`, `.png`, `.layout.json`, `.check.json`.
"Cỡ chữ" là ước tính cỡ chữ trong hộp trên trang A4 của luận văn, tính từ kích thước ảnh trước khi cắt lề;
sau khi cắt lề chữ in ra bằng hoặc lớn hơn một chút.

| Tệp | Phạm vi | Đặt trang | Cỡ chữ |
| --- | --- | --- | --- |
| `cdm` | CDM toàn hệ thống, 27 khái niệm, 34 quan hệ | xoay ngang | ~6,6 pt (nhãn quan hệ ~5,5 pt) |
| `ldm-provenance` | Data source, Load run, Load input, Protein | dọc | ~9,9 pt |
| `ldm-tiles` | Tile, Measured effect, Model version | dọc | ~8,6 pt |
| `ldm-annotation` | ClinVar, sequence feature | dọc | ~6,5 pt |
| `ldm-workspace` | Project, job, analysis | dọc | ~6,5 pt |
| `ldm-imported` | Dataset, observation, comparison | dọc | ~7,2 pt |
| `ldm-accounts` | Tài khoản và quyền | dọc | ~6,7 pt |
| `pdm-provenance` | 4 bảng nguồn và lượt nạp | dọc | ~9,4 pt |
| `pdm-tiles` | tile, measured_cell, model_version | dọc | ~8,1 pt |
| `pdm-annotation` | 5 bảng ClinVar/UniProt | dọc | ~6,5 pt |
| `pdm-workspace` | 6 bảng workspace | dọc | ~5,9 pt |
| `pdm-imported` | 3 bảng dữ liệu nhập | dọc | ~6,9 pt |
| `pdm-accounts` | 8 bảng tài khoản | dọc | ~5,8 pt |
| `pdm-service` | prediction_run/cell, usage_daily, worker_heartbeat | dọc | ~6,2 pt |

## Kiểm đếm

| | Bảng/thực thể | Cột/thuộc tính | FK: vẽ đường | FK: ghi tên đích trong cột | FK: lược |
| --- | --- | --- | --- | --- | --- |
| PDM | 33/33 | 331/331 | 42 | 5 | 0 |
| LDM | 29 | 287 | 37 | 5 | 5 |

- **FK ghi tên đích** (cả LDM, PDM): `analysis_job.model_id`, `analysis_job.gate_model_id`,
  `analysis_run.model_id` → `model_version`; `tile.source_id`, `measured_cell.source_id` → `data_source`.
- **LDM lược 4 bảng vận hành**: `prediction_run`, `prediction_cell`, `usage_daily`, `worker_heartbeat`
  (4 FK đi kèm). Lược thêm FK ghép `analysis_run (project_id, job_id)`, đã hàm ý qua Job item.
- **LDM lược cột vận hành**: danh sách ở `OPERATIONAL_COLUMNS` trong `build_models.py`.
- **LDM khóa thay thế (AK)**: danh sách `ALTERNATE_KEYS`; các UNIQUE `(project_id, …)` phục vụ FK ghép chỉ có ở PDM.
- **CDM**: `etl_input` và `feature_protein_excluded` thành quan hệ nhiều–nhiều; bỏ đường Project →
  hai loại comparison (suy ra từ hai phía của comparison); bốn khái niệm mang tag `S` thay đường tới Data source;
  không có 4 bảng vận hành.

## Giới hạn

- Hình không vẽ CHECK, index, partial unique index và `ON DELETE` (có trong `pg-schema.json`).
- LDM được suy ngược từ schema đã cài đặt, không phải bản thiết kế logic trước cài đặt (`system/db-design.md`);
  Chương 3 ghi rõ điều này.
- Lực lượng phía con là `0..N`/`0..1` theo ràng buộc CSDL; quy tắc chỉ có ở ứng dụng (ví dụ đủ 532 ô mỗi
  analysis) không được vẽ thành `1..N`.
- Kiểm tự động chỉ kiểm hình học (14 `.check.json` đều PASS, đúng hash model). Đã mở xem đủ 14 ảnh bằng mắt trước khi bỏ chú giải trong ảnh.
  Giao cắt vuông góc còn lại: `cdm` 3, `pdm-service` 2, mỗi hình annotation và accounts 1.

## Dựng lại

Cần Pillow và 4 kiểu Times New Roman.

```bash
python3 -m venv .venv-diagrams
```

```bash
.venv-diagrams/bin/python -m pip install -r .claude/skills/cdm-ldm-pdm/scripts/requirements.txt
```

```bash
.venv-diagrams/bin/python report/assets/diagrams/data-model/build_models.py
```

Khi schema đổi: chạy `dump_pg_schema.py` (lệnh ghi ở đầu tệp) rồi `build_models.py`.
