#cat > /protected_app.py << 'EOF'
from flask import Flask, request, jsonify
import jwt

app = Flask(__name__)
SECRET_KEY = "ztna_secret_key_32bytes_long_ok!"

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload, None
    except jwt.ExpiredSignatureError:
        return None, 'Token expired'
    except jwt.InvalidTokenError:
        return None, 'Invalid token'

@app.route('/')
def home():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': 'No token provided'}), 403
    payload, error = verify_token(token)
    if error:
        return jsonify({'error': error}), 401
    return jsonify({'message': f"Welcome {payload['username']}! You have {payload['role']} access."})

@app.route('/public')
def public():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': 'No token provided'}), 403
    payload, error = verify_token(token)
    if error:
        return jsonify({'error': error}), 401
    return jsonify({'message': f"Hello {payload['username']}! You accessed the PUBLIC resource."})

@app.route('/admin')
def admin():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': 'No token provided'}), 403
    payload, error = verify_token(token)
    if error:
        return jsonify({'error': error}), 401
    if payload['role'] != 'admin':
        return jsonify({'error': f"Access denied! You need admin role. Your role: {payload['role']}"}), 403
    return jsonify({'message': f"Welcome {payload['username']}! You accessed the ADMIN resource."})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
#EOF