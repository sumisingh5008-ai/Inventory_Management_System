
import mysql.connector
import streamlit as st


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234",
    "database": "inventory_system_db"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_data(query, params=None):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(query, params or ())
    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


def execute_query(query, params=None):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query, params or ())
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def execute_transaction(queries):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        for query, params in queries:
            cursor.execute(query, params)

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
