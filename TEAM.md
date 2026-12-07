# LAB 21 · Nhóm

Tên nhóm: cá nhân (nhóm 1 người) · Lớp: L3B · Repo: K5-L3B-Track3-Day21-DauHoangMinh-2A202604011-LoRASFT

| STT | Họ và tên | MSSV | Vai trò | Đã nộp link LMS |
|---|---|---|---|---|
| 1 | Dau Hoang Minh (trưởng nhóm) | 2A202604011 | làm toàn bộ (CP1–CP4 + bonus B1–B4) | có |

# Cá nhân

## DauHoangMinh-2A202604011

- Checkpoint đã làm: CP1 / CP2 / CP3 / CP4
- Bonus đã làm: B1 train cả hai contract · B2 `q_proj,v_proj` so với all-linear ở số tham số tương đương · B3 export với `--no-template-kwargs` · B4 micro-sweep rank × learning rate (r4, r64, lr 5e-5, lr 5e-4). Kết quả ở `results/bonus/`, phân tích ở mục 6 của REPORT.
- Đã làm gì: Tự làm cả 4 checkpoint: chạy mask audit và viết nhận xét, train LoRA trên Colab T4, so sánh base/adapted trên 60 dev task và export GGUF. Xử lý các sự cố trong lúc làm (torch MPS không chạy trên macOS 14, OOM ở bước 3 phải giảm batch, bước 4 trên Colab chạy CPU quá lâu nên chuyển sang Mac M1) và viết REPORT. Sau đó chạy thêm các thí nghiệm bonus (train trên Colab T4, export không kèm template kwargs trên Mac M1).
- Đóng góp: 100%
