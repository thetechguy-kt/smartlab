import serial
import serial.tools.list_ports
import requests
import time


# =====================================
# SmartLab NFC Bridge
# =====================================


AUTH_SERVER = "http://192.168.88.141/nfc_scan"

BAUD_RATE = 9600



# =====================================
# Find Arduino Automatically
# =====================================

def find_arduino():

    ports = serial.tools.list_ports.comports()


    for port in ports:


        description = port.description.lower()


        print(
            "Found:",
            port.device,
            "-",
            port.description
        )


        if (
            "arduino" in description
            or "ch340" in description
            or "usb serial" in description
            or "usb-serial" in description
        ):

            return port.device



    return None





# =====================================
# Connect Arduino
# =====================================

arduino_port = find_arduino()



if arduino_port is None:

    print(
        "ERROR: Arduino not found"
    )

    input(
        "Press Enter to exit..."
    )

    exit()



print()

print(
    "Arduino Connected:",
    arduino_port
)



try:


    arduino = serial.Serial(
        arduino_port,
        BAUD_RATE,
        timeout=1
    )


except Exception as e:


    print(
        "Serial Error:",
        e
    )

    input()

    exit()



time.sleep(2)



print("==============================")

print(
    "SmartLab NFC Bridge Running"
)

print("==============================")





# =====================================
# Main Loop
# =====================================

while True:


    try:


        if arduino.in_waiting:


            data = (
                arduino.readline()
                .decode(
                    errors="ignore"
                )
                .strip()
            )



            if data:


                print(
                    "Received UID:",
                    data
                )



                response = requests.post(

                    AUTH_SERVER,

                    json={
                        "uid":data.upper()
                    },

                    timeout=5

                )



                print(
                    "Server:",
                    response.json()
                )



        time.sleep(0.05)



    except requests.exceptions.RequestException:


        print(
            "Auth Server Offline"
        )


        time.sleep(2)



    except Exception as e:


        print(
            "Bridge Error:",
            e
        )


        time.sleep(2)