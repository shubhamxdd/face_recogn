# Face Recognition Attendance System - Web Interface

## Features

✅ **Dashboard** - View statistics and recent attendance  
✅ **Register Students** - Capture face images and register new students  
✅ **Live Attendance** - Real-time face recognition with attendance marking  
✅ **View Records** - Browse and filter attendance history  
✅ **Manage Students** - View and manage registered students  
✅ **Export Data** - Download attendance reports as CSV  

## Installation

1. Make sure you have all dependencies installed:
```bash
pip install flask pandas
```

2. Navigate to the web directory:
```bash
cd web
```

3. Run the web application:
```bash
python app.py
```

4. Open your browser and go to:
```
http://localhost:5000
```

## Usage

### 1. Register Students
- Go to **Register** page
- Enter student name and roll number
- Click "Start Camera" and capture face image
- Submit to register

### 2. Mark Attendance
- Go to **Mark Attendance** page
- Live camera feed will show face recognition in real-time
- Attendance is automatically marked when a face is recognized
- View recent check-ins on the right panel

### 3. View Records
- Go to **Records** page
- Filter by date or search by name/roll number
- Export to CSV for further analysis

### 4. Manage Students
- Go to **Students** page
- View all registered students
- Delete students if needed

## API Endpoints

- `GET /` - Home dashboard
- `GET /register` - Registration page
- `GET /attendance` - Live attendance page
- `GET /records` - Attendance records page
- `GET /students` - Students management page
- `GET /api/students` - Get all students (JSON)
- `POST /api/register` - Register new student
- `DELETE /api/students/<id>` - Delete student
- `GET /api/attendance/records` - Get attendance records
- `GET /api/attendance/today` - Get today's stats
- `GET /api/attendance/export` - Export CSV
- `GET /api/video/feed` - Live video stream
- `GET /api/stats` - Dashboard statistics

## Notes

- The web interface uses the same `attendance.db` database as the CLI scripts
- Camera access is required for registration and live attendance
- All web-related files are organized in the `/web` folder
- Bootstrap 5 is used for responsive UI design
- Real-time updates on attendance page (refreshes every 5 seconds)

## Troubleshooting

**Camera not working?**
- Make sure you've granted camera permissions in your browser
- Try using a different browser (Chrome/Edge recommended)

**Database not found?**
- The database is created automatically in the parent directory
- Make sure you run the app from the correct location

**Port already in use?**
- Change the port in `app.py`: `app.run(port=5001)`
