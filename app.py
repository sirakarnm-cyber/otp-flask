from flask import Flask, request, jsonify
from flask_mail import Mail, Message
import mysql.connector
import random
from datetime import datetime, timedelta

# ถ้าใช้ UC15 จริง ให้ import ตัวนี้
from sms_uc15 import send_sms

app = Flask(__name__)
# =========================
# MODE SETTING
# =========================
USE_SMS = False   # True = ใช้บอร์ด / False = ใช้อีเมลแทน

# =========================
# CONFIG DATABASE
# =========================
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "otp_system"
}
# =========================
# EMAIL CONFIG
# =========================
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'sirakarn.m@rmutsvmail.com'
app.config['MAIL_PASSWORD'] = 'fvdi frrs fylz zkhx'
app.config['MAIL_DEFAULT_SENDER'] = '2FA system,sirakarn.m@rmutsvmail.com'

mail = Mail(app)
# =========================
# FUNCTION : SEND EMAIL
# =========================
def send_email(email, otp):
    try:
        msg = Message(
            subject="Your OTP Code",
            recipients=[email],
            body=f"""
            OTP Verification

            Your one-time password is: {otp}

            This code will expire in 5 minutes.
            If you did not request this, please ignore this email.

            Thank you.
            """
        )
        mail.send(msg)
        return True
    except Exception as e:
        print("EMAIL ERROR:", e)
        return False

# =========================
# DB CONNECTION
# =========================
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# =========================
# API : SEND OTP
# =========================
@app.route("/send_otp", methods=["POST"])
def send_otp():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid json"}), 400
    phone = data.get("phone")
    email = data.get("email")

    if not phone:
        return jsonify({"error": "phone missing"}), 400

    otp = random.randint(100000, 999999)
    expire_at = datetime.now() + timedelta(minutes=5)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO otp_logs (phone, email ,otp, expire_at) VALUES (%s,%s,%s,%s)",
        (phone, email , otp, expire_at)
    )
    conn.commit()
    conn.close()

    # =========================
    # SEND OTP
    # =========================
    if USE_SMS:
        print("Mode: SMS")
        ok = send_sms(phone, f"Your OTP is {otp}")
        if not ok:
            return jsonify({"error": "sms failed"}), 500
    else:
        print("Mode: EMAIL")
        if email:
            ok = send_email(email, otp)
            if not ok:
                return jsonify({"error": "email failed"}), 500
        else:
            return jsonify({"error": "email missing"}), 400

    return jsonify({"status": "ok"})


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )