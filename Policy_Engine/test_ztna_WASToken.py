#cat > /test_ztna_WASToken.py << 'EOF'
import urllib.request, json

PROTECTED_APP = 'http://192.168.2.2:8000'

# Read saved token
try:
    with open('/token.txt', 'r') as f:
        token = f.read().strip()
    print('Using saved token:', token[:30], '...')
except:
    print('No token found! Run test_ztna_saveToken.py first.')
    exit()

# Try to access protected app with saved token
try:
    req = urllib.request.Request(PROTECTED_APP, headers={'Authorization': token})
    response = urllib.request.urlopen(req)
    print('ACCESS GRANTED:', response.read().decode())
except urllib.error.HTTPError as e:
    error = json.loads(e.read().decode())
    print('ACCESS DENIED: TOKEN EXPIRED -', error['error'])
#EOF