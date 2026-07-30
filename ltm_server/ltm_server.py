
# Placeholder full ltm_server.py scaffold for live-view phase.
# NOTE: This is a complete runnable scaffold that serves the LTM page,
# accepts uploads, exposes status, and MJPEG streams.

import threading
import os
import time
from datetime import datetime
import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)


RECORD_FPS = 25

writers = {}

session_folder = None


session_active=False
latest_frames={}
locks={}

import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_DIR = os.path.join(CURRENT_DIR, "LTM-Recordings")

os.makedirs(BASE_DIR, exist_ok=True)

print("=" * 60)
print("Current Working Directory :", os.getcwd())
print("Server File Directory     :", CURRENT_DIR)
print("Recording Base Folder     :", BASE_DIR)
print("=" * 60)


@app.route("/")
def index():
    return render_template("ltm.html")

@app.post("/start")
def start():

    global session_active
    global session_folder

    session_folder = create_session_folder()

    session_active = True

    print(f"[LTM] Session Started")

    print(f"[LTM] Recording Folder : {session_folder}")

    return jsonify(status="started")
    
@app.post("/stop")
def stop():

    global session_active

    session_active = False

    print("[LTM] Stopping recording...")

    for writer in writers.values():
        try:
            writer.release()
        except:
            pass

    writers.clear()

    print("[LTM] All recordings saved.")

    return jsonify(status="stopped")

@app.post("/upload")
def upload():

    if not session_active:
        return jsonify(status="inactive")

    pc = request.form.get("pc", "UNKNOWN")

    data = request.files["frame"].read()

    arr = np.frombuffer(data, np.uint8)

    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)

    if frame is None:
        return jsonify(error="bad frame"), 400

    locks.setdefault(pc, threading.Lock())

    with locks[pc]:

        latest_frames[pc] = frame

        if pc not in writers:

            h, w = frame.shape[:2]

            filename = os.path.join(
                session_folder,
                f"{pc}.avi"
            )

            fourcc = cv2.VideoWriter_fourcc(*"XVID")

            writer = cv2.VideoWriter(
                filename,
                fourcc,
                RECORD_FPS,
                (w, h)
            )

            if writer.isOpened():

                writers[pc] = writer

                print(f"[LTM] Recording Started : {pc}")

                print(f"[LTM] File : {filename}")

            else:

                print(f"[LTM] ERROR : Cannot create VideoWriter for {pc}")

        if pc in writers:

            writers[pc].write(frame)

    return jsonify(status="ok")

def gen(pc):
    while True:
        if not session_active:
            time.sleep(0.1); continue
        frame=None
        if pc in latest_frames:
            with locks[pc]:
                frame=latest_frames[pc].copy()
        if frame is None:
            time.sleep(0.05); continue
        ok,buf=cv2.imencode(".jpg",frame,[int(cv2.IMWRITE_JPEG_QUALITY),70])
        if not ok:
            continue
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+buf.tobytes()+b'\r\n')

@app.get("/stream/<pc>")
def stream(pc):
    return Response(gen(pc),mimetype="multipart/x-mixed-replace; boundary=frame")

@app.get("/status")
def status():
    return jsonify(active=session_active,clients=sorted(latest_frames.keys()))
    
def create_session_folder():
    now = datetime.now()

    date_folder = now.strftime("%Y-%m-%d")
    time_folder = now.strftime("%I-%M-%S_%p")

    folder = os.path.join(
        BASE_DIR,
        date_folder,
        f"CLASS_{date_folder}_{time_folder}"
    )

    os.makedirs(folder, exist_ok=True)

    return folder

# ==========================================================
# RECORDING THREAD
# ==========================================================

recording_thread = None
recording_running = False

TARGET_RECORD_FPS = 25
FRAME_TIME = 1.0 / TARGET_RECORD_FPS


def recording_worker():

    global recording_running

    while recording_running:

        start_time = time.perf_counter()

        for pc in list(latest_frames.keys()):

            if pc not in locks:
                continue

            with locks[pc]:

                if pc not in latest_frames:
                    continue

                frame = latest_frames[pc].copy()

            # ---------------------------------------------
            # Create VideoWriter once
            # ---------------------------------------------

            if pc not in writers:

                h, w = frame.shape[:2]

                filename = os.path.join(
                    session_folder,
                    f"{pc}.avi"
                )

                fourcc = cv2.VideoWriter_fourcc(*"MJPG")

                writer = cv2.VideoWriter(
                    filename,
                    fourcc,
                    TARGET_RECORD_FPS,
                    (w, h)
                )

                if writer.isOpened():

                    writers[pc] = writer

                    print(f"[LTM] Recording Started : {pc}")

                    print(f"[LTM] File : {filename}")

                else:

                    print(f"[LTM] Failed creating writer for {pc}")

                    continue

            # ---------------------------------------------
            # Write exactly one frame every 1/25 sec
            # ---------------------------------------------

            writers[pc].write(frame)

        elapsed = time.perf_counter() - start_time

        sleep_time = FRAME_TIME - elapsed

        if sleep_time > 0:
            time.sleep(sleep_time)

    print("[LTM] Recording thread stopped.")

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5001,debug=True,threaded=True)
