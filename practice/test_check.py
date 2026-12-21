import time
import requests
from config.settings import API_URL, API_KEY, PRICING


def test_check():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": "deepseek-flash",
        "messages": [{"role": "user",
                      "content":
                           ("今天是晴天，南京的梧桐树已经黄了，风一吹叶子落了一地。"
                            "我们正在练习Python接口测试，目标是学会计算API调用成本。"
                            "成本包括输入token和输出token，输入还分缓存命中和未命中两种价格。\n" * 20) + "1+1等于几？请只回答数字。"
                      }]
    }
    response = None
    start_time = time.perf_counter()

    for attempt in range(3):
        response = requests.post(API_URL, headers=headers, json=body, timeout=60)
        if response.status_code == 200:
            break

    if response is None or response.status_code != 200:
        print("失败详情：", response.status_code, response.text)
    assert response is not None and response.status_code == 200, f"false,请求失败status:{response.status_code}"
    end_time = time.perf_counter()
    all_time = (end_time - start_time) * 1000
    data = response.json()
    hit_tokens = data["usage"].get("prompt_cache_hit_tokens",0)
    miss_tokens = data["usage"].get("prompt_cache_miss_tokens",0)
    prompt_tokens = data["usage"]["prompt_tokens"]
    completion_tokens = data["usage"]["completion_tokens"]
    total_tokens = prompt_tokens + completion_tokens
    model = data["model"]
    price = PRICING.get(model)
    if price is None:
        print(f"当前的模型是：{model}")
        money = None
    else:
        money = (hit_tokens * price["cached_input"]  + miss_tokens * price["input"] + completion_tokens * price["output"]) /1000000
    if money is None:
        print(f"用时：{all_time}，输入 {prompt_tokens}（命中{hit_tokens} / 未命中 {miss_tokens}） / 输出 {completion_tokens} tokens，金额：未知模型")
    else:
        print(f"用时：{all_time}，输入 {prompt_tokens}（命中{hit_tokens} / 未命中 {miss_tokens}） / 输出 {completion_tokens} tokens，金额：{money:.6f}")

    assert hit_tokens + miss_tokens == prompt_tokens
    assert total_tokens == data["usage"]["total_tokens"]
