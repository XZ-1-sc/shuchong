from flask import Flask, render_template, request, jsonify, send_file, session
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
from pathlib import Path
from uuid import uuid4
import os
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("SHUCHONG_SECRET_KEY") or os.urandom(32),
    MAX_CONTENT_LENGTH=8 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    TEMPLATES_AUTO_RELOAD=True,
)
app.jinja_env.auto_reload = True

UPLOAD_ROOT = (Path(app.root_path) / "uploads").resolve()
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
IMAGE_MODULES = {
    "todo": "todos",
    "finance": "transactions",
    "habit": "habits",
    "note": "notes",
    "idea": "ideas",
    "mood": "moods",
    "reminder": "reminders",
}


def current_user_id():
    """Return the active user id, or None for an anonymous request."""
    return session.get("user_id")


def json_error(message, status=400):
    return jsonify({"error": message}), status


def get_json_body():
    return request.get_json(silent=True) or {}


def is_owned_record(cursor, user_id, module, record_id):
    """Validate image targets and nested writing resources against the logged-in user."""
    if module == "writing":
        cursor.execute(
            """
            SELECT 1
            FROM chapters AS c
            INNER JOIN works AS w ON w.id = c.work_id
            WHERE c.id = %s AND w.user_id = %s
            """,
            (record_id, user_id),
        )
    else:
        table = IMAGE_MODULES.get(module)
        if not table:
            return False
        cursor.execute(
            f"SELECT 1 FROM {table} WHERE id = %s AND user_id = %s",
            (record_id, user_id),
        )
    return cursor.fetchone() is not None


def remove_record_images(cursor, user_id, module, record_id):
    """Remove database image rows and their files for one owned record."""
    cursor.execute(
        "SELECT filepath FROM images WHERE user_id = %s AND module = %s AND record_id = %s",
        (user_id, module, record_id),
    )
    paths = [row[0] for row in cursor.fetchall()]
    cursor.execute(
        "DELETE FROM images WHERE user_id = %s AND module = %s AND record_id = %s",
        (user_id, module, record_id),
    )
    for saved_path in paths:
        path = Path(saved_path)
        if not path.is_absolute():
            path = Path(app.root_path) / path
        try:
            resolved = path.resolve()
            resolved.relative_to(UPLOAD_ROOT)
            if resolved.exists():
                resolved.unlink()
        except (OSError, ValueError):
            continue


def delete_owned_record(table, user_id, record_id, image_module, before_delete=None):
    """Delete an owned record and its uploaded images in one transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT id FROM {table} WHERE id = %s AND user_id = %s", (record_id, user_id))
        if cursor.fetchone() is None:
            conn.rollback()
            return False
        if before_delete:
            before_delete(cursor, record_id)
        remove_record_images(cursor, user_id, image_module, record_id)
        cursor.execute(f"DELETE FROM {table} WHERE id = %s AND user_id = %s", (record_id, user_id))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(_error):
    return json_error("图片不能超过 8MB", 413)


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
    data = get_json_body()
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if not username or not password:
        return json_error("请输入用户名和密码")
    uid = login(username, password)
    if uid:
        session["user_id"] = uid
        session["username"] = username
        return jsonify({"success": True, "user_id": uid})
    return jsonify({"success": False, "message": "用户名或密码错误"})


@app.route("/api/register", methods=["POST"])
def api_register():
    data = get_json_body()
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if not username or not password:
        return json_error("请输入用户名和密码")
    ok = register(username, password)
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
        data = get_json_body()
        title = str(data.get("title", "")).strip()
        priority = data.get("priority", "中")
        if not title:
            return json_error("待办标题不能为空")
        if priority not in {"高", "中", "低"}:
            return json_error("优先级无效")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (user_id, title, priority, due_time) VALUES (%s, %s, %s, %s)",
            (uid, title[:200], priority, data.get("due_time") or None)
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
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE todos SET is_done = 1 WHERE id = %s AND user_id = %s", (todo_id, uid))
        changed = cursor.rowcount
        conn.commit()
        cursor.close()
        conn.close()
        if not changed:
            return json_error("待办不存在或无权操作", 404)
        return jsonify({"success": True})
    else:
        if not delete_owned_record("todos", uid, todo_id, "todo"):
            return json_error("待办不存在或无权操作", 404)
        return jsonify({"success": True})


# ========== 记账 API ==========
@app.route("/api/finance", methods=["GET", "POST"])
def api_finance():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        record_type = data.get("type")
        if record_type not in {"收入", "支出"}:
            return json_error("记账类型无效")
        try:
            amount = float(data.get("amount"))
        except (TypeError, ValueError):
            return json_error("请输入有效金额")
        if amount <= 0:
            return json_error("金额必须大于 0")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, category, note, trans_date) VALUES (%s, %s, %s, %s, %s, CURDATE())",
            (uid, record_type, amount, str(data.get("category") or "其他")[:50], str(data.get("note") or "")[:200] or None)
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

# ========== 记账删除 ==========
@app.route("/api/finance/<int:fin_id>", methods=["DELETE"])
def api_finance_delete(fin_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record("transactions", uid, fin_id, "finance"):
        return json_error("记录不存在或无权操作", 404)
    return jsonify({"success": True})



# ========== 习惯 API ==========
@app.route("/api/habit", methods=["GET", "POST"])
def api_habit():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        name = str(data.get("name", "")).strip()
        frequency = data.get("frequency", "每日")
        if not name:
            return json_error("习惯名称不能为空")
        if frequency not in {"每日", "每周"}:
            return json_error("习惯频率无效")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO habits (user_id, name, frequency) VALUES (%s, %s, %s)",
            (uid, name[:100], frequency)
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
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM habits WHERE id = %s AND user_id = %s", (habit_id, uid))
        if cursor.fetchone() is None:
            return json_error("习惯不存在或无权操作", 404)
        cursor.execute("INSERT IGNORE INTO habit_logs (habit_id, check_date) VALUES (%s, CURDATE())", (habit_id,))
        already_checked = cursor.rowcount == 0
        conn.commit()
        return jsonify({"success": True, "already_checked": already_checked})
    finally:
        cursor.close()
        conn.close()

# ========== 习惯删除 ==========
@app.route("/api/habit/<int:habit_id>", methods=["DELETE"])
def api_habit_delete(habit_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record(
        "habits",
        uid,
        habit_id,
        "habit",
        before_delete=lambda cursor, record_id: cursor.execute("DELETE FROM habit_logs WHERE habit_id = %s", (record_id,)),
    ):
        return json_error("习惯不存在或无权操作", 404)
    return jsonify({"success": True})


# ========== 笔记 API ==========
@app.route("/api/note", methods=["GET", "POST"])
def api_note():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        title = str(data.get("title", "")).strip() or "未命名笔记"
        content = str(data.get("content", "")).strip()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notes (user_id, title, content, tag) VALUES (%s, %s, %s, %s)",
            (uid, title[:200], content, str(data.get("tag") or "未分类")[:50])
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
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT title, content, tag, created_at FROM notes WHERE id = %s AND user_id = %s", (note_id, uid))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row:
        return jsonify({"title": row[0], "content": row[1], "tag": row[2], "created_at": str(row[3])})
    return jsonify({"error": "不存在"}), 404

# ========== 笔记删除 ==========
@app.route("/api/note/<int:note_id>", methods=["DELETE"])
def api_note_delete(note_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record("notes", uid, note_id, "note"):
        return json_error("笔记不存在或无权操作", 404)
    return jsonify({"success": True})


# ========== 心情 API ==========
@app.route("/api/mood", methods=["GET", "POST"])
def api_mood():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        mood = str(data.get("mood", "")).strip()
        if not mood:
            return json_error("请选择今天的心情")
        conn = get_connection()
        cursor = conn.cursor()
        today = date.today()
        cursor.execute("SELECT id FROM moods WHERE user_id = %s AND record_date = %s", (uid, today))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return json_error("今天已经记录过心情了", 409)
        cursor.execute(
            "INSERT INTO moods (user_id, mood, note, record_date) VALUES (%s, %s, %s, %s)",
            (uid, mood[:20], str(data.get("note") or "")[:200], today)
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


# ========== 心情删除 ==========
@app.route("/api/mood/<int:mood_id>", methods=["DELETE"])
def api_mood_delete(mood_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record("moods", uid, mood_id, "mood"):
        return json_error("心情记录不存在或无权操作", 404)
    return jsonify({"success": True})


# ========== 灵感 API ==========
@app.route("/api/idea", methods=["GET", "POST"])
def api_idea():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        content = str(data.get("content", "")).strip()
        if not content:
            return json_error("灵感内容不能为空")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO ideas (user_id, content) VALUES (%s, %s)",
            (uid, content[:500])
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


# ========== 灵感删除 ==========
@app.route("/api/idea/<int:idea_id>", methods=["DELETE"])
def api_idea_delete(idea_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record("ideas", uid, idea_id, "idea"):
        return json_error("灵感不存在或无权操作", 404)
    return jsonify({"success": True})


# ========== 纪念日 API ==========
@app.route("/api/reminder", methods=["GET", "POST"])
def api_reminder():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        title = str(data.get("title", "")).strip()
        event_date = data.get("event_date")
        if not title or not event_date:
            return json_error("请填写纪念日名称和日期")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (user_id, title, event_date) VALUES (%s, %s, %s)",
            (uid, title[:100], event_date)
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


# ========== 纪念日删除 ==========
@app.route("/api/reminder/<int:rem_id>", methods=["DELETE"])
def api_reminder_delete(rem_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    if not delete_owned_record("reminders", uid, rem_id, "reminder"):
        return json_error("纪念日不存在或无权操作", 404)
    return jsonify({"success": True})


# ========== 写作 API ==========
@app.route("/api/work", methods=["GET", "POST"])
def api_work():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    if request.method == "POST":
        data = get_json_body()
        title = str(data.get("title", "")).strip()
        if not title:
            return json_error("作品名称不能为空")
        try:
            goal_words = max(1, min(int(data.get("goal_words", 500)), 1000000))
        except (TypeError, ValueError):
            return json_error("目标字数无效")
        wid = create_work(uid, title[:200], goal_words)
        return jsonify({"success": True, "work_id": wid})
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, word_count, goal_words FROM works WHERE user_id = %s ORDER BY updated_at DESC", (uid,))
        works = [{"id": r[0], "title": r[1], "word_count": r[2], "goal_words": r[3]} for r in cursor]
        cursor.close()
        conn.close()
        return jsonify(works)


# ========== 写作删除作品 ==========
@app.route("/api/work/<int:work_id>", methods=["DELETE"])
def api_work_delete(work_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM works WHERE id = %s AND user_id = %s", (work_id, uid))
        if cursor.fetchone() is None:
            return json_error("作品不存在或无权操作", 404)
        cursor.execute("SELECT id FROM chapters WHERE work_id = %s", (work_id,))
        for (chapter_id,) in cursor.fetchall():
            remove_record_images(cursor, uid, "writing", chapter_id)
        cursor.execute("DELETE FROM works WHERE id = %s AND user_id = %s", (work_id, uid))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    return jsonify({"success": True})


@app.route("/api/work/<int:work_id>/chapter", methods=["GET", "POST"])
def api_chapter(work_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM works WHERE id = %s AND user_id = %s", (work_id, uid))
    owned = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    if not owned:
        return json_error("作品不存在或无权操作", 404)
    if request.method == "POST":
        data = get_json_body()
        title = str(data.get("title", "")).strip()
        if not title:
            return json_error("章节标题不能为空")
        add_chapter(work_id, title[:200])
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
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT c.title, c.content, CHAR_LENGTH(c.content)
        FROM chapters AS c
        INNER JOIN works AS w ON w.id = c.work_id
        WHERE c.id = %s AND w.user_id = %s
        """,
        (chapter_id, uid),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        return json_error("章节不存在或无权操作", 404)
    if request.method == "PUT":
        data = get_json_body()
        write_chapter(chapter_id, str(data.get("content", "")))
        return jsonify({"success": True})
    else:
        return jsonify({"title": row[0], "content": row[1], "word_count": row[2] or 0})


# ========== 智能助手 API ==========
@app.route("/api/assistant", methods=["POST"])
def api_assistant():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "未登录"}), 401
    data = get_json_body()
    message = str(data.get("message", "")).strip()
    if not message:
        return json_error("请输入想交给助手的内容")
    reply = chat(message)
    action = parse_action(reply)
    display = reply
    if action:
        display = reply[:reply.rfind('{"action"')].strip()
        execute_action(uid, action)
    return jsonify({"reply": display, "action": action is not None})

# ========== 图片上传 API ==========
@app.route("/api/image/upload", methods=["POST"])
def api_image_upload():
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)

    module = request.form.get("module", "").strip()
    raw_record_id = request.form.get("record_id")
    upload = request.files.get("file")
    if not upload or not module or not raw_record_id:
        return json_error("图片、所属模块和记录编号均不能为空")
    if module not in {*IMAGE_MODULES, "writing"}:
        return json_error("不支持的图片模块")
    try:
        record_id = int(raw_record_id)
    except (TypeError, ValueError):
        return json_error("记录编号无效")

    original_name = secure_filename(upload.filename or "")
    extension = Path(original_name).suffix.lower()
    if not original_name or extension not in ALLOWED_IMAGE_EXTENSIONS:
        return json_error("仅支持 JPG、PNG、GIF 或 WebP 图片")
    if upload.mimetype and not upload.mimetype.startswith("image/"):
        return json_error("上传文件不是有效图片")

    conn = get_connection()
    cursor = conn.cursor()
    saved_path = None
    try:
        if not is_owned_record(cursor, uid, module, record_id):
            return json_error("记录不存在或无权添加图片", 404)

        target_dir = UPLOAD_ROOT / str(uid) / module
        target_dir.mkdir(parents=True, exist_ok=True)
        stored_name = f"{uuid4().hex}{extension}"
        saved_path = target_dir / stored_name
        upload.save(saved_path)
        relative_path = saved_path.relative_to(Path(app.root_path))

        cursor.execute(
            "INSERT INTO images (user_id, module, record_id, filename, filepath) VALUES (%s, %s, %s, %s, %s)",
            (uid, module, record_id, original_name, str(relative_path)),
        )
        conn.commit()
        img_id = cursor.lastrowid
        return jsonify({"success": True, "id": img_id, "url": f"/api/image/{img_id}"})
    except Exception:
        conn.rollback()
        if saved_path and saved_path.exists():
            saved_path.unlink(missing_ok=True)
        raise
    finally:
        cursor.close()
        conn.close()


@app.route("/api/image/<int:img_id>")
def api_image_view(img_id):
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT filepath FROM images WHERE id = %s AND user_id = %s", (img_id, uid))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        return json_error("图片不存在或无权访问", 404)

    path = Path(row[0])
    if not path.is_absolute():
        path = Path(app.root_path) / path
    try:
        path = path.resolve()
        path.relative_to(UPLOAD_ROOT)
    except ValueError:
        return json_error("图片路径无效", 404)
    if not path.is_file():
        return json_error("图片文件不存在", 404)
    return send_file(path)


@app.route("/api/image/list")
def api_image_list():
    uid = current_user_id()
    if not uid:
        return json_error("未登录", 401)
    module = request.args.get("module", "").strip()
    try:
        record_id = int(request.args.get("record_id", ""))
    except (TypeError, ValueError):
        return json_error("记录编号无效")
    if module not in {*IMAGE_MODULES, "writing"}:
        return json_error("不支持的图片模块")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        if not is_owned_record(cursor, uid, module, record_id):
            return json_error("记录不存在或无权访问", 404)
        cursor.execute(
            "SELECT id, filename FROM images WHERE user_id = %s AND module = %s AND record_id = %s ORDER BY created_at",
            (uid, module, record_id),
        )
        images = [{"id": row[0], "filename": row[1], "url": f"/api/image/{row[0]}"} for row in cursor]
        return jsonify(images)
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    app.run(debug=False, port=5000)
