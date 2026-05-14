import hashlib
from db.connection import get_connection

def hash_password(password):
    """对密码进行SHA256哈希"""
    return hashlib.sha256(password.encode()).hexdigest()

def register(username, password):
    """注册新用户"""
    conn = get_connection()
    cursor = conn.cursor()

    #检查用户名是否已存在
    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
    if cursor.fetchone():
        print("用户名已存在")
        cursor.close()
        conn.close()
        return False

    #插入新用户
    hashed = hash_password(password)
    cursor.execute(
        "INSERT INTO users (username, password) VALUES (%s, %s)",
        (username, hashed)
    )

    conn.commit()
    print("注册成功")
    cursor.close()
    conn.close()
    return True

def login(username, password):
    """登录验证"""
    conn = get_connection()
    cursor = conn.cursor()

    #第一步，根据用户名查找
    cursor.execute("SELECT id , password FROM users WHERE username = %s", (username,))
    row = cursor.fetchone()

    #第二步：用户不存在
    if row is None:
        print("用户不存在")
        cursor.close()
        conn.close()
        return None

    #第三步：比对密码哈希
    user_id = row[0]
    stored_hash = row[1]
    input_hash = hash_password(password)

    if input_hash == stored_hash:
        print("登录成功")
        cursor.close()
        conn.close()
        return user_id
    else:
        print("密码错误")
        cursor.close()
        conn.close()
        return None