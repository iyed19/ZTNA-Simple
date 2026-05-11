#cat > /test_ztna.py << 'EOF'
import urllib.request, json

# Step 1: Get token from policy engine
data = json.dumps({'username':'alice','password':'pass123'}).encode()
req = urllib.request.Request('http://127.0.0.1:5000/auth', data=data, headers={'Content-Type':'application/json'}, method='POST')
token = json.loads(urllib.request.urlopen(req).read().decode())['token']
print('Token obtained:', token[:30], '...')

# Step 2: Access protected app with token
req2 = urllib.request.Request('http://192.168.2.2:8000/', headers={'Authorization': token})
print(urllib.request.urlopen(req2).read().decode())
#EOF