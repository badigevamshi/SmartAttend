from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

def get_db_connection():
    return sqlite3.connect("attendance.db")

def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            total_classes INTEGER,
            attended_classes INTEGER
        )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route("/")
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            SUM(total_classes),
            SUM(attended_classes)
        FROM attendance
    """)
    data = cursor.fetchone()
    conn.close()

    total = data[0] if data[0] else 0
    attended = data[1] if data[1] else 0

    percentage = None
    required = None
    status = None
    bunk_message = None

    if total > 0:
        percentage = round((attended / total) * 100, 2)

        if percentage >= 75:
            bunkable = int((attended / 0.75) - total)
            status = "SAFE"
            bunk_message = f"You can bunk {bunkable} classes"
        else:
            required = max(0, 3 * total - 4 * attended)
            status = "DANGER"
            bunk_message = f"Attend {required} more classes to be safe"

    saved = request.args.get("saved")

    return render_template(
        "dashboard.html",
        total=total,
        attended=attended,
        percentage=percentage,
        required=required,
        status=status,
        bunk_message=bunk_message,
        saved=saved
    )

@app.route("/add", methods=["POST"])
def add_attendance():
    total = int(request.form["total"])
    attended = int(request.form["attended"])

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO attendance (date, total_classes, attended_classes)
        VALUES (?, ?, ?)
    """, (date.today(), total, attended))
    conn.commit()
    conn.close()

    return redirect("/?saved=1")

@app.route("/reset", methods=["POST"])
def reset_attendance():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM attendance")
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
