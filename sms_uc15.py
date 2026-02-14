import serial
import time

def send_sms(phone, message):
    try:
        ser = serial.Serial("COM10", 115200, timeout=5)
        time.sleep(0.2)

        def cmd(c):
            ser.write((c + "\r").encode())
            time.sleep(0.2)

        cmd("AT")
        cmd("AT+CMGF=1")              # Text mode
        cmd('AT+CSCS="GSM"')          # English only
        cmd(f'AT+CMGS="{phone}"')

        ser.write(message.encode() + b"\x1A")  # Ctrl+Z
        time.sleep(1)

        ser.close()
        return True

    except Exception as e:
        print("SMS ERROR:", e)
        return False