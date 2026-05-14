from modules.user import login
from modules.writing import *

user_id = login("shuchong", "123456")
if user_id:
    w1 = create_work(user_id, "春日随笔", 500)
    w2 = create_work(user_id, "短篇小说", 2000)

    print("\n📚 作品列表：")
    list_works(user_id)

    print("\n📖 春日随笔章节：")
    list_chapters(w1)

    write_chapter(1, "窗外的梧桐叶在风中打着旋儿，我忽然想起多年前的那个午后。阳光透过纱帘，在木地板上画出斑驳的光影。")
    add_chapter(w1, "第二章")

    print("\n📖 阅读章节：")
    read_chapter(1)

    print()
    today_progress(user_id)