from modules.user import login
from modules.finance import add_record,list_records,monthly_summary

user_id = login("shuchong","123456")

if user_id:
    add_record(user_id,"支出",68.5,"餐饮","晚餐")
    add_record(user_id,"支出",45,"学习","买了一本书")
    add_record(user_id,"收入",3000,"工资","5月工资")
    add_record(user_id,"支出",128,"购物","买了件衣服")

    print("\n📋 最近记录：")
    list_records(user_id)

    print()
    monthly_summary(user_id,2026,5)