from db.connection import get_connection

def add_todo(user_id,title,priority="中",due_time=None):
    """新增待办"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (user_id,title,priority,due_time) VALUES (%s,%s,%s,%s)",
        (user_id,title,priority,due_time)
    )
    conn.commit()
    print(f"已添加待办：{title}")
    cursor.close()
    conn.close()

def list_todos(user_id):
    """查看所有待办"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id,title,priority,due_time,user_id FROM todos WHERE user_id=%s ORDER BY is_done ASC,due_time ASC",
        (user_id,)
    )
    for row in cursor:
        status = "[ok]" if row[4] else "[error]"
        due = row[3] if row[3] else "无截至"
        print(f"{status} [{row[2]}] {row[0]}.{row[1]} | {due}")
    cursor.close()
    conn.close()

def mark_done(todo_id):
    """标记完成"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE todos SET is_done=1 WHERE id=%s", (todo_id,))
    conn.commit()
    print(f"待办 {todo_id} 已完成")
    cursor.close()
    conn.close()

def delete_todo(todo_id):
    """删除待办"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id=%s", (todo_id,))
    conn.commit()
    print(f"待办 {todo_id} 已删除")
    cursor.close()
    conn.close()