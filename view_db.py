import sqlite3
import pickle

# Connect to the database
conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()

# Check if table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='students'")
if not cursor.fetchone():
    print("⚠️ No 'students' table found. Please run register.py first.")
    conn.close()
    exit()

# Fetch all students
cursor.execute("SELECT id, name, roll_number, embedding FROM students")
rows = cursor.fetchall()

if not rows:
    print("⚠️ No records found in database.")
else:
    print(f"\n📘 Total students registered: {len(rows)}\n")
    print("{:<5} {:<15} {:<15} {:<20}".format("ID", "Name", "Roll No", "Embedding Size"))
    print("-" * 60)

    for row in rows:
        id_, name, roll, emb = row
        # Decode embedding to check size (optional)
        embedding = pickle.loads(emb)
        print("{:<5} {:<15} {:<15} {:<20}".format(id_, name, roll, len(embedding)))

conn.close()
