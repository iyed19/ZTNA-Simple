#cat > /test_ztna_saveToken.py << 'EOF'
import urllib.request, json

POLICY_ENGINE = 'http://192.168.3.1:5000'
PROTECTED_APP = 'http://192.168.2.2:8000'

# Step 1: Get token from policy engine
print("=== ZTNA Login ===")
data = json.dumps({'username':'alice','password':'pass123'}).encode()
req = urllib.request.Request(f'{POLICY_ENGINE}/auth', data=data, headers={'Content-Type':'application/json'}, method='POST')
token = json.loads(urllib.request.urlopen(req).read().decode())['token']
print('Token obtained:', token[:30], '...')
print('Token expires in 90 seconds!')

# Save token locally on client-pc
with open('/token.txt', 'w') as f:
    f.write(token)
print('Token saved to /token.txt')

# Step 2: Access protected app immediately with token
print("\nAccessing protected resource...")
req2 = urllib.request.Request(PROTECTED_APP, headers={'Authorization': token})
print(urllib.request.urlopen(req2).read().decode())
#EOF