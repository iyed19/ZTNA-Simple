#cat > /check_logs.py << 'EOF'
import urllib.request, json

response = urllib.request.urlopen('http://127.0.0.1:5000/logs')
logs = json.loads(response.read().decode())
print("\n=== AUDIT LOGS ===")
for log in logs:
    print(f"{log['timestamp']} | {log['username']} | {log['ip']} | {log['action']} | {log['result']}")
#EOF