# ============================================
# SmartLab Auth Server - Database Connection
# ============================================

import pymysql
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

try:
    db = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )

    cursor = db.cursor()

    print("===================================")
    print(" MySQL Connected Successfully")
    print(" Database:", DB_NAME)
    print("===================================")

except Exception as e:
    print("===================================")
    print(" MySQL Connection Failed")
    print("===================================")
    print(e)
    raise