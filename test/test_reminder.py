from modules.user import login
from modules.reminder import add_reminder, list_reminders, check_today_reminders

user_id = login("shuchong", "123456")
if user_id:
    add_reminder(user_id, "妈妈生日", "2026-05-20", 3)
    add_reminder(user_id, "相识纪念日", "2026-08-14", 7)
    add_reminder(user_id, "春节", "2026-02-17", 1)

    print("\n📅 全部纪念日：")
    list_reminders(user_id)

    print()
    check_today_reminders(user_id)