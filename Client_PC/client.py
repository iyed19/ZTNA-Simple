#cat > /client.py << 'EOF'
import urllib.request, json, getpass

POLICY_ENGINE = 'http://192.168.3.1:5000'
PROTECTED_APP = 'http://192.168.2.2:8000'

print("=== ZTNA Client ===")
username = input("Username: ")
password = getpass.getpass("Password: ")

# Step 1: Authenticate with policy engine
print("\nContacting policy engine...")
try:
    data = json.dumps({'username': username, 'password': password}).encode()
    req = urllib.request.Request(f'{POLICY_ENGINE}/auth', data=data, headers={'Content-Type': 'application/json'}, method='POST')
    response = json.loads(urllib.request.urlopen(req).read().decode())
    print(response['message'])
except urllib.error.HTTPError as e:
    print("Authentication FAILED:", json.loads(e.read().decode())['error'])
    exit()

# Step 2: Enter OTP
print("\n[MFA] Check the policy engine console for your OTP.")
otp = input("Enter OTP: ")

try:
    data = json.dumps({'username': username, 'otp': otp}).encode()
    req = urllib.request.Request(f'{POLICY_ENGINE}/verify-otp', data=data, headers={'Content-Type': 'application/json'}, method='POST')
    response = json.loads(urllib.request.urlopen(req).read().decode())
    token = response['token']
    print("MFA successful! Token received.")
    print(f"Token: {token[:30]}...")
    print("Note: Token expires in 90 seconds!")
except urllib.error.HTTPError as e:
    print("MFA FAILED:", json.loads(e.read().decode())['error'])
    exit()

# Step 3: Menu
while True:
    print("\nWhat do you want to do?")
    print("1. Access /public")
    print("2. Access /admin")
    print("3. Logout (blacklist token)")
    print("4. Exit")
    choice = input("Choose (1-4): ")

    if choice == '1':
        try:
            req2 = urllib.request.Request(f'{PROTECTED_APP}/public', headers={'Authorization': token})
            print("ACCESS GRANTED:", json.loads(urllib.request.urlopen(req2).read().decode())['message'])
        except urllib.error.HTTPError as e:
            print("ACCESS DENIED:", json.loads(e.read().decode())['error'])

    elif choice == '2':
        try:
            req2 = urllib.request.Request(f'{PROTECTED_APP}/admin', headers={'Authorization': token})
            print("ACCESS GRANTED:", json.loads(urllib.request.urlopen(req2).read().decode())['message'])
        except urllib.error.HTTPError as e:
            print("ACCESS DENIED:", json.loads(e.read().decode())['error'])

    elif choice == '3':
        try:
            data = json.dumps({'token': token}).encode()
            req2 = urllib.request.Request(f'{POLICY_ENGINE}/logout', data=data, headers={'Content-Type': 'application/json'}, method='POST')
            print(json.loads(urllib.request.urlopen(req2).read().decode())['message'])
            print("You are now logged out. Token is blacklisted.")
            break
        except urllib.error.HTTPError as e:
            print("Logout FAILED:", json.loads(e.read().decode())['error'])

    elif choice == '4':
        print("Exiting without logout. Token still valid until expiry.")
        break
    else:
        print("Invalid choice!")
#EOF