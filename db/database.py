import mysql.connector

def connect():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="cptracker"
        )
    except mysql.connector.Error as err:
        print("Database connection error:", err)
        return None


def create_table():
    try:
        conn = connect()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS todo (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100),
            title VARCHAR(255),
            contest VARCHAR(50),
            index_letter VARCHAR(10),
            tag TEXT,
            problem_link TEXT,
            rating VARCHAR(20)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS contest_history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100),
            contest_name VARCHAR(255),
            rank INT,
            total INT,
            organization VARCHAR(255)
        )
        """)

        conn.commit()

    except mysql.connector.Error as err:
        print("Table creation error:", err)

    finally:
        if conn:
            conn.close()