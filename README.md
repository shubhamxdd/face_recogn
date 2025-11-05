# Face Recognition (v3)

Offline face-recognition + attendance recorder using dlib/face_recognition, OpenCV and a local SQLite DB.

Summary
- register.py — capture a face from the webcam and store a pickled encoding plus name and roll into `attendance.db` ([register.py](register.py)).
- main.py — live recognizer: loads encodings from `attendance.db`, detects faces from webcam, shows bounding boxes, name + match % and marks attendance using [`mark_attendance.py`](mark_attendance.py).
- view_db.py — inspect stored students and embeddings ([view_db.py](view_db.py)).
- generate_report.py — export attendance_log to CSV ([generate_report.py](generate_report.py)).
- mark_attendance.py — initializes `attendance_log` and inserts a row when a student is recognized ([mark_attendance.py](mark_attendance.py)).

What the DB stores
- `students` table: id, name, roll_number (unique), embedding (BLOB — pickled NumPy array).
- `attendance_log` table: id, name, roll_number, date, time. Attendance is recorded once per day per roll number by `mark_attendance`.

Quick start (Windows)
1. Open a terminal in the project folder:
   cd "c:\Users\Shubham\Desktop\face recog\v3"

2. Create & activate virtual environment (PowerShell):
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

3. Install dependencies
- If you have a matching dlib wheel for your Python, install it first. Example (if included/wanted):
  pip install "dlib-19.24.99-cp313-cp313-win_amd64.whl"

- Install Python packages (GUI/local webcam):
  pip install face_recognition opencv-python numpy Pillow

(Alternatively create a `requirements.txt` and run pip install -r requirements.txt. For headless servers use opencv-python-headless instead of opencv-python.)

Register a student (use webcam)
- Run:
  python register.py
- Enter Name and Roll Number, press `q` in the camera window to capture.
- register.py saves a pickled face vector in `students.embedding`.

Run live recognition & attendance
- Run:
  python main.py
- The script loads known embeddings, opens webcam (index 0), detects faces, computes distances to known encodings and if distance < 0.6 marks attendance for that roll number for today (avoids duplicate marking).
- Press `q` in the display window to quit.

Generate CSV report
- Run:
  python generate_report.py
- Output: attendace_report.csv

Important notes & tips
- register.py stores embeddings as pickled NumPy arrays. Unpickling arbitrary blobs is a security risk — do not load DB files from untrusted sources.
- face_recognition expects RGB images. The code converts frames appropriately in `main.py` and `register.py` detection will work better if frames are converted to RGB before encoding.
- The displayed "match %" is a heuristic derived from Euclidean distance; it is not a calibrated probability. Tweak the threshold (default ~0.6) in `main.py` if needed.
- If you see no faces during registration: improve lighting, move closer, ensure the camera index is correct.
- If `pickle.loads` fails when loading the DB, the embedding row may be corrupted — inspect with [view_db.py](view_db.py).

Troubleshooting
- Camera not accessible: ensure no other app uses the camera and try different device indices in `cv2.VideoCapture(0)`.
- dlib/face_recognition install failures: use a prebuilt dlib wheel matching your Python version or install build deps (CMake, Visual Studio build tools on Windows).
- Removing accidentally committed DB: to remove `attendance.db` from git history you must use `git rm --cached attendance.db` and optionally filter-branch/BFG to purge history.

Files to inspect
- [register.py](register.py) — registration flow and DB inserts
- [main.py](main.py) — recognition loop and attendance marking
- [mark_attendance.py](mark_attendance.py) — attendance table and duplicate checks
- [generate_report.py](generate_report.py) — exports attendance_log to CSV
- [view_db.py](view_db.py) — simple DB inspection helper
- [PROGRESS.md](PROGRESS.md) — project todo / status

Suggested small improvements (optional)
- Add a safe loader in `main.py` to skip corrupted embeddings (avoid crash on `pickle.loads`).
- Convert `register.py` to capture and store multiple embeddings per person (improves recognition).
- Add `requirements.txt` and pin versions.
- Add HEADLESS / CAMERA_SOURCE env support for headless servers.

- or change `register.py` to convert frames to RGB before encoding and capture multiple samples.
