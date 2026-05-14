from modules.user import login
from modules.mood import record_mood, weekly_mood

user_id = login("shuchong", "123456")
if user_id:
    record_mood(user_id, "😊 愉悦", "今天效率很高")
    record_mood(user_id, "😌 平静")  # 这行应该提示已记录

    print()
    weekly_mood(user_id)