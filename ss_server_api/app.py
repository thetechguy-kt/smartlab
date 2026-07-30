# ============================================
# SmartLab Student Space
# Student Quota API Server
# app.py
# ============================================

from flask import Flask, jsonify
import subprocess
import sys


# ============================================
# App Setup
# ============================================

app = Flask(__name__)


# ============================================
# Configuration
# ============================================

STUDENT_FOLDER = r"E:\Students"


# ============================================
# Get Quota
# ============================================

def get_student_quota(student_id):

    folder = rf"{STUDENT_FOLDER}\{student_id}"


    powershell = f"""
    $quota = Get-FsrmQuota -Path '{folder}'

    $used = $quota.Usage
    $limit = $quota.Size

    Write-Output "$used|$limit"
    """


    result = subprocess.run(
        [
            "powershell",
            "-Command",
            powershell
        ],
        capture_output=True,
        text=True
    )


    output = result.stdout.strip()


    if "|" not in output:

        return None


    used, limit = output.split("|")


    used = int(used)
    limit = int(limit)


    used_gb = used / (1024 ** 3)
    total_gb = limit / (1024 ** 3)

    free_gb = total_gb - used_gb


    return {

        "student": student_id,

        "used_gb": round(
            used_gb,
            2
        ),

        "free_gb": round(
            free_gb,
            2
        ),

        "total_gb": round(
            total_gb,
            2
        ),

        "percent": round(
            (used_gb / total_gb) * 100,
            2
        )

    }



# ============================================
# API Route
# ============================================

@app.route("/quota/<student_id>")
def quota(student_id):

    data = get_student_quota(
        student_id
    )


    if data is None:

        return jsonify({

            "error":
            "Quota not found"

        }), 404


    return jsonify(data)



# ============================================
# Health Check
# ============================================

@app.route("/")
def home():

    return jsonify({

        "status":
        "Student Quota API Running"

    })



# ============================================
# Start Server
# ============================================

if __name__ == "__main__":

    print("=" * 50)
    print("SmartLab Student Quota API")
    print("Running on port 5005")
    print("=" * 50)


    app.run(
        host="0.0.0.0",
        port=5005
    )