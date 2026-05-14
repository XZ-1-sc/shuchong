import os
import pymysql.cursors

DB_CONFIG = {
    "host": os.getenv("SHUCHONG_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("SHUCHONG_DB_PORT", 3306)),
    "user": os.getenv("SHUCHONG_DB_USER", "root"),
    "password": os.getenv("SHUCHONG_DB_PASSWORD", ""),
    "database": os.getenv("SHUCHONG_DB_NAME", "shuchong"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.Cursor
}

DEEPSEEK_CONFIG = {
    "api_key": os.getenv("SHUCHONG_DEEPSEEK_KEY", ""),
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-chat"
}