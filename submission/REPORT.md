# LAB 21 · Báo cáo (1 trang)

Nhóm: Dau Hoang Minh (cá nhân) · Máy: Colab T4 (train + eval) · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-DauHoangMinh-2A202604011-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: [điền link HF hoặc Drive] · Công cụ AI đã dùng: Claude Code (Claude Opus 5.5): setup môi trường, viết code notebook train và đánh giá model

## 1 · Mask audit
[viết 2–3 câu: phần nào được tính loss, phần nào bị loại, vì sao]

## 2 · Train
Config: r=16, α=32, all-linear, lr 2e-4, 1 epoch (fp16, Colab T4, 130 steps) · rows: 1040 · thời gian: 11.8 phút.
[viết 1–2 câu: loss nói gì, và vì sao không dùng nó để kết luận]

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = [số])

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | [điền mode] | [số] | [số] |
| adapted | zero | [số] | [số] |
| regression: contract còn lại | base → adapted | [số] → [số] | |

Kết luận: [viết: train có thắng prompt mạnh nhất không, trên contract nào, đổi lại cái gì]

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | [số] |
| [điền file] | [số] | [số] |

[viết 1–2 câu: export có làm mất gì không? template có nằm trong GGUF không?]

## 5 · Điều chúng tôi chưa chắc
[viết: giới hạn của phép đo: số task, k, một seed, máy khác nhau …]
