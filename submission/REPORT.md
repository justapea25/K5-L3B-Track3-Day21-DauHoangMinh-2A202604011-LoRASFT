# LAB 21 · Báo cáo (1 trang)

Nhóm: Dau Hoang Minh (cá nhân) · Máy: Colab T4 (train + bước 3) · Mac M1 (bước 4: llama-server b12977, Metal) · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-DauHoangMinh-2A202604011-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/18qR1rWCjijS6AEMz6IQYCBDmqPgjxAxN (adapter `n21-lora/`, `n21-f16.gguf`, `n21-Q8_0.gguf`, `n21-Q4_K_M.gguf`) · Công cụ AI đã dùng: Claude Code (Claude Opus 5.5): setup môi trường, viết notebook Colab, debug lỗi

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

## 6 · Bonus
Mọi run đều là `live`, chạy trên cùng 60 dev task mỗi contract, k = 3, batch 4, temperature 0.7 như bước 3 (`steps/bonus_eval.py`, `results/bonus/summary.md`). Base không chạy lại vì cùng model, cùng task, cùng seed thì cho đúng số cũ.

**Micro-sweep rank × learning rate** (mỗi run chỉ đổi một thứ so với main r=16, lr 2e-4; α giữ 32; contract tool, prompt zero)

| run | r | lr | tham số | pass^1 | pass^k | tok / solved | train loss TB |
|---|---|---|---|---|---|---|---|
| r4 | 4 | 2e-4 | 2.52M | 0.91 | 0.90 | 3832 | 0.058 |
| main | 16 | 2e-4 | 10.09M | 0.99 | 0.98 | 3393 | — (run chính không lưu số này) |
| r64 | 64 | 2e-4 | 40.37M | 0.99 | 0.98 | 3434 | 0.055 |
| lr5e-5 | 16 | 5e-5 | 10.09M | 0.94 | 0.90 | 3615 | 0.099 |
| lr5e-4 | 16 | 5e-4 | 10.09M | 1.00 | 1.00 | 3396 | 0.059 |

Trục rank: từ r=4 lên r=16 thì pass^k tăng 0.90 → 0.98 (5 task). r=4 hỏng chủ yếu ở các bước thay đổi state: gán xe nhưng không đổi trạng thái xe (6 lần), nói "đã gán" mà database chưa đổi (4 lần). Lên r=64 không tăng thêm (0.98) dù tham số gấp 4, nên với 1040 dòng train thì r=16 là đủ. Trục learning rate: lr 5e-5 học chưa tới sau 1 epoch, train loss trung bình cao gấp đôi (0.099) và pass^k chỉ 0.90. lr 5e-4 đạt 1.00, nhưng so với 0.98 của main chỉ hơn đúng 1 task, nằm trong mức nhiễu nên tôi không coi là tốt hơn. Kết luận của sweep: r=16, lr 2e-4 nằm ở vùng đã bão hoà. Giảm một bậc ở trục nào (r=4 hay lr 5e-5) cũng mất khoảng 0.08, còn tăng một bậc thì không cải thiện rõ. Cả 5 run đều có format 1.00 nên khác biệt nằm ở quyết định, không ở định dạng. Lưu ý: α cố định 32 nên đổi r cũng đổi luôn hệ số α/r (8 / 2 / 0.5). Đây là cách chạy mặc định của lab, mỗi lần đổi một flag, nên phần rank không tách được ảnh hưởng của rank với ảnh hưởng của hệ số α/r.

**Train cả hai contract** (`--contracts tool sql`, 1407 rows, 14.0 phút, 10.09M tham số)

| adapter | tool · zero | sql · few | sql · zero |
|---|---|---|---|
| base | 0.27 (few, prompt tốt nhất) | 0.17 | — |
| main (chỉ tool) | 0.98 | 0.25 | — |
| both (tool + sql) | 0.98 | 0.85 | 0.98 |

Khi train cả hai contract thì không còn contract nào "chưa train" để làm regression check như bước 3. Regression lúc này phải đo bằng cách so từng contract với adapter chuyên biệt của nó trên cùng task ID: thêm dữ liệu SQL không làm tool-call tụt (0.98 → 0.98, pass^1 0.99 → 0.98). SQL thì tăng mạnh (0.17 → 0.85 few, 0.98 zero) và tốn ít token hơn hẳn (567 và 295 token / task giải được, so với 1668 của main). Muốn biết adapter có làm hỏng khả năng chung của model hay không thì cần một bộ đo nằm ngoài cả hai contract (ví dụ câu hỏi thường hoặc một benchmark chung), lab này tôi chưa có nên chưa kết luận được phần đó.

**`q_proj,v_proj` so với all-linear ở số tham số tương đương** (r=70, α=140: 10.04M tham số, so với 10.09M của all-linear r=16)

| target | tham số | tool · zero pass^k (pass^1) | sql · few pass^k | thời gian train |
|---|---|---|---|---|
| all-linear r=16 | 10.09M | 0.98 (0.99) | 0.25 | 11.8 phút |
| q_proj,v_proj r=70 | 10.04M | 0.88 (0.94) | 0.30 | 9.0 phút |

Cùng ngân sách tham số, chỉ adapt attention kém hơn all-linear 0.10 pass^k trên contract được train (6/60 task), dù loss cuối vẫn xuống gần 0 (0.005). Kết quả này khớp với "LoRA Without Regret": phần lớn khả năng nằm ở các lớp MLP, nên LoRA chỉ trên attention học kém hơn, dồn rank cao vào q/v cũng không bù lại được. SQL chênh 0.25 → 0.30 chỉ khoảng 3 task nên tôi coi là nhiễu.

**Export không gửi `enable_thinking=false`** (`--no-template-kwargs`, 30 task như bước 4)

| file | pass^k có kwargs | pass^k không kwargs (pass^1) |
|---|---|---|
| n21-f16.gguf | 1.00 | 0.33 (0.40) |
| n21-Q8_0.gguf | 1.00 | 0.27 (0.41) |
| n21-Q4_K_M.gguf | 0.77 | 0.20 (0.37) |

GGUF vẫn mang chat template, nhưng nếu không gửi `enable_thinking=false` thì template không chèn khối `<think>\n\n</think>` rỗng vào cuối prompt. Lúc train thì lượt assistant cuối luôn có khối rỗng này, nên prompt lúc chấm không còn là prefix của text lúc train. Model rơi vào chế độ thinking và tự viết suy luận, nên số token sinh trung bình tăng từ 93 lên 229. Ở Q8_0, 42/90 lần thử kết thúc mà "không có câu trả lời cuối", trong đó 33 lần sinh đủ 160 token tối đa, tức hết ngân sách giữa chừng (bản có kwargs: 0/90). Các lỗi còn lại là gọi `update_status` trước `get_shipment`. Trọng số không đổi, chỉ đổi template, mà pass^k rơi từ 1.00 xuống 0.27. Vì vậy khi deploy, cấu hình template phải đi cùng adapter.
