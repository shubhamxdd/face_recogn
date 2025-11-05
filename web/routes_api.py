"""
Flask routes for API endpoints
"""
from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
import pandas as pd
import os

from config import Config
from database import (
    get_all_students, delete_student_by_id, check_roll_exists,
    insert_student, get_attendance_records, get_today_stats,
    get_dashboard_stats
)
from face_utils import decode_image_from_base64, detect_and_encode_face, pickle_encoding

api = Blueprint('api', __name__, url_prefix='/api')


# ==================== Student Management ====================

@api.route('/students', methods=['GET'])
def get_students():
    """Get all registered students"""
    students = get_all_students()
    return jsonify(students)


@api.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student by ID"""
    success = delete_student_by_id(student_id)
    
    if success:
        return jsonify({'success': True, 'message': 'Student deleted successfully'})
    else:
        return jsonify({'success': False, 'message': 'Failed to delete student'}), 500


@api.route('/register', methods=['POST'])
def register_student():
    """Register a new student with face image"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        roll = data.get('roll', '').strip()
        image_data = data.get('image')
        
        # Validate input
        if not name or not roll or not image_data:
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        # Check for duplicate roll number
        if check_roll_exists(roll):
            return jsonify({'success': False, 'message': f'Roll Number {roll} already exists'}), 400
        
        # Decode image
        frame = decode_image_from_base64(image_data)
        if frame is None:
            return jsonify({'success': False, 'message': 'Invalid image data'}), 400
        
        # Detect and encode face
        success, result = detect_and_encode_face(frame)
        if not success:
            return jsonify({'success': False, 'message': result}), 400
        
        # Save to database
        embedding_data = pickle_encoding(result)
        if insert_student(name, roll, embedding_data):
            return jsonify({'success': True, 'message': f'Student {name} registered successfully!'})
        else:
            return jsonify({'success': False, 'message': 'Database error occurred'}), 500
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ==================== Attendance Management ====================

@api.route('/attendance/records', methods=['GET'])
def get_records():
    """Get attendance records with optional date filter"""
    date_filter = request.args.get('date')
    records = get_attendance_records(date_filter)
    return jsonify(records)


@api.route('/attendance/today', methods=['GET'])
def get_today_attendance():
    """Get today's attendance count"""
    today = datetime.now().strftime("%Y-%m-%d")
    stats = get_today_stats(today)
    stats['date'] = today
    return jsonify(stats)


@api.route('/attendance/export', methods=['GET'])
def export_attendance():
    """Export attendance records as CSV"""
    try:
        import sqlite3
        conn = sqlite3.connect(Config.DB_PATH)
        df = pd.read_sql_query('SELECT * FROM attendance_log ORDER BY date DESC, time DESC', conn)
        conn.close()
        
        csv_path = os.path.join(Config.EXPORT_DIR, 'attendance_report.csv')
        df.to_csv(csv_path, index=False)
        
        return send_file(csv_path, as_attachment=True, download_name='attendance_report.csv')
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ==================== Dashboard Statistics ====================

@api.route('/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    today = datetime.now().strftime("%Y-%m-%d")
    stats = get_dashboard_stats(today)
    return jsonify(stats)
