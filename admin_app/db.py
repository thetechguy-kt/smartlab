# ==========================================================
# SmartLab Admin Panel
# Database Connection
# ==========================================================

import mysql.connector

from mysql.connector import Error

from config import (
    DB_HOST,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)



def get_connection():

    try:

        connection = mysql.connector.connect(

            host=DB_HOST,

            user=DB_USER,

            password=DB_PASSWORD,

            database=DB_NAME,

            autocommit=True

        )


        return connection


    except Error as e:

        print(
            "[MYSQL ERROR]",
            e
        )

        return None