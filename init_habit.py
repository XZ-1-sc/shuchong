from db.connection import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
     CREATE TABLE IF NOT EXISTS habits(
     id INT AUTO_INCREMENT PRIMARY KEY,
     user_id INT NOT NULL,
     name VARCHAR(100) NOT NULL,
     frequency ENUM('每日','每周') DEFAULT '每日',
     target_days INT DEFAULT 7,
     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
     FOREIGN KEY (user_id) REFERENCES users(id)
     )
""")
print("习惯表habits创建成功")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS habit_logs(
    id INT AUTO_INCREMENT PRIMARY KEY,
    habit_id INT NOT NULL,
    check_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (habit_id) REFERENCES habits(id),
    UNIQUE KEY unique_check (habit_id,check_date)
    )
""")
print("打卡记录habit_logs创建成功")

cursor.execute("DESCRIBE habits")
for row in cursor:
    print(row)

print("---")

cursor.execute("DESCRIBE habit_logs")
for row in cursor:
    print(row)

cursor.close()
conn.close()