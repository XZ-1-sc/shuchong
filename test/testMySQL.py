"""最小化数据库连通性检查：配置统一来自 .env。"""

from db.connection import get_connection


connection = get_connection()
try:
    print("连接成功")
finally:
    connection.close()
