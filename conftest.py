import json
import logging
from pathlib import Path

import pytest

from utils import metrics

# 配置日志格式和级别
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

RESULTS = {}
_STARTS = {}

def pytest_runtest_setup(item):
    _STARTS[item.nodeid] = len(metrics.CALLS)

@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item,call):
    report = yield

    if report.when != "call":
        return report

    start = _STARTS.get(item.nodeid,len(metrics.CALLS))
    calls = metrics.CALLS[start:]

    # 按模型分组累加：一个用例里可能调了多个模型，成本必须分开算
    by_model = {}
    for c in calls:
        slot = by_model.setdefault(c["model"] or "unknown", {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "calls": 0,
            "cache_hit_tokens":0,
            "cache_miss_tokens":0,
        })
        slot["prompt_tokens"] += c["prompt_tokens"]
        slot["completion_tokens"] += c["completion_tokens"]
        slot["calls"] += 1
        slot["cache_hit_tokens"] += c["cache_hit_tokens"]
        slot["cache_miss_tokens"] += c["cache_miss_tokens"]

    RESULTS[item.nodeid] = {
        "outcome": report.outcome, # passed / failed / skipped
        "duration_ms": round(report.duration * 1000, 1),# pytest 自己统计的用例耗时
        "api_elapsed_ms": round(sum(c["elapsed_ms"] for c in calls), 1),# 用例期间 API 总耗时
        "total_tokens": sum(c["tokens"] for c in calls),# 用例期间 token 总量
        "prompt_tokens": sum(c["prompt_tokens"] for c in calls),# 输入 token
        "completion_tokens": sum(c["completion_tokens"] for c in calls),# 输出 token
        "api_calls": len(calls),# 调用次数
        "by_model": by_model,# 按模型拆开：{模型名: {输入、输出、次数}}
        "cache_hit_tokens": sum(c["cache_hit_tokens"] for c in calls),
        "cache_miss_tokens":sum(c["cache_miss_tokens"] for c in calls)
    }
    return report

def pytest_sessionfinish(session,exitstatus):
    if session.config.option.collectonly:
        return
    out_dir = Path("reports")
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / "raw_metrics.json"
    out_file.write_text(
        json.dumps(RESULTS, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\n[metrics] 已写入 {out_file}（{len(RESULTS)} 条用例）")


