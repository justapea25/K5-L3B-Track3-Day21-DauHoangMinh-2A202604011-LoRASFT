# LAB 21 · Báo cáo (1 trang)

Nhóm: Dau Hoang Minh (cá nhân) · Máy: Colab T4 (train + bước 3) · Mac M1 (bước 4: llama-server b12977, Metal) · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-DauHoangMinh-2A202604011-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/18qR1rWCjijS6AEMz6IQYCBDmqPgjxAxN (adapter `n21-lora/`, `n21-Q8_0.gguf`, `n21-Q4_K_M.gguf`) · Công cụ AI đã dùng: Claude Code (Claude Opus 5.5): setup môi trường, viết notebook Colab, debug lỗi

## 1 · Mask audit
Mỗi dòng train chỉ tính loss trên quyết định cuối cùng của model (khối `<tool_call>` + `<|im_end|>`, khoảng 3% token); system prompt, câu hỏi, các lượt trước và tool result chỉ là context. Tool result bị loại vì nó là "lời của thế giới": train lên nó sẽ dạy model tự bịa observation. Prompt lúc chấm là prefix của text lúc train nên train và inference nhìn thấy cùng một định dạng.

## 2 · Train
Config: r=16, α=32, all-linear, lr 2e-4, 1 epoch (fp16, Colab T4, 130 steps) · rows: 1040 · thời gian: 11.8 phút.
Loss giảm nhanh từ 0.64 (step 5) xuống khoảng 0.002–0.004 ở cuối epoch, tức model chép gần như hoàn hảo 3% token quyết định trên chính dữ liệu train. Con số này không cho biết model có gọi đúng tool trên task chưa thấy, có làm database đúng trạng thái cuối, hay có ổn định qua 3 lượt không, nên kết luận phải dựa vào bước 3 trên dev chứ không dựa vào loss.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3)

60 dev task tool-call + 60 dev task SQL, temperature 0.7, batch 4 (`results/compare.json`, `results/summary.md`).

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.27 | 13283 |
| adapted | zero | 0.98 | 3393 |
| regression: contract còn lại (SQL, few) | base → adapted | 0.17 → 0.25 | |

Kết luận: Trên contract tool-call, adapter (prompt zero) thắng prompt mạnh nhất của base (few-shot 4 ví dụ) rất xa: pass^k 0.27 → 0.98 trên cùng 60 dev task, k = 3. Đổi lại, chi phí khi chạy còn rẻ hơn: prompt mỗi lượt ngắn hơn (1920 → 1055 token vì không cần ví dụ) và gần như không có lượt hỏng, nên token / task giải được giảm khoảng 4 lần (13283 → 3393); cái giá phải trả là công train (11.8 phút trên T4) và phải giữ một adapter riêng. Trên contract SQL không được train, pass^k đi từ 0.17 lên 0.25 với cùng prompt few-shot, tức không thấy regression; mức +0.08 chỉ tương đương 5/60 task nên tôi chỉ kết luận "không làm hỏng", chưa dám nói adapter làm SQL tốt hơn.

## 4 · Export
30 dev task đầu, k = 3 (`results/export.json`); GGUF chấm bằng llama-server b12977 trên Mac M1 (Metal).

| file | MB | pass^k |
|---|---|---|
| trước export (HF, cùng 30 task) | — | 1.00 |
| n21-f16.gguf | 1198.2 | 1.00 |
| n21-Q8_0.gguf | 639.4 | 1.00 |
| n21-Q4_K_M.gguf | 396.7 | 0.77 |

Chat template nằm trong GGUF (`template_in_gguf: true`). Bản f16 và Q8_0 giữ nguyên pass^k 1.00 như bản HF trên cùng 30 task, nên merge + convert không làm mất gì; Q4_K_M giảm còn 0.77 (pass^1 0.88) dù định dạng tool call vẫn đúng 100%, lỗi nằm ở quyết định (chọn sai loại xe, không đổi trạng thái, quên mở ticket), nên nếu triển khai tôi chọn Q8_0.

## 5 · Điều chúng tôi chưa chắc
- Chỉ 60 dev task cho mỗi contract, k = 3, một lần chạy, temperature 0.7: một task chênh = 0.017 pass^k. Ví dụ base zero cho 0.083 khi chạy batch 16 và 0.067 khi chạy batch 4 (seed sinh phụ thuộc batch), nên chênh lệch nhỏ như regression +0.08 có thể chỉ là nhiễu.
- Dev task là dữ liệu synthetic cùng kiểu câu với train (chỉ khác `task_id`), nên 0.98 là kết quả trong cùng phân phối, chưa nói được gì về câu hỏi thật của người dùng.
- Bước 3 chạy trên Colab T4 (PyTorch, fp32), bước 4 chạy trên Mac M1 (llama.cpp Metal) và chỉ 30 task: so sánh trước/sau export là khác cả máy lẫn backend.
- Chỉ train một cấu hình (r=16, lr 2e-4, 1 epoch), không chọn theo dev, nên không biết đây có phải cấu hình tốt nhất.
