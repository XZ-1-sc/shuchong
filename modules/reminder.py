from datetime import date
from db.connection import get_connection

def add_reminder(user_id,title,event_date,remind_before=0):
    """添加纪念日"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO reminders (user_id, title, event_date, remind_before) VALUES (%s, %s, %s, %s)",
        (user_id,title,event_date,remind_before)
    )
    conn.commit()
    print(f"纪念日「{title}」已添加")
    cursor.close()
    conn.close()

def list_reminders(user_id):
    """查看所有纪念日（含倒计时）"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, event_date FROM reminders WHERE user_id = %s ORDER BY event_date ASC",
        (user_id,)
    )
    today = date.today()
    rows = cursor.fetchall()
    if not rows:
        print("暂无纪念日")
    for row in rows:
        days_left = (row[2] - today).days
        if days_left > 0:
            status = f"倒计时 {days_left} 天"
        elif days_left == 0:
            status = "就是今天！"
        else:
            status = f"已过 {abs(days_left)} 天"
        print(f"{row[0]}. {row[1]} | {row[2]} | {status}")
    cursor.close()
    conn.close()

def check_today_reminders(user_id):
    """检查今天是否有纪念日"""
    conn = get_connection()
    cursor = conn.cursor()
    today = date.today()
    cursor.execute(
        "SELECT title,remind_before FROM reminders WHERE user_id=%s AND MONTH(event_date) = %s AND DAY(event_date) = %s",
        (user_id, today.month, today.day)
    )
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"今天是「{row[0]}」！")
    else:
        print("今天没有纪念日")
    cursor.close()
    conn.close()