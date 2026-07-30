# ============================================
# SmartLab Student Space Client
# ============================================

import os
import subprocess

from config import (
    SERVER_IP,
    SHARE_NAME,
    DRIVE_LETTER
)


# ============================================
# Connect Drive
# ============================================

def connect_drive(student_id, password):

    try:

        # Remove existing mapping of our drive only
        disconnect_drive()

        remote_path = (
            f"\\\\{SERVER_IP}\\{SHARE_NAME}\\{student_id}"
        )

        command = [
            "net",
            "use",
            DRIVE_LETTER,
            remote_path,
            password,
            f"/user:{SERVER_IP}\\{student_id}",
            "/persistent:no"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            shell=True
        )

        if result.returncode != 0:

            error = result.stdout + result.stderr

            if "System error 5" in error:
                return (
                    False,
                    "Access denied.\n\nInvalid username or password."
                )

            elif "System error 53" in error:
                return (
                    False,
                    "Server not found."
                )

            elif "System error 67" in error:
                return (
                    False,
                    "Shared folder not found."
                )

            elif "System error 85" in error:
                return (
                    False,
                    "Drive letter is already in use."
                )

            else:
                return (
                    False,
                    error.strip()
                )

        return (
            True,
            "Connected"
        )

    except Exception as e:

        return (
            False,
            str(e)
        )


# ============================================
# Disconnect
# ============================================

def disconnect_drive():

    subprocess.run(
        [
            "net",
            "use",
            DRIVE_LETTER,
            "/delete",
            "/y"
        ],
        capture_output=True,
        text=True,
        shell=True
    )
# ============================================
# Connection Detection
# ============================================


# ============================================
# Check if Drive is Connected
# ============================================

def is_connected():

    try:

        result = subprocess.run(
            [
                "net",
                "use",
                DRIVE_LETTER
            ],
            capture_output=True,
            text=True,
            shell=True
        )

        output = (
            result.stdout +
            result.stderr
        )

        if DRIVE_LETTER in output and "OK" in output:
            return True

        return False


    except Exception:

        return False



# ============================================
# Get Connected Student
# ============================================

def get_connected_student():

    try:

        result = subprocess.run(
            [
                "net",
                "use",
                DRIVE_LETTER
            ],
            capture_output=True,
            text=True,
            shell=True
        )


        output = result.stdout


        # Example:
        #
        # S:   \\192.168.88.149\Students\26290
        #
        # Extract the student folder


        if "\\Students\\" in output:

            path = output.split(
                "\\Students\\"
            )[1]


            student = path.split()[0]


            student = student.strip(
                "\\"
            )


            return student


        return ""


    except Exception:

        return ""



# ============================================
# Get Remote Path
# ============================================

def get_remote_path():

    try:

        result = subprocess.run(
            [
                "net",
                "use",
                DRIVE_LETTER
            ],
            capture_output=True,
            text=True,
            shell=True
        )

        output = result.stdout


        if "\\\\" in output:

            start = output.find(
                "\\\\"
            )


            path = output[start:]

            path = path.split()[0]

            return path.strip()


        return ""


    except Exception:

        return ""