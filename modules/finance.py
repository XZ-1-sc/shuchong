from db.connection import get_connection

def add_record(user_id,trans_type,amount,category="其它",note=None,trans_date=None):
    """新增收支记录"""
    from datetime import date
    if trans_date is None:
        trans_date = date.today()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (user_id,type,amount,category,note,trans_date) VALUES (%s,%s,%s,%s,%s,%s)",
        (user_id,trans_type,amount,category,note,trans_date)
    )
    conn.commit()
    print(f"已记录：{trans_type} ¥{amount} [{category}]")
    cursor.close()
    conn.close()

def list_records(user_id,limit=20):
    """查看最近记录"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, type, amount, category, note, trans_date FROM transactions WHERE user_id = %s ORDER BY trans_date DESC, id DESC LIMIT %s",
        (user_id,limit)
    )
    for row in cursor:
        symbol = "+" if row[1] == "收入" else "-"
        print(f"{symbol}¥{row[2]:.2f} [{row[3]}] {row[4] or ''} | {row[5]}")
    cursor.close()
    conn.close()

def monthly_summary(user_id, year, month):
    """月度统计"""
    conn = get_connection()
    cursor = conn.cursor()

    # 总收入
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = %s AND type = '收入' AND YEAR(trans_date) = %s AND MONTH(trans_date) = %s",
        (user_id, year, month)
    )
    income = cursor.fetchone()[0] or 0

    # 总支出
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = %s AND type = '支出' AND YEAR(trans_date) = %s AND MONTH(trans_date) = %s",
        (user_id, year, month)
    )
    expense = cursor.fetchone()[0] or 0

    print(f"{year}年{month}月统计")
    print(f"收入: +¥{income:.2f}")
    print(f"支出: -¥{expense:.2f}")
    print(f"结余: ¥{income - expense:.2f}")

    # 分类支出排行
    print("\n支出分类排行：")
    cursor.execute(
        "SELECT category, SUM(amount) FROM transactions WHERE user_id = %s AND type = '支出' AND YEAR(trans_date) = %s AND MONTH(trans_date) = %s GROUP BY category ORDER BY SUM(amount) DESC",
        (user_id, year, month)
    )
    for row in cursor:
        print(f"  {row[0]}: ¥{row[1]:.2f}")

    cursor.close()
    conn.close()