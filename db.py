import sqlite3

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        gender TEXT,
        age INTEGER,
        city TEXT,
        photo TEXT,
        location TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS queue (
        user_id INTEGER PRIMARY KEY
    )""")
    conn.commit()
    conn.close()

def save_user(user_id, gender, age, city, photo, location):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("REPLACE INTO users VALUES (?, ?, ?, ?, ?, ?)", 
              (user_id, gender, age, city, photo, location))
    conn.commit()
    conn.close()

def add_to_queue(user_id):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO queue VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

def get_queue():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT user_id FROM queue")
    users = c.fetchall()
    conn.close()
    return [u[0] for u in users]

def remove_from_queue(user_id):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("DELETE FROM queue WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()