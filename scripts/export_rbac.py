import sqlite3
import json

def dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

db_path = r'D:\AI\AI\AstrBot\Astrbot_data\sqlite\data.db'
conn = sqlite3.connect(db_path)
conn.row_factory = dict_factory
cur = conn.cursor()

result = {}
try:
    cur.execute("SELECT * FROM admin_roles")
    result['admin_roles'] = cur.fetchall()
    
    cur.execute("SELECT * FROM admin_permissions")
    result['admin_permissions'] = cur.fetchall()
    
    cur.execute("SELECT * FROM admin_role_permissions")
    result['admin_role_permissions'] = cur.fetchall()
    
    with open(r'D:\AI\AI\AstrBot\scripts\rbac_export.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, default=str)
    
    print("RBAC export successful. Data saved to rbac_export.json")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
