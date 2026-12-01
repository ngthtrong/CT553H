# Biên bản phục vụ model — profile `public` — 30/11/2026

Theo [serving-policy.md](../serving-policy.md) §3 và D-S1 Q5 ([scope-change-2026-11-29.md](../scope-change-2026-11-29.md)).
**Chỉ áp dụng cho profile `public`** (bản demo công khai, `DF_AUTH_MODE=accounts`). Cài đặt local của Trọng **không
đổi**: vẫn LoRA-D theo [serving-decision-2026-11-18.md](serving-decision-2026-11-18.md) (R-8).

| Mục | Nội dung |
| --- | --- |
| Model | `m3-ext4.0-platt-v1` (kind `ridge_platt`) — model mặc định lịch sử của registry, baseline v0.2 đã nghiệm thu |
| Hash trọng số đăng ký | `8bec0b04bdc7da698da98d91adea944dd43583f93bc67233600e6ae0075cd9c3` (đọc từ `/healthz` của stack thử, 30/11) |
| Thay cho | (profile mới; ở local là `esm2-35m-lora-d-aa4fc2b7`) |
| Cách bật | Image build với `WITH_LORA=0` (không có torch) và **không** đặt `DF_DEFAULT_MODEL_ID` trong biến môi trường của profile `public` → `default_model_source=registry`. LoRA-D vẫn có trong registry nhưng **không phục vụ**, lý do hiện trên `/v1/models` và trang model |
| Phạm vi | Bản demo công khai trên Oracle Always Free A1 ([deploy-options-2026-11-30.md](../deploy-options-2026-11-30.md)) |

## Bằng chứng

| Bước | Tệp | Kết quả |
| --- | --- | --- |
| Parity | Không cần: model và trọng số không đổi so với baseline v0.2 (`serving-policy.md` §2, mặc định lịch sử) | — |
| Latency/RAM/image | [tests/results/deploy-sizing-oracle-a1.json](tests/results/deploy-sizing-oracle-a1.json) | Hai nhân ghim, x86 mô phỏng: npz p95 **20,2 ms/tile** (NFR-01 300 ms **đạt**); LoRA-D p95 **46,1 s/tile** (không hợp cho demo công khai); RAM đỉnh API 490–554 MiB, worker ≈ 212 MiB, PostgreSQL ≈ 515 MiB; image không torch 399 MB. **Chưa đo trên ARM thật** — đo lại ở D11 |
| Test sau đổi | [acceptance-system-2026-11-30.json](acceptance-system-2026-11-30.json) | e2e thật với npz mặc định 18/18 trên bản sao CSDL dưới giới hạn 2 nhân/12 GB |

## Giới hạn phải đi kèm

- Nhãn evidence và giới hạn domain của model npz hiển thị **trước** con số như ở local (R-1, NFR-15); model card giữ
  nguyên. Cảnh báo `TRAINING_PEPTIDE` cho chuỗi gõ tay vẫn áp dụng (plan-system 1.5).
- Kết quả là điểm phát triển trong một thí nghiệm GPS, không phải kiểm định độc lập, không phải xác suất bệnh.
- LoRA-D không phục vụ ở `public`; nếu sau này muốn bật (ví dụ chỉ cho admin) cần biên bản mới và đo trên ARM.
- Không có tuyên bố nào về thứ hạng giữa hai model: chọn npz ở đây là vì **thời gian chạy trên máy nhỏ**, không vì chất
  lượng (R-7 của SRS: mặc định không phải "model tốt hơn").

## Quyết định

- Phương án: **npz mặc định, LoRA-D tắt** ở profile `public` (D-S1 Q5).
- Người quyết định: Nguyễn Thanh Trọng — Q5 chốt 29/11/2026; ngày 30/11/2026 Trọng uỷ quyền "dùng phương án đề xuất"
  cho phần còn lại của khối D, nên biên bản này lập theo đề xuất. **Trọng ký lại khi đọc** (ô dưới).
- Trọng ký: ☐ chưa — ngày …
- Ghi nhận của GVHD (TS. Hồ Quang Thái): chưa có.
- Không thay đổi: `scientific_status = development_not_gate_closure`; G3 chưa đóng; mặc định của profile local giữ LoRA-D.
