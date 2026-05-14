from db.connection import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT * FROM users")
for row in cursor:
    print(row)

cursor.close()
conn.close()