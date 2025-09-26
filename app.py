from flask import Flask, render_template, request, jsonify
import requests
import sqlite3
import datetime

app = Flask(__name__)

# Kronos API details (Replace with real credentials)
KRONOS_API_URL = "https://api.kronos.com/attendance"
API_KEY = "your_kronos_api_key"

# Initialize SQLite Database
conn = sqlite3.connect("attendance.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id TEXT,
        name TEXT,
        check_in TEXT,
        check_out TEXT,
        status TEXT
    )
""")
conn.commit()

# Function to fetch attendance data from Kronos
def fetch_attendance_from_kronos(employee_id):
    headers = {"Authorization": f"Bearer {API_KEY}"}
    response = requests.get(f"{KRONOS_API_URL}/employee/{employee_id}", headers=headers)
    return response.json() if response.status_code == 200 else None

# Route: Home Page
@app.route("/")
def home():
    return render_template("index.html")

# Route: Employee Check-in
@app.route("/check-in", methods=["POST"])
def check_in():
    employee_id = request.form["employee_id"]
    name = request.form["name"]
    
    check_in_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("INSERT INTO attendance (employee_id, name, check_in, status) VALUES (?, ?, ?, ?)",
                   (employee_id, name, check_in_time, "Checked-In"))
    conn.commit()
    
    return jsonify({"message": f"{name} checked in at {check_in_time}", "status": "success"})

# Route: Employee Check-out
@app.route("/check-out", methods=["POST"])
def check_out():
    employee_id = request.form["employee_id"]
    
    check_out_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("UPDATE attendance SET check_out=?, status='Checked-Out' WHERE employee_id=? AND check_out IS NULL",
                   (check_out_time, employee_id))
    conn.commit()
    
    return jsonify({"message": f"Employee {employee_id} checked out at {check_out_time}", "status": "success"})

# Route: Get Attendance Report
@app.route("/attendance/<employee_id>")
def get_attendance(employee_id):
    cursor.execute("SELECT * FROM attendance WHERE employee_id=?", (employee_id,))
    records = cursor.fetchall()
    
    if not records:
        return jsonify({"message": "No records found"}), 404
    
    attendance_data = [{"ID": r[0], "Employee ID": r[1], "Name": r[2], "Check-In": r[3], "Check-Out": r[4], "Status": r[5]} for r in records]
    
    return jsonify(attendance_data)

if __name__ == "__main__":
    app.run(debug=True)
