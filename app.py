from flask import Flask, render_template_string, request
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

conn = sqlite3.connect("attendance.db")
conn.execute("""CREATE TABLE IF NOT EXISTS attendance
                (name TEXT, date TEXT, entry_time TEXT, exit_time TEXT, status TEXT)""")
conn.commit()
conn.close()

def working_hours(entry, exit_time):
    if not entry or not exit_time:
        return "-"
    start = datetime.strptime(entry, "%I:%M %p")
    end = datetime.strptime(exit_time, "%I:%M %p")
    minutes = int((end - start).total_seconds() // 60)
    return f"{minutes // 60} hrs {minutes % 60} mins"

@app.route("/")
def home():
    search = request.args.get("search", "")
    today = datetime.now().strftime("%d-%m-%Y")

    if os.path.exists("names.txt"):
        with open("names.txt") as file:
            all_staff = file.read().splitlines()
    else:
        all_staff = []

    conn = sqlite3.connect("attendance.db")
    today_data = conn.execute(
        "SELECT name, entry_time, exit_time FROM attendance WHERE date=?",
        (today,)).fetchall()
    history = conn.execute(
        "SELECT name, date, entry_time, exit_time, status FROM attendance ORDER BY date DESC").fetchall()
    conn.close()

    records = {row[0]: (row[1], row[2]) for row in today_data}

    staff_list = []
    for name in all_staff:
        if search.lower() in name.lower():
            if name in records:
                entry, exit_time = records[name]
                status = "Left" if exit_time else "Present"
                staff_list.append((name, entry, exit_time or "-",
                                   working_hours(entry, exit_time), status))
            else:
                staff_list.append((name, "-", "-", "-", "Absent"))

    history_list = []
    for name, date, entry, exit_time, status in history:
        history_list.append((name, date, entry, exit_time or "-",
                             working_hours(entry, exit_time), status))

    html = """
    <html>
    <head><title>FaceVision Staff Attendance</title></head>
    <body style="font-family: Arial; background:#f2f5f9; padding:30px;">
       <div style="display:flex; align-items:center; gap:20px;">
    <img src="/static/college_logo.png" style="height:90px;">
    <div>
        <h1 style="color:#D32F2F; margin:0;">NALANDA INSTITUTE OF TECHNOLOGY, BHUBANESWAR</h1>
        <h2 style="margin:5px 0;">Staff Attendance System</h2>
    </div>
</div>
        <h3>Date: {{ today }} | Total Staff: {{ total }} |
            Present: {{ present_count }} | Absent: {{ total - present_count }}</h3>
        <form>
            <input name="search" placeholder="Search staff name"
                   value="{{ search }}" style="padding:10px; width:250px;">
            <button style="padding:10px 20px; background:#1A73E8; color:white; border:none;">Search</button>
        </form>
        <br>
        <h2>Today's Staff List</h2>
        <table border="1" cellpadding="10" cellspacing="0" style="background:white; width:100%;">
            <tr style="background:#1A7; color:white;">
                <th>Name</th><th>Entry Time</th><th>Exit Time</th>
                <th>Working Hours</th><th>Status</th>
            </tr>
            {% for row in staff_list %}
            <tr>
                <td>{{ row[0] }}</td><td>{{ row[1] }}</td><td>{{ row[2] }}</td>
                <td>{{ row[3] }}</td><td><b>{{ row[4] }}</b></td>
            </tr>
            {% endfor %}
        </table>
        <h2>Attendance History</h2>
        <table border="1" cellpadding="10" cellspacing="0" style="background:white; width:100%;">
            <tr style="background:#887; color:white;">
                <th>Name</th><th>Date</th><th>Entry Time</th><th>Exit Time</th>
                <th>Working Hours</th><th>Status</th>
            </tr>
            {% for row in history_list %}
            <tr>
                <td>{{ row[0] }}</td><td>{{ row[1] }}</td><td>{{ row[2] }}</td>
                <td>{{ row[3] }}</td><td>{{ row[4] }}</td><td>{{ row[5] }}</td>
            </tr>
            {% endfor %}
        </table>
    </body>
    </html>
    """
    return render_template_string(html, staff_list=staff_list,
                                  history_list=history_list, today=today,
                                  total=len(all_staff),
                                  present_count=len(records), search=search)

app.run(host="0.0.0.0", port=5000, debug=True)