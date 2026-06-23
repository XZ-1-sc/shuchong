"""运行配置：所有敏感信息从环境变量或 .env 文件读取。"""

import os

import pymysql.cursors
from dotenv import load_dotenv


load_dotenv()

DB_CONFIG = {
    "host": os.getenv("SHUCHONG_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("SHUCHONG_DB_PORT", "3306")),
    "user": os.getenv("SHUCHONG_DB_USER", "root"),
    "password": os.getenv("SHUCHONG_DB_PASSWORD", ""),
    "database": os.getenv("SHUCHONG_DB_NAME", "shuchong"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.Cursor,
}

DEEPSEEK_CONFIG = {
    "api_key": os.getenv("SHUCHONG_DEEPSEEK_KEY", ""),
    "base_url": os.getenv("SHUCHONG_DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
    "model": os.getenv("SHUCHONG_DEEPSEEK_MODEL", "deepseek-chat"),
}
