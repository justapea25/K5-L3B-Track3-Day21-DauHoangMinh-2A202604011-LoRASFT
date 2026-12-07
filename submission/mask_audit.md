# Mask audit · A-0002 · decision 3/4

Người dùng: Lo lx-0260 bi tre, doi sang xe khac phu hop giup toi.

## Phần được tính loss (37 / 1194 token)

```text
<tool_call>
{"name": "assign_vehicle", "arguments": {"shipment_id": "LX-0260", "vehicle_id": "XL-89"}}
</tool_call><|im_end|>
```

## Phần bị loại khỏi loss (trích)

```text
"customer_id": "C-002", "origin_hub": "CT1", "dest_city": "Cần Thơ", "status": "in_transit", "cold_chain": 0, "weight_kg": 1800, "promised_date": "2027-03-13", "vehicle_id": "XL-90"}
</tool_response><|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "find_vehicles", "arguments": {"hub": "CT1", "vehicle_type": "truck", "min_capacity_kg": 1800}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
[{"vehicle_id": "XL-89", "type": "truck", "capacity_kg": 3000}, {"vehicle_id": "XL-87", "type": "truck", "capacity_kg": 5000}]
</tool_response><|im_end|>
<|im_start|>assistant
<think>

</think>
```

| Kiểm tra                                           | Kết quả                                                  |
| --------------------------------------------------- | ---------------------------------------------------------- |
| Tool result có bị tính loss không               | False                                                      |
| Prompt lúc inference là prefix của text training | True                                                       |
| Số token supervised theo mode                      | {'decision': 37, 'all-assistant': 106, 'everything': 1194} |
| Render cả trajectory: số lượt có prefix đúng | 1/4                                                        |

## Nhận xét của bạn

Ở mode `decision`, loss chỉ rơi vào 37/1194 token (3.1%): đúng một khối `<tool_call>…</tool_call><|im_end|>` là quyết định tiếp theo của model; system prompt, câu của user, các lượt assistant trước và mọi tool result đều là context (xám). Tool result không được tính loss vì đó là dữ liệu do database/tool trả về chứ không phải thứ model phải sinh ra; nếu train lên nó, model sẽ học cách tự "bịa" kết quả tool thay vì gọi tool rồi đọc kết quả thật. Mode `everything` tính loss trên cả 1194 token, nên phần lớn gradient đi vào việc học thuộc system prompt và dữ liệu database, trong khi phần quyết định chỉ chiếm vài phần trăm. Kiểm tra cũng cho thấy prompt lúc inference là prefix của text lúc train; ngược lại, nếu render cả trajectory một lần thì chỉ 1/4 lượt giữ được prefix (template Qwen3 viết lại các lượt cũ), nên mỗi quyết định phải là một dòng riêng.
