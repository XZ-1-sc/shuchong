from db.connection import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
     CREATE TABLE IF NOT EXISTS todos (
     id INT AUTO_INCREMENT PRIMARY KEY,
     user_id INT NOT NULL,
     title VARCHAR(200) NOT NULL,
     priority ENUM('高','中','低') DEFAULT '中',
     due_time DATETIME,
     is_done TINYINT DEFAULT 0,
     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
     FOREIGN KEY(user_id) REFERENCES users(id)
     )
""")
cursor.execute("ALTER TABLE todos CHANGE due_titme due_time DATETIME")
print("待办表todos创建成功")

cursor.execute("DESCRIBE todos")
for row in cursor:
    print(row)

cursor.close()
conn.close()