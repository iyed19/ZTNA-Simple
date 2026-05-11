#cat > /test_wrong.py << 'EOF'
import urllib.request, json

data = json.dumps({'username':'alice','password':'wrongpassword'}).encode()
req = urllib.request.Request('http://127.0.0.1:5000/auth', data=data, headers={'Content-Type':'application/json'}, method='POST')
try:
    urllib.request.urlopen(req)
except urllib.error.HTTPError as e:
    print('Access DENIED:', e.code, e.reason)
    print(e.read().decode())
#EOF