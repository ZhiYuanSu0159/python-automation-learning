import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

BASE_URL = "https://jsonplaceholder.typicode.com"
POSTS_URL = f"{BASE_URL}/posts"
SINGLE_POST_URL = f"{POSTS_URL}/1"  # 用于 GET/PUT/DELETE 单个帖子

# API_URL = "https://api.moonshot.cn/v1/chat/completions"
API_URL = "https://api.deepseek.com/chat/completions"
# 密钥只从环境变量 / .env 读取，任何情况下都不要写进代码
API_KEY = os.getenv("DEEPSEEK_API_KEY")

# 价格表：元 / 百万 tokens（Moonshot 官方价，2026-11 查询）
# 输入按「缓存未命中」价计——保守估计；命中缓存时输入只要 1.1 元/百万
PRICING = {
    "kimi-k2.6": {"input": 6.5, "output": 27.0},
    "deepseek-flash": {"input": 1.0, "output": 4.0, "cached_input": 0.02},
}
