from db.connection import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS works (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        title VARCHAR(200) NOT NULL,
        word_count INT DEFAULT 0,
        goal_words INT DEFAULT 500,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
""")
print("作品表 works 创建成功")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS chapters (
        id INT AUTO_INCREMENT PRIMARY KEY,
        work_id INT NOT NULL,
        title VARCHAR(200) DEFAULT '新章节',
        content LONGTEXT,
        sort_order INT DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (work_id) REFERENCES works(id) ON DELETE CASCADE
    )
""")
print("章节表 chapters 创建成功")

cursor.execute("DESCRIBE works")
for row in cursor:
    print(row)
print("---")
cursor.execute("DESCRIBE chapters")
for row in cursor:
    print(row)

cursor.close()
conn.close()