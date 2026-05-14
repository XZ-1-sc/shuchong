from flask import Flask, render_template, request, jsonify, session
from modules.user import register, login, hash_password
from modules.todo import add_todo, list_todos, mark_done, delete_todo
from modules.habit import add_habit, list_habits, check_in, get_streak
from modules.finance import add_record, list_records, monthly_summary
from modules.reminder import add_reminder, list_reminders
from modules.note import add_note, list_notes, view_note, search_notes
from modules.writing import create_work, list_works, list_chapters, write_chapter, add_chapter, read_chapter, today_progress
from modules.idea import add_idea, list_ideas
from modules.mood import record_mood, weekly_mood
from modules.assistant import chat, parse_action, execute_action
from db.connection import get_connection
from datetime import date
import os
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = "shuchong_secret_key_2026"


# ========== 页面路由 ==========

@app.route("/")
def index():
    if "user_id" in session:
        return render_template("index.html")
    return render_template("login.html")


@app.route("/login.html")
def login_page():
    return render_template("login.html")


# ========== API 路由 ==========

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json()
    uid = login(data["username"], data["password"])
    if uid:
        session["user_id"] = uid
        session["username"] = data["username"]
        return jsonify({"success": True, "user_id": uid})
    return jsonify({"success": False, "message": "用户名或密码错误"})


@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json()
    ok = register(data["username"], data["password"])
    return jsonify({"success": ok})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"success": True})


@app.route("/api/user")
def api_user():
    if "user_id" in session:
        return jsonify({"logged_in": True, "username": session["username"]})
    return jsonify({"logged_in": False})


# ========== 待办 API ==========
@app.route("/api/todo", methods=["GET", "POST"])
def api_todo():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (user_id, title, priority, due_time) VALUES (%s, %s, %s, %s)",
            (uid, data["title"], data.get("priority", "中"), data.get("due_time"))
        )
        conn.commit()
        todo_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "todo_id": todo_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, priority, due_time, is_done FROM todos WHERE user_id = %s ORDER BY is_done, due_time", (uid,))
        todos = [{"id": r[0], "title": r[1], "priority": r[2], "due_time": str(r[3]) if r[3] else "", "is_done": r[4]} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(todos)


@app.route("/api/todo/<int:todo_id>", methods=["PUT", "DELETE"])
def api_todo_item(todo_id):
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "PUT":
        mark_done(todo_id)
        return jsonify({"success": True})
    else:
        delete_todo(todo_id)
        return jsonify({"success": True})


# ========== 记账 API ==========
@app.route("/api/finance", methods=["GET", "POST"])
def api_finance():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, category, note, trans_date) VALUES (%s, %s, %s, %s, %s, CURDATE())",
            (uid, data["type"], data["amount"], data.get("category", "其他"), data.get("note"))
        )
        conn.commit()
        fin_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "fin_id": fin_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, type, amount, category, note, trans_date FROM transactions WHERE user_id = %s ORDER BY trans_date DESC LIMIT 20", (uid,))
        records = [{"id": r[0], "type": r[1], "amount": float(r[2]), "category": r[3], "note": r[4], "date": str(r[5])} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(records)


@app.route("/api/finance/summary")
def api_finance_summary():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    today = date.today()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE user_id = %s AND type = '收入' AND YEAR(trans_date) = %s AND MONTH(trans_date) = %s", (uid, today.year, today.month))
    income = cursor.fetchone()[0] or 0
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE user_id = %s AND type = '支出' AND YEAR(trans_date) = %s AND MONTH(trans_date) = %s", (uid, today.year, today.month))
    expense = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return jsonify({"income": float(income), "expense": float(expense)})


# ========== 习惯 API ==========
@app.route("/api/habit", methods=["GET", "POST"])
def api_habit():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO habits (user_id, name, frequency) VALUES (%s, %s, %s)",
            (uid, data["name"], data.get("frequency", "每日"))
        )
        conn.commit()
        habit_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "habit_id": habit_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, frequency, target_days FROM habits WHERE user_id = %s", (uid,))
        habits = [{"id": r[0], "name": r[1], "frequency": r[2], "target_days": r[3]} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(habits)


@app.route("/api/habit/<int:habit_id>/checkin", methods=["POST"])
def api_habit_checkin(habit_id):
    check_in(habit_id)
    return jsonify({"success": True})


# ========== 笔记 API ==========
@app.route("/api/note", methods=["GET", "POST"])
def api_note():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notes (user_id, title, content, tag) VALUES (%s, %s, %s, %s)",
            (uid, data["title"], data["content"], data.get("tag", "未分类"))
        )
        conn.commit()
        note_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "note_id": note_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, tag, created_at FROM notes WHERE user_id = %s ORDER BY updated_at DESC", (uid,))
        notes = [{"id": r[0], "title": r[1], "tag": r[2], "created_at": str(r[3])} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(notes)


@app.route("/api/note/<int:note_id>")
def api_note_detail(note_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT title, content, tag, created_at FROM notes WHERE id = %s", (note_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row:
        return jsonify({"title": row[0], "content": row[1], "tag": row[2], "created_at": str(row[3])})
    return jsonify({"error": "不存在"}), 404


# ========== 心情 API ==========
@app.route("/api/mood", methods=["GET", "POST"])
def api_mood():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        today = date.today()
        cursor.execute("SELECT id FROM moods WHERE user_id = %s AND record_date = %s", (uid, today))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({"success": False, "message": "今天已记录"})
        cursor.execute(
            "INSERT INTO moods (user_id, mood, note, record_date) VALUES (%s, %s, %s, %s)",
            (uid, data["mood"], data.get("note", ""), today)
        )
        conn.commit()
        mood_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "mood_id": mood_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, mood, record_date FROM moods WHERE user_id = %s AND record_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) ORDER BY record_date", (uid,))
        moods = [{"id": r[0], "mood": r[1], "date": str(r[2])} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(moods)


# ========== 灵感 API ==========
@app.route("/api/idea", methods=["GET", "POST"])
def api_idea():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO ideas (user_id, content) VALUES (%s, %s)",
            (uid, data["content"])
        )
        conn.commit()
        idea_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "idea_id": idea_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, content, created_at FROM ideas WHERE user_id = %s ORDER BY created_at DESC", (uid,))
        ideas = [{"id": r[0], "content": r[1], "created_at": str(r[2])} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(ideas)


# ========== 纪念日 API ==========
@app.route("/api/reminder", methods=["GET", "POST"])
def api_reminder():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (user_id, title, event_date) VALUES (%s, %s, %s)",
            (uid, data["title"], data["event_date"])
        )
        conn.commit()
        rem_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"success": True, "rem_id": rem_id})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, event_date FROM reminders WHERE user_id = %s ORDER BY event_date", (uid,))
        today = date.today()
        reminders = []
        for r in cursor:
            days_left = (r[2] - today).days
            reminders.append({"id": r[0], "title": r[1], "event_date": str(r[2]), "days_left": days_left})
        cursor.close()
        conn.close()
        return jsonify(reminders)


# ========== 写作 API ==========
@app.route("/api/work", methods=["GET", "POST"])
def api_work():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = request.get_json()
        wid = create_work(uid, data["title"], data.get("goal_words", 500))
        return jsonify({"success": True, "work_id": wid})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, word_count, goal_words FROM works WHERE user_id = %s ORDER BY updated_at DESC", (uid,))
        works = [{"id": r[0], "title": r[1], "word_count": r[2], "goal_words": r[3]} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(works)


@app.route("/api/work/<int:work_id>/chapter", methods=["GET", "POST"])
def api_chapter(work_id):
    if request.method == "POST":
        data = request.get_json()
        add_chapter(work_id, data["title"])
        return jsonify({"success": True})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, CHAR_LENGTH(content), sort_order FROM chapters WHERE work_id = %s ORDER BY sort_order", (work_id,))
        chapters = [{"id": r[0], "title": r[1], "word_count": r[2] or 0, "sort_order": r[3]} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(chapters)


@app.route("/api/chapter/<int:chapter_id>", methods=["GET", "PUT"])
def api_chapter_item(chapter_id):
    if request.method == "PUT":
        data = request.get_json()
        write_chapter(chapter_id, data["content"])
        return jsonify({"success": True})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title, content, CHAR_LENGTH(content) FROM chapters WHERE id = %s", (chapter_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify({"title": row[0], "content": row[1], "word_count": row[2] or 0})


# ========== 智能助手 API ==========
@app.route("/api/assistant", methods=["POST"])
def api_assistant():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    data = request.get_json()
    reply = chat(data["message"])
    action = parse_action(reply)
    display = reply
    if action:
        display = reply[:reply.rfind('{"action"')].strip()
        execute_action(uid, action)
    return jsonify({"reply": display, "action": action is not None})

# ========== 图片上传 API ==========
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route("/api/image/upload", methods=["POST"])
def api_image_upload():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401

    module = request.form.get("module")
    record_id = request.form.get("record_id")
    file = request.files.get("file")

    if not file or not module or not record_id:
        return jsonify({"error": "参数不全"}), 400

    filename = secure_filename(file.filename)
    # 用 user_id 分文件夹
    user_dir = os.path.join(UPLOAD_FOLDER, str(uid))
    if not os.path.exists(user_dir):
        os.makedirs(user_dir)
    filepath = os.path.join(user_dir, filename)
    file.save(filepath)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO images (user_id, module, record_id, filename, filepath) VALUES (%s, %s, %s, %s, %s)",
        (uid, module, int(record_id), filename, filepath)
    )
    conn.commit()
    img_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({"success": True, "id": img_id, "url": f"/api/image/{img_id}"})


@app.route("/api/image/<int:img_id>")
def api_image_view(img_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT filepath FROM images WHERE id = %s", (img_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row:
        from flask import send_file
        return send_file(row[0])
    return jsonify({"error": "不存在"}), 404


@app.route("/api/image/list")
def api_image_list():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    module = request.args.get("module")
    record_id = request.args.get("record_id")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, filename, filepath FROM images WHERE user_id = %s AND module = %s AND record_id = %s",
        (uid, module, int(record_id))
    )
    images = [{"id": r[0], "filename": r[1], "url": f"/api/image/{r[0]}"} for r in cursor]
    cursor.close()
    conn.close()
    return jsonify(images)

if __name__ == "__main__":
    app.run(debug=False, port=5000)