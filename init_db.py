from db.connection import get_connection

conn = get_connection()
cursor = conn.cursor()

#建立用户表
cursor.execute("""
       CREATE TABLE IF NOT EXISTS users (
           id INT AUTO_INCREMENT PRIMARY KEY,
           username VARCHAR(50) NOT NULL UNIQUE,
           password VARCHAR(255) NOT NULL,
           created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

print("用户表users创建成功")

#查看表结构
cursor.execute("DESCRIBE users")
for row in cursor:
    print(row)

cursor.close()
conn.close()