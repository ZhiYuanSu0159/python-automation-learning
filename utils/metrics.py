CALLS = []  #记录汇总（每次 API 调用一条）

def record(elapsed_ms, tokens, prompt_tokens=0, completion_tokens=0, model=None,cache_hit_tokens=0,cache_miss_tokens=0):
    CALLS.append({
        "elapsed_ms": elapsed_ms,
        "tokens": tokens,                 # total_tokens：input + output
        "prompt_tokens": prompt_tokens,   # 输入 token（便宜）
        "completion_tokens": completion_tokens,  # 输出 token（贵，约 4 倍）
        "model": model,                   # 按模型查单价用
        "cache_hit_tokens":cache_hit_tokens,
        "cache_miss_tokens":cache_miss_tokens,
    })
