import cv2
import face_recognition
import sqlite3
import pickle

# Connect to database
conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()

# Create students table (if not exists)
cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    roll_number TEXT UNIQUE,
    embedding BLOB
)
''')

# Create attendance table (if not exists)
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

# Input student details
print("\n=== Register New Student ===")
name = input("Enter Name: ").strip()
roll = input("Enter Roll Number: ").strip()

# Check for duplicate roll number
cursor.execute("SELECT * FROM students WHERE roll_number = ?", (roll,))
if cursor.fetchone():
    print(f"🍎 Roll Number {roll} already exists. Try another or update manually.")
    conn.close()
    exit()

# Open camera
video = cv2.VideoCapture(0)
if not video.isOpened():
    print("🍎 Error: Could not access camera.")
    conn.close()
    exit()

print("\n Press 'q' to capture the face and save.\n")
captured_frame = None

# Live camera feed loop
while True:
    ret, frame = video.read()
    if not ret:
        print("🍎  Failed to grab frame. Exiting...")
        break

    cv2.imshow("Register Face - Press 'q' when ready", frame)

    key = cv2.waitKey(1)
    if key == ord('q'):
        captured_frame = frame.copy()
        break

# Release camera and close window
video.release()
cv2.destroyAllWindows()

# Process and save face embedding
if captured_frame is None:
    print("🍎  No image captured. Please try again.")
else:
    # geenrate embedding
    face_locations = face_recognition.face_locations(captured_frame)
    if face_locations:
        encoding = face_recognition.face_encodings(captured_frame, face_locations)[0]
        # print(encoding)
        data = pickle.dumps(encoding)
        # print(data)

        # Save to DB
        cursor.execute(
            "INSERT INTO students (name, roll_number, embedding) VALUES (?, ?, ?)",
            (name, roll, data)
        )
        conn.commit()
        print(f"\n✅ Student '{name}' (Roll {roll}) registered successfully!")
    else:
        print("🍎 No face detected. Please try again with a clear view.")

conn.close()
