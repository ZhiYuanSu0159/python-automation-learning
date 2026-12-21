import pytest
import requests
from config.settings import API_URL, API_KEY
from utils.client import post_with_retry


def test_kimi_once():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": "deepseek-flash",
        "messages": [{"role": "user", "content":
                           ("今天是晴天，南京的梧桐树已经黄了，风一吹叶子落了一地。"
                            "我们正在练习Python接口测试，目标是学会计算API调用成本。"
                            "成本包括输入token和输出token，输入还分缓存命中和未命中两种价格。\n" * 20) + "1+1等于几？请只回答数字。"
                    }]
    }

    # 注意：返回的是元组 (response, elapsed_ms)
    response, elapsed_ms = post_with_retry(API_URL, headers, body)
    data = response.json()
    tokens = data.get("usage", {}).get("total_tokens", 0)
    print(f"[metrics] {elapsed_ms:.0f} ms，{tokens} tokens")
    assert response.status_code == 200
    print(f"耗时 {elapsed_ms:.0f} ms")

    answer = response.json()["choices"][0]["message"]["content"]
    assert "2" in answer


@pytest.mark.smoke
def test_deepseek_smoke():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    body = {"model": "deepseek-flash",
            "messages": [{"role": "user", "content": "1+1等于几？请只回答数字。"}]}
    response,elapsed_ms = post_with_retry(API_URL, headers, body)
    assert response.status_code == 200
    answer = response.json()["choices"][0]["message"]["content"]
    assert "2" in answer