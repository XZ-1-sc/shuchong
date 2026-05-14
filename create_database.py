import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='@shuchong060128',
    port=3306,
)

cursor = conn.cursor()

#创建数据库
cursor.execute('CREATE DATABASE IF NOT EXISTS shuchong')
print("数据库shuchong创建成功")

#查看所有数据库
cursor.execute('SHOW DATABASES')
for db in cursor:
    print(db[0])

cursor.close()
conn.close()