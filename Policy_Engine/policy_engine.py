#cat > /policy_engine.py << 'EOF'
from flask import Flask, request, jsonify
import jwt
import datetime
import sqlite3
import random

app = Flask(__name__)
SECRET_KEY = "ztna_secret_key_32bytes_long_ok!"

# Temporary OTP storage {username: (otp, expiry_time)}
otp_store = {}

def init_db():
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT, password TEXT, role TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS audit_log
                 (timestamp TEXT, username TEXT, ip TEXT, action TEXT, result TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS blacklist
                 (token TEXT, username TEXT, blacklisted_at TEXT)''')
    c.execute("INSERT OR IGNORE INTO users VALUES ('alice', 'pass123', 'admin')")
    c.execute("INSERT OR IGNORE INTO users VALUES ('bob', 'pass456', 'user')")
    conn.commit()
    conn.close()

def log_event(username, ip, action, result):
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO audit_log VALUES (?,?,?,?,?)", (timestamp, username, ip, action, result))
    conn.commit()
    conn.close()
    print(f"[AUDIT] {timestamp} | {username} | {ip} | {action} | {result}")

def is_blacklisted(token):
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    c.execute("SELECT token FROM blacklist WHERE token=?", (token,))
    result = c.fetchone()
    conn.close()
    return result is not None

@app.route('/auth', methods=['POST'])
def auth():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    ip = request.remote_addr
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    if user:
        # Generate OTP
        otp = str(random.randint(100000, 999999))
        expiry = datetime.datetime.utcnow() + datetime.timedelta(seconds=60)
        otp_store[username] = (otp, expiry)
        print(f"\n[MFA] OTP for {username}: {otp} (expires in 60 seconds)\n")
        log_event(username, ip, 'AUTH', 'SUCCESS - OTP sent')
        return jsonify({'message': 'OTP sent. Please verify.'})
    log_event(username, ip, 'AUTH', 'FAILED - invalid credentials')
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    username = data.get('username')
    otp = data.get('otp')
    ip = request.remote_addr
    if username not in otp_store:
        log_event(username, ip, 'MFA', 'FAILED - no OTP requested')
        return jsonify({'error': 'No OTP found. Login first.'}), 401
    stored_otp, expiry = otp_store[username]
    if datetime.datetime.utcnow() > expiry:
        del otp_store[username]
        log_event(username, ip, 'MFA', 'FAILED - OTP expired')
        return jsonify({'error': 'OTP expired. Login again.'}), 401
    if otp != stored_otp:
        log_event(username, ip, 'MFA', 'FAILED - wrong OTP')
        return jsonify({'error': 'Wrong OTP!'}), 401
    # OTP correct - issue token
    del otp_store[username]
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()
    token = jwt.encode({
        'username': username,
        'role': user[0],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=90)
    }, SECRET_KEY, algorithm='HS256')
    log_event(username, ip, 'MFA', 'SUCCESS - token issued')
    return jsonify({'token': token})

@app.route('/logout', methods=['POST'])
def logout():
    token = request.json.get('token')
    ip = request.remote_addr
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        username = payload['username']
        conn = sqlite3.connect('/users.db')
        c = conn.cursor()
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO blacklist VALUES (?,?,?)", (token, username, timestamp))
        conn.commit()
        conn.close()
        log_event(username, ip, 'LOGOUT', 'Token blacklisted')
        return jsonify({'message': f"User {username} logged out successfully. Token blacklisted."})
    except jwt.ExpiredSignatureError:
        return jsonify({'error': 'Token already expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': 'Invalid token'}), 401

@app.route('/verify', methods=['POST'])
def verify():
    token = request.json.get('token')
    ip = request.remote_addr
    if is_blacklisted(token):
        log_event('unknown', ip, 'VERIFY', 'FAILED - token blacklisted')
        return jsonify({'valid': False, 'error': 'Token has been blacklisted'}), 401
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        log_event(payload['username'], ip, 'VERIFY', 'SUCCESS')
        return jsonify({'valid': True, 'username': payload['username'], 'role': payload['role']})
    except jwt.ExpiredSignatureError:
        log_event('unknown', ip, 'VERIFY', 'FAILED - token expired')
        return jsonify({'valid': False, 'error': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        log_event('unknown', ip, 'VERIFY', 'FAILED - invalid token')
        return jsonify({'valid': False, 'error': 'Invalid token'}), 401

@app.route('/logs', methods=['GET'])
def logs():
    conn = sqlite3.connect('/users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()
    result = [{'timestamp': r[0], 'username': r[1], 'ip': r[2], 'action': r[3], 'result': r[4]} for r in rows]
    return jsonify(result)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
#EOF