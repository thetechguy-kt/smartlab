# server/app.py

from flask import Flask, render_template, request, jsonify, send_file, redirect
from flask_socketio import SocketIO
from datetime import datetime
import pandas as pd

from db import db, cursor
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smartlab'

socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

AUTH_SERVER_URL = "http://192.168.88.141"  # auth_server runs on port 80
AUTH_VERIFY_ENDPOINT = f"{AUTH_SERVER_URL}/verify_session"
connected_clients = {}
online_students = {}
locked_students = set()
student_status = {}

def verify_teacher_session(session_token, teacher_id):
    try:
        response = requests.post(
            AUTH_VERIFY_ENDPOINT,
            json={
                "session_token": session_token,
                "teacher_id": teacher_id
            },
            timeout=3
        )

        if response.status_code == 200:
            return response.json().get("status") == "valid"

        return False

    except Exception:
        return False

# ================= DASHBOARD PAGE ================= #
@app.route('/')
def dashboard():

    teacher_id = request.args.get("teacher_id")
    session_token = request.args.get("session_token")
    full_name = request.args.get("full_name")
    login_time = request.args.get("login_time")

    if not teacher_id or not session_token:
        return redirect("http://192.168.88.141")

    if not verify_teacher_session(session_token, teacher_id):
        return redirect("http://192.168.88.141")

    return render_template(
        "dashboard.html",
        full_name=full_name,
        login_time=login_time
    )


# ================= INITIAL RESTORE API ================= #
@app.route('/get_online_clients')
def get_online_clients():
    return jsonify(connected_clients)


@app.route('/get_students')
def get_students():

    cursor.execute("SELECT grno, name FROM students")
    return jsonify(cursor.fetchall())


# ================= LOGIN ================= #

@app.route('/student_login', methods=['POST'])
def student_login():

    data = request.json

    grno = data['grno']
    password = data['password']

    cursor.execute("SELECT * FROM students WHERE grno=%s", (grno,))
    student = cursor.fetchone()

    if not student:
        return jsonify({"status": "invalid_grno"})

    if student['password'] != password:
        return jsonify({"status": "wrong_password"})

    if student['is_logged_in']:
        return jsonify({"status": "already_logged_in"})

    return jsonify({
        "status": "success",
        "name": student['name']
    })


# ================= CONNECT ================= #

@socketio.on('connect_student')
def connect_student(data):

    grno = data['grno']

    connected_clients[grno] = {
        "sid": request.sid,
        "pc_name": data['pc_name'],
        "student_name": data['student_name'],
        "ip": request.remote_addr,
        "status": "Online"
    }

    online_students[grno] = {
        "name": data['student_name'],
        "pc_name": data['pc_name'],
        "ip": request.remote_addr,
        "login_time": str(datetime.now())
    }

    student_status[grno] = "Online"

    cursor.execute(
        "UPDATE students SET is_logged_in=TRUE WHERE grno=%s",
        (grno,)
    )
    db.commit()

    socketio.emit("update_dashboard", connected_clients)
    socketio.emit("online_students", online_students)

    print("CONNECTED:", grno)


# ================= DISCONNECT ================= #

@socketio.on('disconnect')
def disconnect(*args):

    sid = request.sid
    remove = None

    for grno, data in list(connected_clients.items()):

        if data.get("sid") == sid:
            remove = grno
            break

    if not remove:
        return

    connected_clients.pop(remove, None)
    online_students.pop(remove, None)
    locked_students.discard(remove)
    student_status.pop(remove, None)

    cursor.execute(
        "UPDATE students SET is_logged_in=FALSE WHERE grno=%s",
        (remove,)
    )
    db.commit()

    socketio.emit("update_dashboard", connected_clients)
    socketio.emit("online_students", online_students)

    print("DISCONNECTED:", remove)


# ================= LOGOUT ================= #

@app.route('/student_logout', methods=['POST'])
def student_logout():

    data = request.json
    grno = data['grno']

    connected_clients.pop(grno, None)
    online_students.pop(grno, None)
    locked_students.discard(grno)
    student_status.pop(grno, None)

    cursor.execute(
        "UPDATE students SET is_logged_in=FALSE WHERE grno=%s",
        (grno,)
    )
    db.commit()

    socketio.emit("update_dashboard", connected_clients)
    socketio.emit("online_students", online_students)

    return jsonify({"status": "logged_out"})


# ================= COMMAND SYSTEM ================= #

@app.route('/send_command', methods=['POST'])
def send_command():

    data = request.json

    grno = data['grno']
    command = data['command']

    if grno not in connected_clients:
        return jsonify({"status": "offline"})

    sid = connected_clients[grno]["sid"]

    socketio.emit("command", {"command": command}, room=sid)

    print("COMMAND SENT:", command, "TO", grno)

    if command in ["shutdown", "restart", "logout"]:

        connected_clients.pop(grno, None)
        online_students.pop(grno, None)
        locked_students.discard(grno)
        student_status.pop(grno, None)

        cursor.execute(
            "UPDATE students SET is_logged_in=FALSE WHERE grno=%s",
            (grno,)
        )
        db.commit()

    elif command == "freeze":

        student_status[grno] = "Screen Frozen"

        if grno in connected_clients:
            connected_clients[grno]["status"] = "Screen Frozen"

    elif command == "unfreeze":

        student_status[grno] = "Online"

        if grno in connected_clients:
            connected_clients[grno]["status"] = "Online"

    elif command == "lock":

        locked_students.add(grno)

    socketio.emit("update_dashboard", connected_clients)
    socketio.emit("online_students", online_students)

    return jsonify({"status": "sent"})


# ================= RESYNC ================= #

@app.route('/resync_dashboard')
def resync_dashboard():

    socketio.emit("update_dashboard", connected_clients)
    socketio.emit("online_students", online_students)

    return jsonify({
        "status": "resynced",
        "count": len(connected_clients)
    })


# ================= ADD STUDENT ================= #

@app.route('/add_student', methods=['POST'])
def add_student():

    try:

        data = request.json

        grno = data.get("grno")
        name = data.get("name")
        password = data.get("password")

        if not grno or not name or not password:
            return jsonify({"status": "error"})

        cursor.execute("SELECT * FROM students WHERE grno=%s", (grno,))

        if cursor.fetchone():
            return jsonify({"status": "exists"})

        cursor.execute(
            "INSERT INTO students (grno, name, password) VALUES (%s, %s, %s)",
            (grno, name, password)
        )

        db.commit()

        return jsonify({"status": "success"})

    except Exception as e:

        print(e)

        return jsonify({"status": "error"})


# ================= DELETE STUDENT ================= #

@app.route('/delete_student', methods=['POST'])
def delete_student():

    data = request.json

    grno = data['grno']

    cursor.execute("DELETE FROM students WHERE grno=%s", (grno,))
    db.commit()

    return jsonify({"status": "deleted"})


# ================= BULK ADD ================= #

@app.route('/bulk_add_students', methods=['POST'])
def bulk_add_students():

    file = request.files['file']

    df = pd.read_excel(file)

    added = 0
    skipped = 0

    for _, row in df.iterrows():

        grno = str(row['grno'])
        name = row['name']
        password = str(row['password'])

        cursor.execute("SELECT * FROM students WHERE grno=%s", (grno,))

        if cursor.fetchone():
            skipped += 1
            continue

        cursor.execute(
            "INSERT INTO students (grno, name, password) VALUES (%s, %s, %s)",
            (grno, name, password)
        )

        added += 1

    db.commit()

    return jsonify({
        "status": "done",
        "added": added,
        "skipped": skipped
    })


# ================= DOWNLOAD TEMPLATE ================= #

@app.route('/download_template')
def download_template():

    df = pd.DataFrame({
        "grno": [],
        "name": [],
        "password": []
    })

    file_path = "student_template.xlsx"

    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)


# ================= START ================= #

if __name__ == '__main__':

    print("SmartLab Server Running")

    socketio.run(
        app,
        host='0.0.0.0',
        port=8081,
        debug=False
    )