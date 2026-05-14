from modules.user import login
from modules.assistant import ask

user_id = login("shuchong", "123456")
if user_id:
    ask(user_id, "我今天心情很好，记录一下")
    ask(user_id,"帮我看看这个月的收支统计")