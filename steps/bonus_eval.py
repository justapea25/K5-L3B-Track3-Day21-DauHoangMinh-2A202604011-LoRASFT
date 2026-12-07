#!/usr/bin/env python3
"""Bonus experiments · evaluate ONLY an adapted model on the same dev task IDs as step 3.

The base numbers do not change between bonus runs (same model, same tasks, same k, same batch → same sampling
seeds), so re-running them would only burn GPU time. Results go to results/bonus/ so the main step-3 files
(results/base-*.json, results/adapted-*.json, results/compare.json) are never overwritten.

    python steps/bonus_eval.py --adapter adapters/bonus-qv --tag qv --runs tool:zero sql:few
    python steps/bonus_eval.py --summary          # results/bonus/summary.md from every bonus run so far

Keep --batch equal to the one used in step 3: evaluate.run seeds sampling with (round, batch offset), so a
different batch size means different samples, not just a different speed.
"""
import argparse
import json

from _common import ROOT, banner

from labkit import data, evaluate

ap = argparse.ArgumentParser()
ap.add_argument("--adapter")
ap.add_argument("--tag", help="short name of the experiment, e.g. qv, both, r4, lr5e-5")
ap.add_argument("--runs", nargs="+", default=["tool:zero", "sql:few"], help="contract:mode pairs")
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--batch", type=int, default=4)
ap.add_argument("--limit", type=int)
ap.add_argument("--summary", action="store_true")
a = ap.parse_args()

B = ROOT / "results" / "bonus"
B.mkdir(parents=True, exist_ok=True)
load = lambda p: json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def summary():
    main = {n: load(ROOT / "results" / f"{n}.json") for n in ("base-tool-few", "adapted-tool-zero",
                                                            "base-sql-few", "adapted-sql-few")}
    rows = []
    for n, r in main.items():
        if r:
            rows.append((f"main · {n}", "r=16 α=32 all-linear lr 2e-4 · tool", r))
    for p in sorted(B.glob("*.json")):
        r = load(p)
        if not r or "pass_k" not in r:
            continue
        m = r.get("train_meta") or {}
        c = m.get("config", {})
        cfg = (f"r={c.get('r')} α={c.get('alpha')} {c.get('target_modules')} lr {c.get('lr')} · "
               f"{'+'.join(c.get('contracts', []))} · {m.get('trainable_params', 0):,} params · "
               f"{m.get('rows', '?')} rows · {m.get('wall_s', 0) / 60:.1f} min") if c else ""
        rows.append((p.stem, cfg, r))
    md = ["# Bonus · adapted runs (cùng dev task IDs, k = 3, batch 4, temperature 0.7)", "",
          "| run | config | contract | mode | n | pass^1 | pass^k | format | tok/solved |",
          "|---|---|---|---|---|---|---|---|---|"]
    for name, cfg, r in rows:
        md.append(f"| {name} | {cfg} | {r['contract']} | {r['mode']} | {r['n_tasks']} | {r['pass1']:.2f} | "
                  f"{r['pass_k']:.2f} | {r.get('format', 0):.2f} | {r['tokens_per_solved'] or '—'} |")
    nt = B / "no_template" / "export.json"
    me = ROOT / "results" / "export.json"
    if load(nt) or load(me):
        md += ["", "## Export: có / không gửi enable_thinking=false", "",
               "| run | file | MB | pass^k | pass^1 |", "|---|---|---|---|---|"]
        for tag, ex in (("main (template kwargs)", load(me)), ("bonus --no-template-kwargs", load(nt))):
            for f in (ex or {}).get("files", []):
                md.append(f"| {tag} | {f['file']} | {f['size_mb'] or '—'} | {f['pass_k']:.2f} | {f['pass1']:.2f} |")
    (B / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if a.summary:
    summary()
    raise SystemExit(0)

from labkit.generate import HFBackend  # noqa: E402  (heavy import only when evaluating)

assert a.adapter and a.tag, "--adapter and --tag are required"
ref = load(ROOT / "results" / "adapted-tool-zero.json")
dev = [t for t in data.load_tasks() if t["split"] == "dev"]
meta = load(ROOT / a.adapter / "train_meta.json") or {}
tm = {"config": meta.get("config"), "trainable_params": meta.get("trainable_params"),
      "rows": (meta.get("dataset") or {}).get("rows"), "wall_s": meta.get("wall_s"), "steps": meta.get("steps"),
      "loss_log": meta.get("loss_log")}
be = HFBackend(adapter=str(ROOT / a.adapter))
out = []
for spec in a.runs:
    c, mode = spec.split(":")
    tasks = [t for t in dev if t["contract"] == c]
    tasks = tasks[: a.limit] if a.limit else tasks
    banner(f"bonus · {a.tag} · {c} · {mode} · {len(tasks)} tasks × k={a.k}")
    r = evaluate.run(be, tasks, c, mode=mode, k=a.k, temperature=a.temperature, batch_size=a.batch, label="live")
    r["name"] = f"{a.tag}-{c}-{mode}"
    r.update(adapter=a.adapter, adapter_origin="student", evaluation="live", batch=a.batch, train_meta=tm)
    if c == "tool" and ref and not a.limit:
        r["same_task_ids_as_main"] = r["task_ids"] == ref["task_ids"]
    (B / f"{r['name']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    out.append(r)
    print(evaluate.table([r]), flush=True)
summary()
