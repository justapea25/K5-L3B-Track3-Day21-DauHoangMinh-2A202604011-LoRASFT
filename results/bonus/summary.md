# Bonus · adapted runs (cùng dev task IDs, k = 3, batch 4, temperature 0.7)

| run | config | contract | mode | n | pass^1 | pass^k | format | tok/solved |
|---|---|---|---|---|---|---|---|---|
| main · base-tool-few | r=16 α=32 all-linear lr 2e-4 · tool | tool | few | 60 | 0.30 | 0.27 | 1.00 | 13283 |
| main · adapted-tool-zero | r=16 α=32 all-linear lr 2e-4 · tool | tool | zero | 60 | 0.99 | 0.98 | 1.00 | 3393 |
| main · base-sql-few | r=16 α=32 all-linear lr 2e-4 · tool | sql | few | 60 | 0.28 | 0.17 | 0.68 | 1816 |
| main · adapted-sql-few | r=16 α=32 all-linear lr 2e-4 · tool | sql | few | 60 | 0.31 | 0.25 | 0.94 | 1668 |
| both-sql-few | r=16 α=32 all-linear lr 0.0002 · tool+sql · 10,092,544 params · 1407 rows · 14.0 min | sql | few | 60 | 0.89 | 0.85 | 1.00 | 567 |
| both-sql-zero | r=16 α=32 all-linear lr 0.0002 · tool+sql · 10,092,544 params · 1407 rows · 14.0 min | sql | zero | 60 | 0.98 | 0.98 | 1.00 | 295 |
| both-tool-zero | r=16 α=32 all-linear lr 0.0002 · tool+sql · 10,092,544 params · 1407 rows · 14.0 min | tool | zero | 60 | 0.98 | 0.98 | 1.00 | 3454 |
| lr5e-4-tool-zero | r=16 α=32 all-linear lr 0.0005 · tool · 10,092,544 params · 1040 rows · 11.2 min | tool | zero | 60 | 1.00 | 1.00 | 1.00 | 3396 |
| lr5e-5-tool-zero | r=16 α=32 all-linear lr 5e-05 · tool · 10,092,544 params · 1040 rows · 11.2 min | tool | zero | 60 | 0.94 | 0.90 | 1.00 | 3615 |
| qv-sql-few | r=70 α=140 ['q_proj', 'v_proj'] lr 0.0002 · tool · 10,035,200 params · 1040 rows · 9.0 min | sql | few | 60 | 0.31 | 0.30 | 1.00 | 1661 |
| qv-tool-zero | r=70 α=140 ['q_proj', 'v_proj'] lr 0.0002 · tool · 10,035,200 params · 1040 rows · 9.0 min | tool | zero | 60 | 0.94 | 0.88 | 1.00 | 3568 |
| r4-tool-zero | r=4 α=32 all-linear lr 0.0002 · tool · 2,523,136 params · 1040 rows · 11.2 min | tool | zero | 60 | 0.91 | 0.90 | 1.00 | 3832 |
| r64-tool-zero | r=64 α=32 all-linear lr 0.0002 · tool · 40,370,176 params · 1040 rows · 11.3 min | tool | zero | 60 | 0.99 | 0.98 | 1.00 | 3434 |

## Export: có / không gửi enable_thinking=false

| run | file | MB | pass^k | pass^1 |
|---|---|---|---|---|
| main (template kwargs) | adapted (HF, trước export · cùng task) | — | 1.00 | 1.00 |
| main (template kwargs) | n21-f16.gguf | 1198.2 | 1.00 | 1.00 |
| main (template kwargs) | n21-Q8_0.gguf | 639.4 | 1.00 | 1.00 |
| main (template kwargs) | n21-Q4_K_M.gguf | 396.7 | 0.77 | 0.88 |
| bonus --no-template-kwargs | adapted (HF, trước export · cùng task) | — | 1.00 | 1.00 |
| bonus --no-template-kwargs | n21-f16.gguf | 1198.2 | 0.33 | 0.40 |
| bonus --no-template-kwargs | n21-Q8_0.gguf | 639.4 | 0.27 | 0.41 |
| bonus --no-template-kwargs | n21-Q4_K_M.gguf | 396.7 | 0.20 | 0.37 |
