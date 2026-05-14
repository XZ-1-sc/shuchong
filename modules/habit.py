from datetime import date
from db.connection import get_connection

def add_habit(user_id,name,frequency="每日",target_days=7):
    """创建新习惯"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO habits(user_id,name,frequency,target_days) VALUES(%s,%s,%s,%s)",
        (user_id, name, frequency, target_days)
    )
    conn.commit()
    print(f"习惯「{name}」已创建")
    cursor.close()
    conn.close()

def list_habits(user_id):
    """查看所有习惯"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, frequency, target_days FROM habits WHERE user_id=%s",
        (user_id,)
    )
    for row in cursor:
        print(f"[{row[2]}] {row[0]}. {row[1]} | 目标: {row[3]}天")
    cursor.close()
    conn.close()

def check_in(habit_id):
    """今日打卡"""
    conn = get_connection()
    cursor = conn.cursor()
    today = date.today()
    try:
        cursor.execute(
            "INSERT INTO habit_logs (habit_id,check_date) VALUES(%s,%s)",
            (habit_id, today)
        )
        conn.commit()
        print(f"习惯 {habit_id} 打卡成功 ({today})")
    except:
        print("⚠今天已经打过卡了")
    cursor.close()
    conn.close()

def get_streak(habit_id):
    """查看连续打卡天数"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT check_date FROM habit_logs WHERE habit_id=%s ORDER BY check_date DESC",
        (habit_id,)
    )
    dates = [row[0] for row in cursor]
    cursor.close()
    conn.close()

    if not dates:
        print("连续打卡: 0 天")
        return
    streak = 1
    for i in range(len(dates) - 1):
        if (dates[i] - dates[i+1]).days == 1:
            streak += 1
        else:
            break
    print(f"连续打卡: {streak} 天")