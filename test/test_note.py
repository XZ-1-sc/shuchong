from modules.user import login
from modules.note import add_note, list_notes, view_note, search_notes

user_id = login("shuchong", "123456")
if user_id:
    add_note(user_id, "读书摘抄", "时间是一只永远在飞翔的鸟。", "阅读")
    add_note(user_id, "旅行计划", "想去云南，看苍山洱海。", "生活")
    add_note(user_id, "代码笔记", "MySQL模糊查询用LIKE配合%占位符。", "学习")

    print("\n📂 全部笔记：")
    list_notes(user_id)

    print("\n📂 筛选「阅读」标签：")
    list_notes(user_id, "阅读")

    print("\n📖 查看笔记详情：")
    view_note(1)

    print()
    search_notes(user_id, "云南")