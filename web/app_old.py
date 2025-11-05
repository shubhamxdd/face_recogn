from flask import Flask, render_template, request, jsonify, Response, send_file
import cv2
import face_recognition
import sqlite3
import pickle
import numpy as np
from datetime import datetime
import os
import sys

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mark_attendance import init_db, mark_attendance

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Database path (parent directory)
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'attendance.db')

# Global variables for camera
camera = None
recognition_active = False
camera_clients = 0  # Track number of active camera clients

def get_db_connection():
    """Create database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/register')
def register_page():
    """Registration page"""
    return render_template('register.html')

@app.route('/attendance')
def attendance_page():
    """Live attendance page"""
    return render_template('attendance.html')

@app.route('/records')
def records_page():
    """View attendance records"""
    return render_template('records.html')

@app.route('/students')
def students_page():
    """View registered students"""
    return render_template('students.html')

# API Endpoints
@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all registered students"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, roll_number FROM students ORDER BY roll_number")
    students = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(students)

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Student deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/register', methods=['POST'])
def register_student():
    """Register a new student with face image"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        roll = data.get('roll', '').strip()
        image_data = data.get('image')
        
        if not name or not roll or not image_data:
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        # Check for duplicate roll number
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE roll_number = ?", (roll,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': f'Roll Number {roll} already exists'}), 400
        
        # Decode base64 image
        import base64
        image_bytes = base64.b64decode(image_data.split(',')[1])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Detect face and generate embedding
        face_locations = face_recognition.face_locations(frame)
        if not face_locations:
            conn.close()
            return jsonify({'success': False, 'message': 'No face detected. Please try again with a clear view.'}), 400
        
        encoding = face_recognition.face_encodings(frame, face_locations)[0]
        embedding_data = pickle.dumps(encoding)
        
        # Save to database
        cursor.execute(
            "INSERT INTO students (name, roll_number, embedding) VALUES (?, ?, ?)",
            (name, roll, embedding_data)
        )
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Student {name} registered successfully!'})
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/attendance/records', methods=['GET'])
def get_attendance_records():
    """Get attendance records with optional date filter"""
    date_filter = request.args.get('date')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if date_filter:
        cursor.execute("""
            SELECT id, name, roll_number, date, time 
            FROM attendance_log 
            WHERE date = ?
            ORDER BY time DESC
        """, (date_filter,))
    else:
        cursor.execute("""
            SELECT id, name, roll_number, date, time 
            FROM attendance_log 
            ORDER BY date DESC, time DESC
            LIMIT 100
        """)
    
    records = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(records)

@app.route('/api/attendance/today', methods=['GET'])
def get_today_attendance():
    """Get today's attendance count"""
    today = datetime.now().strftime("%Y-%m-%d")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM attendance_log WHERE date = ?", (today,))
    count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total = cursor.fetchone()['total']
    
    conn.close()
    return jsonify({'present': count, 'total': total, 'date': today})

@app.route('/api/attendance/export', methods=['GET'])
def export_attendance():
    """Export attendance records as CSV"""
    try:
        import pandas as pd
        
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query('SELECT * FROM attendance_log ORDER BY date DESC, time DESC', conn)
        conn.close()
        
        csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'attendance_report.csv')
        df.to_csv(csv_path, index=False)
        
        return send_file(csv_path, as_attachment=True, download_name='attendance_report.csv')
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/video/feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/camera/stop', methods=['POST'])
def stop_camera():
    """Stop the camera feed"""
    global camera
    try:
        if camera is not None:
            camera.release()
            camera = None
        return jsonify({'success': True, 'message': 'Camera stopped'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

def generate_frames():
    """Generate frames for video streaming with face recognition"""
    global camera
    
    try:
        # Load known faces
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name, roll_number, embedding FROM students")
        rows = cursor.fetchall()
        conn.close()
        
        # Initialize camera
        camera = cv2.VideoCapture(0)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not rows:
            # No registered students
            while True:
                success, frame = camera.read()
                if not success:
                    break
                
                cv2.putText(frame, "No registered students", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                ret, buffer = cv2.imencode('.jpg', frame)
                frame = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        else:
            known_encodings = [pickle.loads(emb) for _, _, emb in rows]
            known_names = [name for name, _, _ in rows]
            known_rolls = [roll for _, roll, _ in rows]
            
            while True:
                success, frame = camera.read()
                if not success:
                    break
                
                # Downscale for speed
                small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                
                # Detect faces
                face_locations = face_recognition.face_locations(rgb_small)
                encodings = face_recognition.face_encodings(rgb_small, face_locations)
                
                for encoding, loc in zip(encodings, face_locations):
                    distances = face_recognition.face_distance(known_encodings, encoding)
                    name, roll, match_percent = "Unknown", None, 0
                    
                    if len(distances) > 0:
                        best_idx = np.argmin(distances)
                        match_percent = max(0, 100 * (1 - distances[best_idx]))
                        
                        if distances[best_idx] < 0.6:
                            name = known_names[best_idx]
                            roll = known_rolls[best_idx]
                            # Mark attendance
                            mark_attendance(name, roll)
                    
                    # Scale back up
                    top, right, bottom, left = [v * 4 for v in loc]
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    cv2.putText(frame, f"{name} ({int(match_percent)}%)",
                               (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)
                
                ret, buffer = cv2.imencode('.jpg', frame)
                frame = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    finally:
        # Always release camera when done
        if camera is not None:
            camera.release()
            camera = None

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total students
    cursor.execute("SELECT COUNT(*) as count FROM students")
    total_students = cursor.fetchone()['count']
    
    # Today's attendance
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) as count FROM attendance_log WHERE date = ?", (today,))
    today_present = cursor.fetchone()['count']
    
    # Total attendance records
    cursor.execute("SELECT COUNT(*) as count FROM attendance_log")
    total_records = cursor.fetchone()['count']
    
    # Recent attendance
    cursor.execute("""
        SELECT name, roll_number, time 
        FROM attendance_log 
        WHERE date = ?
        ORDER BY time DESC
        LIMIT 5
    """, (today,))
    recent_attendance = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'total_students': total_students,
        'today_present': today_present,
        'total_records': total_records,
        'recent_attendance': recent_attendance
    })

if __name__ == '__main__':
    # Initialize database
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
