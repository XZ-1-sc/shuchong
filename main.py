from modules.user import register, login
from modules.todo import add_todo, list_todos, mark_done, delete_todo
from modules.habit import add_habit, list_habits, check_in, get_streak
from modules.finance import add_record, list_records, monthly_summary
from modules.reminder import add_reminder, list_reminders
from modules.note import add_note, list_notes, view_note, search_notes
from modules.writing import (
    create_work, list_works, list_chapters,
    write_chapter, add_chapter, read_chapter, today_progress
)
from modules.idea import add_idea, list_ideas
from modules.mood import record_mood, weekly_mood
from modules.assistant import ask


def main_menu(user_id):
    """主菜单"""
    while True:
        print("\n" + "=" * 40)
        print("🐛 树虫的生活助手")
        print("=" * 40)
        print("1.  🤖 智能助手")
        print("2.  ✅ 待办事项")
        print("3.  🌱 习惯打卡")
        print("4.  💰 记账分析")
        print("5.  📅 纪念日提醒")
        print("6.  📝 简易笔记")
        print("7.  ✍️  专属写作区")
        print("8.  💡 灵感速记")
        print("9.  🎭 每日心情")
        print("0.  🚪 退出登录")
        print("=" * 40)

        choice = input("请选择: ").strip()

        if choice == "0":
            print("👋 再见！")
            break
        elif choice == "1":
            assistant_menu(user_id)
        elif choice == "2":
            todo_menu(user_id)
        elif choice == "3":
            habit_menu(user_id)
        elif choice == "4":
            finance_menu(user_id)
        elif choice == "5":
            reminder_menu(user_id)
        elif choice == "6":
            note_menu(user_id)
        elif choice == "7":
            writing_menu(user_id)
        elif choice == "8":
            idea_menu(user_id)
        elif choice == "9":
            mood_menu(user_id)
        else:
            print("无效选择，请重新输入")


# ========== 各模块子菜单 ==========

def assistant_menu(user_id):
    print("\n--- 🤖 智能助手 ---")
    print("输入 'back' 返回主菜单")
    while True:
        msg = input("\n👤 你: ").strip()
        if msg.lower() == "back":
            break
        if msg:
            ask(user_id, msg)


def todo_menu(user_id):
    while True:
        print("\n--- ✅ 待办事项 ---")
        print("1. 查看  2. 添加  3. 完成  4. 删除  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_todos(user_id)
        elif c == "2":
            t = input("标题: ")
            p = input("优先级(高/中/低): ") or "中"
            d = input("截止时间(YYYY-MM-DD HH:MM，可跳过): ") or None
            add_todo(user_id, t, p, d)
        elif c in ("3", "4"):
            try:
                tid = int(input("待办ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            if c == "3": mark_done(tid)
            else: delete_todo(tid)



def habit_menu(user_id):
    while True:
        print("\n--- 🌱 习惯打卡 ---")
        print("1. 查看  2. 创建  3. 打卡  4. 查看连续天数  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_habits(user_id)
        elif c == "2":
            n = input("习惯名: ")
            f = input("频率(每日/每周) [每日]: ") or "每日"
            add_habit(user_id, n, f)
        elif c in ("3", "4"):
            try:
                hid = int(input("习惯ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            if c == "3": check_in(hid)
            else: get_streak(hid)



def finance_menu(user_id):
    while True:
        print("\n--- 💰 记账分析 ---")
        print("1. 查看记录  2. 记一笔  3. 月度统计  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_records(user_id)
        elif c == "2":
            t = input("类型(收入/支出): ")
            if t not in ["收入", "支出"]:
                print("⚠️ 请输入'收入'或'支出'")
                continue
            try:
                a = float(input("金额: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            cat = input("分类: ") or "其他"
            n = input("备注(可跳过): ") or None
            add_record(user_id, t, a, cat, n)
        elif c == "3":
            try:
                y = int(input("年份: "))
                m = int(input("月份: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            monthly_summary(user_id, y, m)


def reminder_menu(user_id):
    while True:
        print("\n--- 📅 纪念日提醒 ---")
        print("1. 查看  2. 添加  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_reminders(user_id)
        elif c == "2":
            t = input("名称: ")
            d = input("日期(YYYY-MM-DD): ")
            add_reminder(user_id, t, d)


def note_menu(user_id):
    while True:
        print("\n--- 📝 简易笔记 ---")
        print("1. 查看列表  2. 新增  3. 查看详情  4. 搜索  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1":
            tag = input("按标签筛选(回车跳过): ") or None
            list_notes(user_id, tag)
        elif c == "2":
            t = input("标题: ")
            ct = input("内容: ")
            tag = input("标签: ") or "未分类"
            add_note(user_id, t, ct, tag)
        elif c == "3":
            try:
                nid = int(input("笔记ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            view_note(nid)
        elif c == "4":
            kw = input("关键词: ")
            search_notes(user_id, kw)


def writing_menu(user_id):
    while True:
        print("\n--- ✍️ 专属写作区 ---")
        print("1. 作品列表  2. 创建作品  3. 查看章节  4. 写章节  5. 添加章节  6. 阅读章节  7. 今日进度  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_works(user_id)
        elif c == "2":
            t = input("作品名: ")
            try:
                g = int(input("每日目标字数 [500]: ") or 500)
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            create_work(user_id, t, g)
        elif c in ("3", "5"):
            try:
                wid = int(input("作品ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            if c == "3": list_chapters(wid)
            else:
                t = input("章节标题: ")
                add_chapter(wid, t)
        elif c == "4":
            try:
                cid = int(input("章节ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            print("请输入内容（输入 END 结束）：")
            lines = []
            while True:
                line = input()
                if line == "END":
                    break
                lines.append(line)
            write_chapter(cid, "\n".join(lines))
        elif c == "6":
            try:
                cid = int(input("章节ID: "))
            except ValueError:
                print("⚠️ 请输入数字")
                continue
            read_chapter(cid)
        elif c == "7":
            today_progress(user_id)



def idea_menu(user_id):
    while True:
        print("\n--- 💡 灵感速记 ---")
        print("1. 查看  2. 速记  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1": list_ideas(user_id)
        elif c == "2":
            ct = input("灵感: ")
            add_idea(user_id, ct)


def mood_menu(user_id):
    while True:
        print("\n--- 🎭 每日心情 ---")
        print("1. 记录心情  2. 本周轨迹  0. 返回")
        c = input("> ").strip()
        if c == "0": break
        elif c == "1":
            m = input("心情(如 😊愉悦 😌平静 😢感伤 🔥兴奋 🌧️低落): ")
            n = input("备注(可跳过): ") or ""
            record_mood(user_id, m, n)
        elif c == "2":
            weekly_mood(user_id)


def start():
    """启动入口"""
    print("🐛 欢迎使用树虫的生活助手")
    while True:
        print("\n1. 登录  2. 注册  3. 退出")
        c = input("> ").strip()
        if c == "1":
            u = input("用户名: ")
            p = input("密码: ")
            uid = login(u, p)
            if uid:
                main_menu(uid)
        elif c == "2":
            u = input("用户名: ")
            p = input("密码: ")
            register(u, p)
        elif c == "3":
            print("👋 再见！")
            break


if __name__ == "__main__":
    try:
        start()
    except KeyboardInterrupt:
        print("\n\n👋 已安全退出")