import pandas as pd
import sqlite3

conn = sqlite3.connect('attendance.db')

df = pd.read_sql_query('''
    SELECT * FROM attendance_log
''',conn)

df.to_csv("attendace_report.csv", index=False)
print("✅ Attendance report generated: attendace_report.csv")