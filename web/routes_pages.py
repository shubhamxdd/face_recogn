"""
Flask routes for web pages
"""
from flask import Blueprint, render_template

pages = Blueprint('pages', __name__)


@pages.route('/')
def index():
    """Home page - Dashboard"""
    return render_template('index.html')


@pages.route('/register')
def register_page():
    """Student registration page"""
    return render_template('register.html')


@pages.route('/attendance')
def attendance_page():
    """Live attendance marking page"""
    return render_template('attendance.html')


@pages.route('/records')
def records_page():
    """Attendance records viewing page"""
    return render_template('records.html')


@pages.route('/students')
def students_page():
    """Student management page"""
    return render_template('students.html')
