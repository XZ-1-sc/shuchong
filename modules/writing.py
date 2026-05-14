from db.connection import get_connection


# ========== 作品管理 ==========

def create_work(user_id, title, goal_words=500):
    """创建新作品"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO works (user_id, title, goal_words) VALUES (%s, %s, %s)",
        (user_id, title, goal_words)
    )
    conn.commit()
    work_id = cursor.lastrowid
    # 默认创建第一章
    cursor.execute(
        "INSERT INTO chapters (work_id, title, sort_order) VALUES (%s, '第一章', 1)",
        (work_id,)
    )
    conn.commit()
    print(f"作品「{title}」已创建，第一章已生成")
    cursor.close()
    conn.close()
    return work_id


def list_works(user_id):
    """查看所有作品"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, word_count, goal_words, updated_at FROM works WHERE user_id = %s ORDER BY updated_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    if not rows:
        print("暂无作品")
    for row in rows:
        progress = f"{row[2]}/{row[3]}字"
        print(f"{row[0]}. {row[1]} | {progress} | {row[4]}")
    cursor.close()
    conn.close()


def delete_work(work_id):
    """删除作品（级联删除所有章节）"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM works WHERE id = %s", (work_id,))
    conn.commit()
    print(f"作品 {work_id} 已删除")
    cursor.close()
    conn.close()


# ========== 章节管理 ==========

def list_chapters(work_id):
    """查看作品所有章节"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, CHAR_LENGTH(content) as words, sort_order FROM chapters WHERE work_id = %s ORDER BY sort_order ASC",
        (work_id,)
    )
    for row in cursor:
        print(f"第{row[3]}章 {row[1]} | {row[2]}字")
    cursor.close()
    conn.close()


def write_chapter(chapter_id, content):
    """写入/更新章节内容"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE chapters SET content = %s WHERE id = %s",
        (content, chapter_id)
    )
    conn.commit()

    # 统计字数并更新作品总字数
    cursor.execute("SELECT CHAR_LENGTH(content), work_id FROM chapters WHERE id = %s", (chapter_id,))
    row = cursor.fetchone()
    word_count = row[0] or 0
    work_id = row[1]

    cursor.execute("UPDATE works SET word_count = (SELECT SUM(CHAR_LENGTH(content)) FROM chapters WHERE work_id = %s) WHERE id = %s", (work_id, work_id))
    conn.commit()

    print(f"第{chapter_id}章已保存 | 本章字数: {word_count}")
    cursor.close()
    conn.close()


def add_chapter(work_id, title, sort_order=None):
    """新增章节"""
    conn = get_connection()
    cursor = conn.cursor()
    if sort_order is None:
        cursor.execute("SELECT MAX(sort_order) FROM chapters WHERE work_id = %s", (work_id,))
        max_order = cursor.fetchone()[0] or 0
        sort_order = max_order + 1
    cursor.execute(
        "INSERT INTO chapters (work_id, title, sort_order) VALUES (%s, %s, %s)",
        (work_id, title, sort_order)
    )
    conn.commit()
    print(f"新章节「{title}」已添加")
    cursor.close()
    conn.close()


def read_chapter(chapter_id):
    """读取章节内容"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, content, CHAR_LENGTH(content) FROM chapters WHERE id = %s",
        (chapter_id,)
    )
    row = cursor.fetchone()
    if row:
        print(f"{row[0]} ({row[2]}字)\n{'─'*30}\n{row[1]}")
    else:
        print("章节不存在")
    cursor.close()
    conn.close()


def today_progress(user_id):
    """查看今日写作进度"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, word_count, goal_words FROM works WHERE user_id = %s",
        (user_id,)
    )
    print("今日写作进度：")
    for row in cursor:
        pct = min(row[1] / row[2] * 100, 100) if row[2] > 0 else 0
        bar = "█" * int(pct // 10) + "░" * (10 - int(pct // 10))
        print(f"  {row[0]}: {bar} {row[1]}/{row[2]}字 ({pct:.0f}%)")
    cursor.close()
    conn.close()