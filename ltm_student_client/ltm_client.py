import cv2
import numpy as np
import pyautogui
import requests
import socket
import time

SERVER="http://192.168.88.141:5001/upload"
PC=socket.gethostname()
FPS=10

print("[LTM]",PC)

while True:
    img=pyautogui.screenshot()
    frame=cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)
    ok,buf=cv2.imencode(".jpg",frame,[int(cv2.IMWRITE_JPEG_QUALITY),70])
    if ok:
        try:
            requests.post(
                SERVER,
                files={"frame":("frame.jpg",buf.tobytes(),"image/jpeg")},
                data={"pc":PC},
                timeout=2
            )
        except Exception as e:
            print("[LTM]",e)
    time.sleep(1/FPS)
