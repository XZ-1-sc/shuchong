from datetime import date
from db.connection import get_connection


def record_mood(user_id, mood, note=""):
    """记录今日心情"""
    conn = get_connection()
    cursor = conn.cursor()
    today = date.today()
    # 检查今天是否已记录
    cursor.execute(
        "SELECT id FROM moods WHERE user_id = %s AND record_date = %s",
        (user_id, today)
    )
    if cursor.fetchone():
        print("⚠今天已经记录过心情了")
        cursor.close()
        conn.close()
        return

    cursor.execute(
        "INSERT INTO moods (user_id, mood, note, record_date) VALUES (%s, %s, %s, %s)",
        (user_id, mood, note, today)
    )
    conn.commit()
    print(f"今日心情「{mood}」已记录")
    cursor.close()
    conn.close()


def weekly_mood(user_id):
    """查看本周心情轨迹"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT mood, record_date, note FROM moods WHERE user_id = %s AND record_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) ORDER BY record_date ASC",
        (user_id,)
    )
    rows = cursor.fetchall()
    if not rows:
        print("最近一周还没有心情记录")
    else:
        print("本周情绪轨迹：")
        for row in rows:
            print(f"  {row[1]} | {row[0]} {f'— {row[2]}' if row[2] else ''}")
    cursor.close()
    conn.close()