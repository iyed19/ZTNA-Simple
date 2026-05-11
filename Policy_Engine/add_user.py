#cat > /add_user.py << 'EOF'
import sqlite3

print("=== Add New User ===")
username = input("Username: ")
password = input("Password: ")
role = input("Role (admin/user): ")

if role not in ['admin', 'user']:
    print("Invalid role! Must be 'admin' or 'user'")
    exit()

conn = sqlite3.connect('/users.db')
c = conn.cursor()
c.execute("SELECT username FROM users WHERE username=?", (username,))
if c.fetchone():
    print(f"User '{username}' already exists!")
else:
    c.execute("INSERT INTO users VALUES (?,?,?)", (username, password, role))
    conn.commit()
    print(f"User '{username}' added successfully with role '{role}'!")

conn.close()

# Show all users
print("\n=== Current Users ===")
conn = sqlite3.connect('/users.db')
c = conn.cursor()
for row in conn.execute("SELECT username, role FROM users").fetchall():
    print(f"  {row[0]} - {row[1]}")
conn.close()
#EOF