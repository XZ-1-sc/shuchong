from modules.user import login

#测试正确密码
login("shuchong","123456")

#测试错误密码
login("shuchong","@123456")

#测试不存在用户
login("shu","123456")