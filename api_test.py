import requests

# 这里就是你要找的完整接口地址
API_URL = "https://api.moonshot.cn/v1/chat/completions"

# 替换成你自己的 API Key
API_KEY = "sk-2Gps1QpaPb26DFs0EDGjXB8iBIcrOH7J4q5Bf6IUdQkob2tP"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

body = {
    "model": "kimi-k2.6",  # 你提到的 kimi2.6，在代码里通常写作 kimi-k2.6
    "messages": [
        {"role": "user", "content": "1+1等于几？请只回答数字。"}
    ]
}

response = requests.post(API_URL, headers=headers, json=body)
print("状态码:", response.status_code)
print("返回内容:", response.json())