import sqlite3
import json
import datetime

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        val = row[idx]
        if isinstance(val, bytes):
            val = val.decode('utf-8', 'ignore')
        if isinstance(val, datetime.datetime):
            val = val.isoformat()
        d[col[0]] = val
    return d

db_path = r'D:\AI\AI\AstrBot\Astrbot_data\sqlite\data.db'
conn = sqlite3.connect(db_path)
conn.row_factory = dict_factory
cur = conn.cursor()

result = {
    'users': [],
    'admin_users': [],
    'admin_user_roles': []
}

# 1. Fetch users
cur.execute("SELECT * FROM users WHERE email='1079442879@qq.com' OR username='admin' OR email LIKE '%admin%'")
users = cur.fetchall()
result['users'] = users

user_ids = [str(u['id']) for u in users]

if user_ids:
    ids_str = ','.join(user_ids)
    
    # 2. Fetch admin_users
    try:
        cur.execute(f"SELECT * FROM admin_users WHERE username='admin' OR email='1079442879@qq.com'")
        admin_users = cur.fetchall()
        result['admin_users'] = admin_users
        
        # Merge admin user IDs
        admin_ids = [str(a['id']) for a in admin_users]
        if admin_ids:
            # 3. Fetch admin roles
            admin_ids_str = ','.join(admin_ids)
            cur.execute(f"SELECT * FROM admin_user_roles WHERE user_id IN ({admin_ids_str})")
            result['admin_user_roles'] = cur.fetchall()
    except Exception as e:
        print(f"Error fetching admin context: {e}")

# Save to file
with open(r'D:\AI\AI\AstrBot\scripts\users_export.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2, default=str)

print("Export successful. Data saved to users_export.json")
conn.close()
