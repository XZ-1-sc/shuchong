import requests
import json
from config import DEEPSEEK_CONFIG
from datetime import date


def chat(message, history=None):
    """调用 DeepSeek 对话"""
    if history is None:
        history = []

    system_prompt = f"""你是树虫助手，一个人性化的生活助手App内置智能体。你能帮用户操作以下功能：

1. 待办：添加、查看、完成、删除
2. 习惯：创建、打卡
3. 记账：记录收支、月度统计
4. 纪念日：添加、查看
5. 笔记：写笔记、搜索
6. 写作：创建作品、写入章节
7. 灵感：速记灵感
8. 心情：记录心情

今天是 {date.today()}。

当用户请你执行操作时，你必须在回复的最末尾加上一个JSON标记，格式：
{{"action": "模块_动作", "params": {{"key": "value"}}}}

可用action列表：
- todo_add {{"title": "", "priority": "中", "due_time": "YYYY-MM-DD HH:MM"}}
- todo_list {{}}
- todo_done {{"todo_id": 数字}}
- habit_add {{"name": "", "frequency": "每日"}}
- habit_checkin {{"habit_id": 数字}}
- finance_add {{"type": "支出", "amount": 数字, "category": "", "note": ""}}
- finance_summary {{"year": 2026, "month": 5}}
- reminder_add {{"title": "", "event_date": "YYYY-MM-DD"}}
- reminder_list {{}}
- note_add {{"title": "", "content": "", "tag": ""}}
- note_search {{"keyword": ""}}
- idea_add {{"content": ""}}
- mood_record {{"mood": "", "note": ""}}
- mood_weekly {{}}

其他无需操作的闲聊，不要加JSON标记。
JSON必须合法，参数根据用户输入填写，缺失的用默认值。"""

    messages = [{"role": "system", "content": system_prompt}]
    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": message})

    try:
        resp = requests.post(
            f"{DEEPSEEK_CONFIG['base_url']}/chat/completions",
            headers={
                "Authorization": f"Bearer {DEEPSEEK_CONFIG['api_key']}",
                "Content-Type": "application/json"
            },
            json={
                "model": DEEPSEEK_CONFIG["model"],
                "messages": messages,
                "temperature": 0.7
            },
            timeout=30
        )
        data = resp.json()
        reply = data["choices"][0]["message"]["content"]
        return reply
    except Exception as e:
        return f"❌ 助手暂不可用：{e}"


def parse_action(reply):
    """从回复中提取action JSON"""
    try:
        # 找最后一个 {...} 块
        start = reply.rfind('{"action"')
        if start == -1:
            return None
        end = reply.find('}', start)
        # 找完整的JSON块
        brace_count = 0
        for i in range(start, len(reply)):
            if reply[i] == '{':
                brace_count += 1
            elif reply[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    end = i
                    break
        json_str = reply[start:end+1]
        return json.loads(json_str)
    except:
        return None


def execute_action(user_id, action):
    """执行模块操作"""
    if action is None:
        return

    act = action["action"]
    params = action.get("params", {})

    if act == "todo_add":
        from modules.todo import add_todo
        add_todo(user_id, params.get("title", ""), params.get("priority", "中"), params.get("due_time"))

    elif act == "todo_list":
        from modules.todo import list_todos
        list_todos(user_id)

    elif act == "todo_done":
        from modules.todo import mark_done
        mark_done(params.get("todo_id", 0))

    elif act == "habit_add":
        from modules.habit import add_habit
        add_habit(user_id, params.get("name", ""), params.get("frequency", "每日"))

    elif act == "habit_checkin":
        from modules.habit import check_in
        check_in(params.get("habit_id", 0))

    elif act == "finance_add":
        from modules.finance import add_record
        add_record(user_id, params.get("type", "支出"), params.get("amount", 0), params.get("category", "其他"), params.get("note", ""))

    elif act == "finance_summary":
        from modules.finance import monthly_summary
        monthly_summary(user_id, params.get("year", 2026), params.get("month", params.get("month", 5)))

    elif act == "reminder_add":
        from modules.reminder import add_reminder
        add_reminder(user_id, params.get("title", ""), params.get("event_date", ""))

    elif act == "reminder_list":
        from modules.reminder import list_reminders
        list_reminders(user_id)

    elif act == "note_add":
        from modules.note import add_note
        add_note(user_id, params.get("title", ""), params.get("content", ""), params.get("tag", "未分类"))

    elif act == "note_search":
        from modules.note import search_notes
        search_notes(user_id, params.get("keyword", ""))

    elif act == "idea_add":
        from modules.idea import add_idea
        add_idea(user_id, params.get("content", ""))

    elif act == "mood_record":
        from modules.mood import record_mood
        record_mood(user_id, params.get("mood", ""), params.get("note", ""))

    elif act == "mood_weekly":
        from modules.mood import weekly_mood
        weekly_mood(user_id)


def ask(user_id, user_input):
    """用户发送指令，自动解析并执行"""
    if not user_input or user_input.strip() in ["back", "0", "退出", "返回"]:
        return
    print(f"👤 你：{user_input}")
    reply = chat(user_input)
    action = parse_action(reply)

    # 去掉JSON部分再显示回复
    if action:
        display_reply = reply[:reply.rfind('{"action"')].strip()
    else:
        display_reply = reply

    print(f"🤖 树虫：{display_reply}")

    if action:
        print("⚙️ 执行操作...")
        execute_action(user_id, action)