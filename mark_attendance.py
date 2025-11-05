import sqlite3
from datetime import datetime
import os

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, 'attendance.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        roll_number TEXT,
        date TEXT,
        time TEXT
    )
    ''')
    conn.commit()
    conn.close()

def mark_attendance(name, roll):
    """Marks attendance if not already recorded for today."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    # Check for duplicate
    cursor.execute("""
        SELECT * FROM attendance_log WHERE roll_number=? AND date=?
    """, (roll, current_date))
    if cursor.fetchone() is None:
        # if doesnt exist, insert new record
        cursor.execute("""
            INSERT INTO attendance_log (name, roll_number, date, time)
            VALUES (?, ?, ?, ?)
        """, (name, roll, current_date, current_time))
        conn.commit()
        print(f"🟢 Attendance marked for {name} ({roll}) at {current_time}")
    else:
        print(f"⚠️ {name} ({roll}) already marked present today.")

    conn.close()
