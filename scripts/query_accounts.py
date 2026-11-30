import sqlite3
import json

db = r'D:\AI\AI\AstrBot\Astrbot_data\sqlite\data.db'
conn = sqlite3.connect(db)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# 1. 查看所有表
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print('=== Tables ===')
print(tables)

# 2. 查询 users 表
cur.execute("SELECT * FROM users WHERE email='1079442879@qq.com'")
rows = cur.fetchall()
print('\n=== users (1079442879@qq.com) ===')
for row in rows:
    print(dict(row))

# 3. 查询 admin 账户 (users表 + admin_users表)
cur.execute("SELECT * FROM users WHERE username='admin' OR email LIKE '%admin%'")
rows = cur.fetchall()
print('\n=== users (admin) ===')
for row in rows:
    print(dict(row))

# 4. 查询 admin_users 表
try:
    cur.execute("SELECT * FROM admin_users")
    rows = cur.fetchall()
    print('\n=== admin_users ===')
    for row in rows:
        print(dict(row))
except Exception as e:
    print(f'admin_users error: {e}')

# 5. 查询墨币账户
try:
    cur.execute("SELECT * FROM ink_coin_accounts WHERE user_id IN (SELECT id FROM users WHERE email='1079442879@qq.com')")
    rows = cur.fetchall()
    print('\n=== ink_coin_accounts (1079442879@qq.com) ===')
    for row in rows:
        print(dict(row))
except Exception as e:
    print(f'ink_coins error: {e}')

# 6. 查 admin 角色
try:
    cur.execute("SELECT * FROM roles")
    rows = cur.fetchall()
    print('\n=== roles ===')
    for row in rows:
        print(dict(row))
except Exception as e:
    print(f'roles error: {e}')

try:
    cur.execute("SELECT * FROM admin_user_roles")
    rows = cur.fetchall()
    print('\n=== admin_user_roles ===')
    for row in rows:
        print(dict(row))
except Exception as e:
    print(f'admin_user_roles error: {e}')

conn.close()
