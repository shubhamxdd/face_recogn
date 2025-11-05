"""
Database utility functions
"""
import sqlite3
from config import Config


def get_db_connection():
    """
    Create and return a database connection with Row factory
    
    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(Config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_all_students():
    """
    Fetch all registered students
    
    Returns:
        list: List of student dictionaries
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, roll_number FROM students ORDER BY roll_number")
    students = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return students


def delete_student_by_id(student_id):
    """
    Delete a student by ID
    
    Args:
        student_id (int): Student ID to delete
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def check_roll_exists(roll_number):
    """
    Check if a roll number already exists
    
    Args:
        roll_number (str): Roll number to check
        
    Returns:
        bool: True if exists, False otherwise
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE roll_number = ?", (roll_number,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def insert_student(name, roll_number, embedding_data):
    """
    Insert a new student into the database
    
    Args:
        name (str): Student name
        roll_number (str): Student roll number
        embedding_data (bytes): Pickled face encoding
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (name, roll_number, embedding) VALUES (?, ?, ?)",
            (name, roll_number, embedding_data)
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def get_attendance_records(date_filter=None, limit=100):
    """
    Fetch attendance records with optional date filter
    
    Args:
        date_filter (str, optional): Date in YYYY-MM-DD format
        limit (int): Maximum number of records to return
        
    Returns:
        list: List of attendance record dictionaries
    """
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
            LIMIT ?
        """, (limit,))
    
    records = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return records


def get_today_stats(today):
    """
    Get today's attendance statistics
    
    Args:
        today (str): Today's date in YYYY-MM-DD format
        
    Returns:
        dict: Statistics with present count and total students
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM attendance_log WHERE date = ?", (today,))
    present = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total = cursor.fetchone()['total']
    
    conn.close()
    return {'present': present, 'total': total}


def get_dashboard_stats(today):
    """
    Get dashboard statistics
    
    Args:
        today (str): Today's date in YYYY-MM-DD format
        
    Returns:
        dict: Dashboard statistics
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total students
    cursor.execute("SELECT COUNT(*) as count FROM students")
    total_students = cursor.fetchone()['count']
    
    # Today's attendance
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
    
    return {
        'total_students': total_students,
        'today_present': today_present,
        'total_records': total_records,
        'recent_attendance': recent_attendance
    }


def get_all_students_with_embeddings():
    """
    Fetch all students with their face embeddings
    
    Returns:
        list: List of tuples (name, roll_number, embedding)
    """
    conn = sqlite3.connect(Config.DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, roll_number, embedding FROM students")
    rows = cursor.fetchall()
    conn.close()
    return rows
