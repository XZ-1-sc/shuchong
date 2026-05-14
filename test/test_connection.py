import mysql.connector

#连接数据库
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    passwd='@shuchong060128',
    port=3306
)

cursor = conn.cursor()
cursor.execute("SELECT VERSION()")
result = cursor.fetchone()
print(result)

#关闭连接
cursor.close()
conn.close()