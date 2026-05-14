from modules.user import login
from modules.habit import add_habit,list_habits,check_in,get_streak

user_id = login("shuchong","123456")
if user_id:
    add_habit(user_id,"早起","每日",21)
    add_habit(user_id,"阅读","每日",7)

    print("\n🌱 习惯列表：")
    list_habits(user_id)

    print("\n打卡测试")
    check_in(1)
    get_streak(1)
