import sqlite3
import sys

DB_PATH = '/app/instance/data.db'

try:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Check what user ID 'admin' actually has
    cur.execute("SELECT id FROM admin_users WHERE username = 'admin'")
    admin_res = cur.fetchone()
    if not admin_res:
        print("Error: admin user not found!")
        sys.exit(1)
        
    admin_id = admin_res[0]
    print(f"Admin user ID is: {admin_id}")
    
    # 1 is Super Admin role
    super_admin_role_id = 1
    
    # Clear existing roles to be safe
    cur.execute("DELETE FROM admin_user_roles WHERE user_id = ?", (admin_id,))
    
    # Insert new role
    cur.execute("INSERT INTO admin_user_roles (user_id, role_id) VALUES (?, ?)", (admin_id, super_admin_role_id))
    
    conn.commit()
    print("Successfully mapped 'admin' user to 'Super Admin' role in database!")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals():
        conn.close()
