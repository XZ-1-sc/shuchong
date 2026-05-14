from modules.user import login
from modules.idea import add_idea, list_ideas, delete_idea

user_id = login("shuchong", "123456")
if user_id:
    add_idea(user_id, "如果一棵树会写信，它会说什么？")
    add_idea(user_id, "雨声是最好听的白色噪音，想写一首关于雨的诗。")
    add_idea(user_id, "角色设定：一个收集黄昏的人。")

    print("\n💡 灵感墙：")
    list_ideas(user_id)