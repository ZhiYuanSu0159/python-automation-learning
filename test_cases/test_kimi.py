import re
import time

import allure
import pytest
import requests

from config.settings import API_URL
from config.settings import API_KEY

TEST_DATA = [
    ("1+1等于几？请只回答数字。", "2"),
    ("中国的首都是哪里？请只回答城市名。", "北京"),
    ("请把'hello'翻译成中文。", "你好"),
    ("天空是什么颜色？请只回答两个字。", "蓝色"),
]

@allure.feature("KIMI TEST")
@allure.story("answer question ability")
@pytest.mark.parametrize("prompt,expected", TEST_DATA)  #装饰器遍历列表
def test_kimi_qa(prompt, expected):
    """test of kimi api about answer question"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",  #这里用f目的是使请求头{}内数据会被变量识别并替换
        "Content-Type": "application/json"
    }
    body = {
        "model": "kimi-k2.6",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    # response = requests.post(API_URL, headers=headers, json=body)
    response = post_with_retry(API_URL,headers,body)
    print("status:", response.status_code)
    print("body:", response.text)

    # 响应太快导致报错，添加睡眠时间
    # time.sleep(25)
    assert response.status_code == 200, f"200状态码校验{response.status_code}"

    data = response.json()
    answer = data["choices"][0]["message"]["content"]
    assert expected in answer, f"回答中未包含'{expected}'，实际回答：{answer}"

#最大5次，每次等待5s
def post_with_retry(url, headers, body, max_retries=5,wait=25):
    for i in range(max_retries):
        response = requests.post(url, headers=headers, json=body)
        if response.status_code == 200:
            return response
        if response.status_code == 429:
            print(f"限流{i + 1} , {wait}重试")
            time.sleep(wait)
            continue
        else:
            return response

@pytest.fixture
def kimi_client ():
    def call(prompt):
        headers = {
            "Authorization":f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        body = {
            "model": "kimi-k2.6",
            "messages": [
                {
                    "role":"user","content":prompt
                }
            ]
        }
        response = requests.post(API_URL, headers=headers, json=body)
        assert response.status_code == 200, f"状态码错误: {response.status_code}"
        data = response.json()
        answer = data["choices"][0]["message"]["content"]
        is_success(answer)
        return response.json()["choices"][0]["message"]["content"]
    return call

def is_success(answer: str) -> bool:
    if not answer or not answer.strip():
        return False
    error_pattern = re.compile(r"(error|失败|无法回答|抱歉|出错了|exception)", re.I)
    return error_pattern.search(answer) is None

@allure.feature("AI 大模型测试")
@allure.story("基础问答能力")
@pytest.mark.parametrize("prompt, expected", TEST_DATA)
def test_kimi_qa(kimi_client, prompt, expected):
    answer = kimi_client(prompt)
    assert expected in answer, f"回答中未包含'{expected}'，实际回答：{answer}"

# def test_kimi_simple_math():
#
#     headers = {
#         "Authorization": f"Bearer {API_KEY}",
#         "Content-Type": "application/json"
#     }
#
#     body = {
#         "model": "kimi-k2.6",
#         "messages": [
#             {"role": "user", "content": "1+1等于几？请只回答数字。"}
#         ]
#     }
#     # print("DEBUG KEY:", API_KEY)
#
#     response = requests.post(API_URL, headers=headers, json=body)
#     print(response.json())
#
#     assert response.status_code == 200 , f"状态码错误，预期200实际{response.status_code}"
#     assert "id" in response.json() ,  "返回数据缺少 id 字段"
#     answer = response.json()["choices"][0]["message"]["content"]
#     assert "2" in answer
