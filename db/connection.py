import pymysql
from config import DB_CONFIG


def get_connection():
    conn = pymysql.connect(**DB_CONFIG)
    return conn