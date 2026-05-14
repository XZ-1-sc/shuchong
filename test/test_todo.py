from modules.user import login
from modules.todo import add_todo,list_todos,mark_done,delete_todo

user_id = login("shuchong","123456")

if user_id:
    add_todo(user_id,"买了生日礼物","高","2026-5-12 17:00:00")
    add_todo(user_id,"整理写作素材","低")
    add_todo(user_id,"阅读30分钟","中")

    print("\n📋 当前待办：")
    list_todos(user_id)

