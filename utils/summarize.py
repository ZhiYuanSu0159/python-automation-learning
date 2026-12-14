"""把 reports/raw_metrics.json 汇总成指标（Day 3 第一步：只打印，不写文件）。"""
import json
import math
from pathlib import Path

from config.settings import PRICING

# 读取上一次 pytest 生成的原始数据（键 = nodeid，值 = 该用例的两本账合并结果）
raw = json.loads(Path("reports/raw_metrics.json").read_text(encoding="utf-8"))

# 指标 1：通过率 = 通过的用例数 / 总用例数
total = len(raw)
passed = sum(1 for r in raw.values() if r["outcome"] == "passed")
rate = passed / total if total else 0
print(f"用例数 {total} ｜ 通过 {passed} ｜ 通过率 {rate:.0%}")

# 指标 2：API 耗时 & token —— 口径：只统计真的发起了调用的用例
called = [r for r in raw.values() if r["api_calls"] > 0]
if called:
    lat = sorted(r["api_elapsed_ms"] for r in called)
    avg = sum(lat) / len(lat)                      # 平均：所有样本之和 / 样本数
    idx = max(0, math.ceil(0.95 * len(lat)) - 1)   # P95 的位置：向上取整后再减 1
    p95 = lat[idx]
    tokens = sum(r["total_tokens"] for r in called)
    calls = sum(r["api_calls"] for r in called)
    print(f"API 调用 {calls} 次 ｜ 平均 {avg:.0f} ms ｜ P95 {p95:.0f} ms ｜ 总 token {tokens}")
else:
    print("没有任何用例发起 API 调用，跳过耗时统计")

# 指标 3：预估成本 = 输入 token × 输入单价 + 输出 token × 输出单价（单价按百万 token 计）
# 口径：价格表里没有的模型不瞎猜，跳过并提示；缓存一律按未命中算（保守）
total_cost = 0.0
input_cost = 0.0
output_cost = 0.0
unknown_models = set()
model_lines = []

for r in raw.values():
    for model, m in r.get("by_model", {}).items():
        price = PRICING.get(model)
        if price is None:
            unknown_models.add(model)
            continue
        c_out = m["completion_tokens"] * price["output"] / 1_000_000
        hit = m.get("cache_hit_tokens", 0)
        miss = m.get("cache_miss_tokens", 0)
        if "cached_input" in price and hit + miss > 0:
            c_in = (hit * price["cached_input"] + miss * price["input"]) / 1_000_000
        else:
            c_in = m["prompt_tokens"] * price["input"] / 1_000_000
        total_cost += c_in + c_out
        input_cost += c_in
        output_cost += c_out
        model_lines.append(
            f"  {model}: 输入 {m['prompt_tokens']}（命中 {hit} / 未命中 {miss}）/ 输出 {m['completion_tokens']} token，"
            f"成本 ¥{c_in + c_out:.6f}（{m['calls']} 次调用）"
        )

if model_lines:
    print("\n".join(model_lines))
    print(f"预估总成本 ¥{total_cost:.6f}（输入 ¥{input_cost:.6f} ｜ 输出 ¥{output_cost:.6f}）")
    if calls:
        print(f"单次调用均价 ¥{total_cost / calls:.6f}")
if unknown_models:
    print(f"价格表里没有这些模型，已跳过：{', '.join(sorted(unknown_models))}")
