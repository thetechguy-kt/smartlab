import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="admin123@K",
    database="smartlab",
    port=3306
)

cursor = db.cursor(dictionary=True)