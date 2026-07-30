# ============================================
# SmartLab Auth Server
# ============================================

from flask import Flask, render_template, request, redirect, session, jsonify
from datetime import timedelta, datetime
import uuid

from db import cursor, db
from config import *


# ============================================
# App Setup
# ============================================

app = Flask(__name__)
app.secret_key = SECRET_KEY

app.permanent_session_lifetime = timedelta(minutes=SESSION_TIMEOUT_MINUTES)

# ============================================
# NFC SCAN STORAGE
# ============================================

latest_nfc_uid = None

# ============================================
# Helper Functions
# ============================================

def get_teacher(username):

    cursor.execute(
        """
        SELECT *
        FROM teachers
        WHERE username=%s
        AND status='Active'
        """,
        (username,)
    )

    return cursor.fetchone()

def get_teacher_by_uid(uid):

    cursor.execute(
        """
        SELECT *
        FROM teachers
        WHERE nfc_uid=%s
        AND status='Active'
        """,
        (uid,)
    )

    return cursor.fetchone()

def verify_session_token(teacher_id, token):
    cursor.execute(
        "SELECT session_token FROM teachers WHERE id=%s",
        (teacher_id,)
    )
    row = cursor.fetchone()

    if not row:
        return False

    return row["session_token"] == token


def clear_teacher_session(teacher_id):
    cursor.execute(
        """
        UPDATE teachers
        SET is_logged_in=0,
            session_token=NULL
        WHERE id=%s
        """,
        (teacher_id,)
    )


# ============================================
# LOGIN PAGE
# ============================================

@app.route("/")
def index():
    if "teacher_id" in session:
        return redirect("/dashboard")
    return render_template("login.html")


# ============================================
# LOGIN ACTION
# ============================================

@app.route("/login", methods=["POST"])
def login():

    username = request.form.get("username")
    password = request.form.get("password")

    teacher = get_teacher(username)

    if not teacher:

        cursor.execute(
            """
            SELECT status
            FROM teachers
            WHERE username=%s
            """,
            (username,)
        )

        status = cursor.fetchone()


        if status and status["status"] == "Disabled":

            return render_template(
                "login.html",
                error="Account disabled. Contact administrator."
            )


        return render_template(
            "login.html",
            error="Invalid username"
        )

    if teacher["password"] != password:
        return render_template("login.html", error="Wrong password")

    token = str(uuid.uuid4())

    cursor.execute(
        """
        UPDATE teachers
        SET is_logged_in=1,
            session_token=%s,
            last_login=%s
        WHERE id=%s
        """,
        (token, datetime.now(), teacher["id"])
    )

    session.permanent = True
    session["teacher_id"] = teacher["id"]
    session["username"] = teacher["username"]
    session["full_name"] = teacher["full_name"]
    session["session_token"] = token
    session["login_time"] = datetime.now().strftime("%d/%m/%Y %I:%M:%S %p")

    return redirect("/dashboard")

# ============================================
# RECEIVE NFC UID FROM BRIDGE
# ============================================

@app.route("/nfc_scan", methods=["POST"])
def nfc_scan():

    global latest_nfc_uid


    data = request.get_json(silent=True) or {}


    uid = data.get("uid")


    if not uid:

        return jsonify({
            "status":"error",
            "message":"Missing UID"
        }),400



    latest_nfc_uid = uid.upper()



    return jsonify({

        "status":"success"

    })
    
# ============================================
# CHECK NFC STATUS
# ============================================

@app.route("/nfc_status")
def nfc_status():

    global latest_nfc_uid


    if latest_nfc_uid:


        uid = latest_nfc_uid


        latest_nfc_uid = None


        return jsonify({

            "status":"card_detected",

            "uid":uid

        })


    return jsonify({

        "status":"waiting"

    })
    
# ============================================
# NFC LOGIN
# ============================================

@app.route("/nfc_login", methods=["POST"])
def nfc_login():


    data = request.get_json(silent=True) or {}


    uid = data.get("uid")


    if not uid:

        return jsonify({

            "status":"error",

            "message":"No UID"

        })



    teacher = get_teacher_by_uid(
        uid.upper()
    )


    if not teacher:


        return jsonify({

            "status":"error",

            "message":"Invalid Card"

        })



    token = str(uuid.uuid4())



    cursor.execute(
        """
        UPDATE teachers
        SET
        is_logged_in=1,
        session_token=%s,
        last_login=%s
        WHERE id=%s
        """,
        (
            token,
            datetime.now(),
            teacher["id"]
        )
    )


    db.commit()



    session.permanent=True


    session["teacher_id"]=teacher["id"]

    session["username"]=teacher["username"]

    session["full_name"]=teacher["full_name"]

    session["session_token"]=token

    session["login_time"]=datetime.now().strftime(
        "%d/%m/%Y %I:%M:%S %p"
    )



    return jsonify({

        "status":"success",

        "redirect":
        f"{DASHBOARD_URL}"
        f"?teacher_id={teacher['id']}"
        f"&session_token={token}"
        f"&full_name={teacher['full_name']}"
        f"&login_time={session['login_time']}"

    })
    

# ============================================
# DASHBOARD ACCESS CHECK
# ============================================

@app.route("/dashboard")
def dashboard():

    if "teacher_id" not in session:
        return redirect("/")

    if not verify_session_token(
        session["teacher_id"],
        session["session_token"]
    ):
        session.clear()
        return redirect("/")

    return redirect(
        f"{DASHBOARD_URL}"
        f"?teacher_id={session['teacher_id']}"
        f"&session_token={session['session_token']}"
        f"&full_name={session['full_name']}"
        f"&login_time={session['login_time']}"
    )


# ============================================
# VERIFY SESSION (used by dashboard)
# ============================================

@app.route("/verify_session", methods=["POST"])
def verify_session():

    data = request.get_json(silent=True) or {}

    teacher_id = data.get("teacher_id")
    token = data.get("session_token")

    if not teacher_id or not token:
        return jsonify({"status": "invalid"})

    if verify_session_token(teacher_id, token):
        return jsonify({"status": "valid"})

    return jsonify({"status": "invalid"})


# ============================================
# HEARTBEAT (keeps session alive)
# ============================================

@app.route("/heartbeat", methods=["POST"])
def heartbeat():

    if "teacher_id" not in session:
        return jsonify({"status": "invalid"})

    session.permanent = True

    cursor.execute(
        """
        UPDATE teachers
        SET last_login=%s,
            is_logged_in=1
        WHERE id=%s
        """,
        (datetime.now(), session["teacher_id"])
    )

    return jsonify({"status": "alive"})


# ============================================
# LOGOUT
# ============================================

@app.route("/logout")
def logout():

    if "teacher_id" in session:
        clear_teacher_session(session["teacher_id"])

    session.clear()

    return redirect("/")


# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(e):
    return redirect("/")


@app.errorhandler(500)
def server_error(e):
    return "Server Error", 500


# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":
    print("===================================")
    print(APP_NAME)
    print("Running on:", AUTH_HOST, AUTH_PORT)
    print("===================================")

    app.run(
        host=AUTH_HOST,
        port=AUTH_PORT,
        debug=False
    )