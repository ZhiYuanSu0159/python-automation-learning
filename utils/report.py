import json
from pathlib import Path
from config.settings import PRICING
import math

# print("当前工作目录 CWD =", Path.cwd())
# print("脚本所在目录     =", Path(__file__).resolve().parent)
# print("项目根           =", Path(__file__).resolve().parent.parent)
# report.py 在 utils/ 下，项目根是它的上一级
PROJECT_ROOT = Path(__file__).resolve().parent.parent
raw_path = PROJECT_ROOT / "reports" / "raw_metrics.json"
raw = json.loads(Path(raw_path).read_text(encoding="utf-8"))
called = [r for r in raw.values() if r["api_calls"] > 0]
models = {}
model_lines = []
total_cost = 0
total_calls = 0
unknown_models = set()
FIELDS = ("calls", "prompt_tokens", "completion_tokens","cache_hit_tokens", "cache_miss_tokens")
for r in called:
    for model,stat in r.get("by_model", {}).items():
        if model not in models:
            models[model]={f:0 for f in FIELDS}
        bucket = models[model]
        for f in FIELDS:
            bucket[f] += stat.get(f, 0)

for model,stat in models.items():
    price = PRICING.get(model)
    if price is None:
        unknown_models.add(model)
        continue
    c_out = stat["completion_tokens"] * price["output"] / 1_000_000
    hit = stat["cache_hit_tokens"]
    miss = stat.get("cache_miss_tokens",0)
    if "cached_input" in price and hit + miss > 0:
        c_in = (hit * price["cached_input"] + miss * price["input"]) / 1_000_000
        total_cost += c_in + c_out
        total_calls += stat["calls"]
    else:
        c_in = stat["prompt_tokens"] * price["input"] / 1_000_000
        total_cost += c_in + c_out
        total_calls += stat["calls"]
    model_lines.append(
        f"  {model}: 输入 {stat['prompt_tokens']}（命中 {hit} / 未命中 {miss}）/ 输出 {stat['completion_tokens']} token，"
        f"成本 ¥{c_in + c_out:.6f}（{stat['calls']} 次调用）"
    )

if model_lines:
    print("\n".join(model_lines))
    print(f"合计: {total_calls} 次 ｜ ¥{total_cost:.6f}")
if unknown_models:
    print(f"价格表里没有这些模型，已跳过：{', '.join(sorted(unknown_models))}")
api_calls = sum(r["api_calls"] for r in raw.values())
total = len(raw)
sum_time = [t["api_elapsed_ms"] for t in raw.values() if t["api_elapsed_ms"] > 0 and t["api_calls"] > 0]
avg = sum(sum_time) / len(sum_time) if len(sum_time) > 0 else 0
lat = sorted(sum_time)
idx = max(0, math.ceil(len(lat) * 0.95) - 1)
p95 = lat[idx]
passed = sum(1 for r in raw.values() if r["outcome"] == "passed" )
failed = sum(1 for r in raw.values() if r["outcome"] == "failed")
rate = passed / total if total else 0
token_in = sum(r["prompt_tokens"] for r in called)
token_out = sum(r["completion_tokens"] for r in called)
print(f"API 调用 {api_calls} 次 ｜ 平均 {avg:.0f} ms ｜ P95 {p95:.0f} ms ｜ 总 token {token_in + token_out} = in: {token_in} + out: {token_out}")
print(f"总数{total}, 通过数{passed}, 失败数{failed}, 通过率{rate:.0%}")

