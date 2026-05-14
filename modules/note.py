from db.connection import get_connection

def add_note(user_id,title,content,tag = "未分类"):
    """新增笔记"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notes (user_id, title, content, tag) VALUES (%s, %s, %s, %s)",
        (user_id, title, content, tag)
    )
    conn.commit()
    print(f"笔记「{title}」已保存")
    cursor.close()
    conn.close()

def list_notes(user_id,tag=None):
    """查看笔记列表（可按标签筛选）"""
    conn = get_connection()
    cursor = conn.cursor()
    if tag:
        cursor.execute(
            "SELECT id,title,tag,created_at FROM notes WHERE user_id=%s AND tag=%s ORDER BY updated_at DESC",
            (user_id, tag)
        )
    else:
        cursor.execute(
            "SELECT id, title, tag,created_at FROM notes WHERE user_id=%s ORDER BY updated_at DESC",
            (user_id,)
        )
    for row in cursor:
        print(f"{row[0]}. {row[1]} | {row[2]} | {row[3]}")
    cursor.close()
    conn.close()

def view_note(note_id):
    """查看笔记详情"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, content, tag, created_at FROM notes WHERE id = %s",
        (note_id,)
    )
    row = cursor.fetchone()
    if row:
        print(f"{row[0]}\n {row[2]}\n{row[3]}\n{'─'*30}\n{row[1]}")
    else:
        print("笔记不存在")
    cursor.close()
    conn.close()

def search_notes(user_id,keyword):
    """按关键词搜索笔记"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, tag FROM notes WHERE user_id=%s AND (title LIKE %s OR content LIKE %s) ORDER BY updated_at DESC",
        (user_id, f"%{keyword}%", f"%{keyword}%")
    )
    rows = cursor.fetchall()
    if rows:
        print(f"搜索「{keyword}」找到 {len(rows)} 条：")
        for row in rows:
            print(f"{row[0]}. {row[1]} | {row[2]}")
    else:
        print(f"未找到包含「{keyword}」的笔记")
    cursor.close()
    conn.close()