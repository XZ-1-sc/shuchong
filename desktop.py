"""桌面启动入口：自动选择可用端口后再打开内嵌网页。"""

import os
import socket
import sys
import threading
import time

import requests
import webview
from dotenv import load_dotenv


def load_env():
    """兼容源码运行与 PyInstaller 打包后的 .env 位置。"""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)


def find_available_port(start_port=5000, attempts=20):
    """避免已有开发服务占用固定端口导致桌面窗口打开旧页面。"""
    for port in range(start_port, start_port + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("没有可用的本地端口，请关闭其他树虫程序后重试。")


load_env()
from app import app  # noqa: E402 读取 .env 后再导入 Flask 应用


def start_flask(port):
    app.run(port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    port = find_available_port()
    thread = threading.Thread(target=start_flask, args=(port,), daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}"
    for _ in range(30):
        try:
            requests.get(f"{url}/api/user", timeout=0.5)
            break
        except requests.RequestException:
            time.sleep(0.2)
    else:
        raise RuntimeError("本地服务启动失败，请检查数据库配置和依赖。")

    webview.create_window(
        "树虫的生活助手",
        url,
        width=1180,
        height=820,
        min_size=(900, 620),
    )
    webview.start()
