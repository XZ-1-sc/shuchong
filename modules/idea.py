from db.connection import get_connection


def add_idea(user_id, content):
    """速记一条灵感"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ideas (user_id, content) VALUES (%s, %s)",
        (user_id, content)
    )
    conn.commit()
    print(f"灵感已捕获：{content[:30]}...")
    cursor.close()
    conn.close()


def list_ideas(user_id):
    """灵感卡片墙"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, content, created_at FROM ideas WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    if not rows:
        print("暂无灵感，快去捕捉吧")
    for row in rows:
        print(f"{row[0]}. {row[1]}\n   🕐 {row[2]}\n")
    cursor.close()
    conn.close()


def delete_idea(idea_id):
    """删除灵感"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ideas WHERE id = %s", (idea_id,))
    conn.commit()
    print(f"🗑灵感 {idea_id} 已删除")
    cursor.close()
    conn.close()