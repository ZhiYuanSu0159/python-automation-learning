import os
from pathlib import Path
from dotenv import load_dotenv

from api_test import API_KEY

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

BASE_URL = "https://jsonplaceholder.typicode.com"
POSTS_URL = f"{BASE_URL}/posts"
SINGLE_POST_URL = f"{POSTS_URL}/1"  # 用于 GET/PUT/DELETE 单个帖子

API_URL = "https://api.moonshot.cn/v1/chat/completions"
# API_KEY = "sk-2Gps1QpaPb26DFs0EDGjXB8iBIcrOH7J4q5Bf6IUdQkob2tP

API_KEY = os.getenv("KIMI_API_KEY")
