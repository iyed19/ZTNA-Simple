#cat > /test_blacklist.py << 'EOF'
import urllib.request, json

POLICY_ENGINE = 'http://192.168.3.1:5000'
PROTECTED_APP = 'http://192.168.2.2:8000'

# Step 1: Get token
print("=== Blacklist Test ===")
data = json.dumps({'username':'alice','password':'pass123'}).encode()
req = urllib.request.Request(f'{POLICY_ENGINE}/auth', data=data, headers={'Content-Type':'application/json'}, method='POST')
token = json.loads(urllib.request.urlopen(req).read().decode())['token']
print(f"Token obtained: {token[:30]}...")

# Step 2: Access before logout
print("\n[Test 1] Accessing BEFORE logout...")
try:
    req2 = urllib.request.Request(f'{PROTECTED_APP}/public', headers={'Authorization': token})
    print("ACCESS GRANTED:", json.loads(urllib.request.urlopen(req2).read().decode())['message'])
except urllib.error.HTTPError as e:
    print("ACCESS DENIED:", json.loads(e.read().decode())['error'])

# Step 3: Logout
print("\nLogging out...")
data = json.dumps({'token': token}).encode()
req3 = urllib.request.Request(f'{POLICY_ENGINE}/logout', data=data, headers={'Content-Type':'application/json'}, method='POST')
print(json.loads(urllib.request.urlopen(req3).read().decode())['message'])

# Step 4: Access after logout with same token
print("\n[Test 2] Accessing AFTER logout with same token...")
try:
    req4 = urllib.request.Request(f'{PROTECTED_APP}/public', headers={'Authorization': token})
    print("ACCESS GRANTED:", json.loads(urllib.request.urlopen(req4).read().decode())['message'])
except urllib.error.HTTPError as e:
    print("ACCESS DENIED:", json.loads(e.read().decode())['error'])
#EOF