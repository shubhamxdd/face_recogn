import cv2
import face_recognition
import sqlite3
import pickle
import numpy as np
import time

# Load encodings from DB
conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()
cursor.execute("SELECT name, embedding FROM students")
rows = cursor.fetchall()
conn.close()

known_encodings = [pickle.loads(emb) for _, emb in rows]
known_names = [name for name, _ in rows]
print(f"✅ Loaded {len(known_encodings)} known faces from database.")

video = cv2.VideoCapture(0)
video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

frame_count = 0
fps_time = time.time()

while True:
    ret, frame = video.read()
    if not ret:
        break

    # Resize frame to 1/4 for faster processing
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small)
    encodings = face_recognition.face_encodings(rgb_small, face_locations)
    face_names = []
    face_percents = []

    for encoding in encodings:
        # Compute Euclidean distances
        distances = face_recognition.face_distance(known_encodings, encoding)
        if len(distances) > 0:
            best_idx = np.argmin(distances)
            match_percent = max(0, 100 * (1 - distances[best_idx]))  # simple confidence %
            name = known_names[best_idx] if distances[best_idx] < 0.6 else "Unknown"
            face_names.append(name)
            face_percents.append(match_percent)
        else:
            face_names.append("Unknown")
            face_percents.append(0)

    # Draw rectangles and names
    for (top, right, bottom, left), name, percent in zip(face_locations, face_names, face_percents):
        # Scale back up since we used 1/4 frame
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

        # Show name + match %
        label = f"{name} ({int(percent)}%)"
        cv2.putText(frame, label, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)

    # Show FPS
    now = time.time()
    fps = 1 / (now - fps_time)
    fps_time = now
    cv2.putText(frame, f"FPS: {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.imshow("Face Recognition with % Match - Press Q to quit", frame)
    frame_count += 1

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
