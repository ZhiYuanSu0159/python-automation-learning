import time
import requests

from utils import metrics

DEFAULT_TIMEOUT = (5,60)
RETRYABLE_STATUS = {429, 500, 502, 503, 504}

def _retry_after(response, fallback_wait):
    """优先使用响应头 Retry-After 的秒数，否则用指数退避时间"""
    retry_after = response.headers.get("Retry-After")
    if not retry_after:
        return fallback_wait
    try:
        return max(float(retry_after), 0)
    except (TypeError, ValueError):
        return fallback_wait

def post_with_retry(url, headers, body, max_retries=4,base_wait=2, timeout = DEFAULT_TIMEOUT):
    last_response = None
    start = time.perf_counter()

    for attempt in range(max_retries):
        try:
            last_response = requests.post(url, headers=headers, json=body, timeout=timeout)
        except requests.RequestException as exc:
            if attempt == max_retries - 1:
                raise
            wait = base_wait * (2 ** attempt)
            print(f"[retry] 网络异常 {exc!r}，{wait}s 后重试（{attempt + 1}/{max_retries}）")
            time.sleep(wait)
            continue

        if last_response.status_code not in RETRYABLE_STATUS:
            break

        if attempt == max_retries - 1:
            break

        wait = _retry_after(last_response, base_wait * (2 ** attempt))
        print(f"[retry] 状态码 {last_response.status_code}，{wait}s 后重试（{attempt + 1}/{max_retries}）")
        time.sleep(wait)

    elapsed_ms = (time.perf_counter() - start) * 1000

    # usage 是计费依据：输入(prompt)和输出(completion)价格不同，必须分开记
    usage = {}
    try:
        usage = last_response.json().get("usage", {})
    except ValueError:
        pass  # 非 JSON 响应（如网关错误页）没有 usage，按 0 记

    tokens = usage.get("total_tokens", 0)
    prompt_tokens = usage.get("prompt_tokens", 0)          # 输入 token
    completion_tokens = usage.get("completion_tokens", 0)  # 输出 token
    cache_hit_tokens = usage.get("prompt_cache_hit_tokens", 0)  #hit
    cache_miss_tokens = usage.get("prompt_cache_miss_tokens", 0)

    # model 也一起记：算成本时要按模型查单价
    metrics.record(elapsed_ms, tokens, prompt_tokens, completion_tokens, body.get("model"), cache_hit_tokens=cache_hit_tokens, cache_miss_tokens=cache_miss_tokens)
    return last_response, elapsed_ms