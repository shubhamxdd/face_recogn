import cv2
import face_recognition
import sqlite3
import pickle
import numpy as np
import time
from mark_attendance import init_db, mark_attendance

# Initialize attendance DB
init_db()

# Load encodings and roll numbers from DB
conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()
cursor.execute("SELECT name, roll_number, embedding FROM students")
rows = cursor.fetchall()
conn.close()


# print((emb for _, _, emb in rows).__next__())

known_encodings = [pickle.loads(emb) for _, _, emb in rows]
known_names = [name for name, _, _ in rows]
known_rolls = [roll for _, roll, _ in rows]
# print(known_encodings[0])
# print(known_names[0])
# print(known_rolls[0])

print(f"✅ Loaded {len(known_encodings)} registered students from database.")

# Start video
video = cv2.VideoCapture(0)
video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# fps_time = time.time()

while True:
    ret, frame = video.read()
    if not ret:
        print("🍎 Camera frame not captured properly.")
        break

    # Downscale frame for speed
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    # Detect faces
    face_locations = face_recognition.face_locations(rgb_small)    
    encodings = face_recognition.face_encodings(rgb_small, face_locations)

    for encoding, loc in zip(encodings, face_locations):
        distances = face_recognition.face_distance(known_encodings, encoding) # shows how much face doesnt match
        # print(distances)
        name, roll, match_percent = "Unknown", None, 0

        if len(distances) > 0:
            best_idx = np.argmin(distances)
            match_percent = max(0, 100 * (1 - distances[best_idx]))
            if distances[best_idx] < 0.6:
                name = known_names[best_idx]
                roll = known_rolls[best_idx]

                # Mark attendance
                mark_attendance(name, roll)

        # Scale back up face location (since we resized frame)
        top, right, bottom, left = [v * 4 for v in loc]
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, f"{name} ({int(match_percent)}%)",
                    (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)

    # FPS counter
    # now = time.time()
    # fps = 1 / (now - fps_time)
    # fps_time = now
    # cv2.putText(frame, f"FPS: {int(fps)}", (10, 30),
    #             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.imshow("Face Recognition & Attendance - Press Q to quit", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
