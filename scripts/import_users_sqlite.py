import json
import sqlite3
import sys

DB_PATH = '/app/instance/data.db'

def import_data(json_path):
    print(f"Loading data from {json_path}")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        print("Connected to SQLite.")

        # 1. Update/Insert users
        print(f"--- Processing {len(data['users'])} records for 'users' table ---")
        for u in data['users']:
            cur.execute("SELECT id FROM users WHERE email = ? OR username = ?", (u['email'], u['username']))
            existing = cur.fetchone()
            
            if existing:
                print(f"Updating user: {u['email']} (id: {existing[0]})")
                cur.execute("""
                    UPDATE users 
                    SET password_hash=?, is_active=?, is_verified=?, is_admin=?, ink_coins=?
                    WHERE id=?
                """, (u['password_hash'], u['is_active'], u['is_verified'], u['is_admin'], u['ink_coins'], existing[0]))
            else:
                print(f"Inserting user: {u['email']}")
                cur.execute("""
                    INSERT INTO users (uid, email, username, password_hash, is_active, is_verified, is_admin, ink_coins, created_at, last_read_announcement_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (u['uid'], u['email'], u['username'], u['password_hash'], u['is_active'], u['is_verified'], u['is_admin'], u['ink_coins'], u['created_at'], u['last_read_announcement_id']))

        # 2. Update/Insert admin_users
        print(f"\n--- Processing {len(data['admin_users'])} records for 'admin_users' table ---")
        for au in data['admin_users']:
            cur.execute("SELECT id FROM admin_users WHERE username = ? OR email = ?", (au['username'], au['email']))
            existing = cur.fetchone()
            
            if existing:
                admin_user_id = existing[0]
                print(f"Updating admin_user: {au['username']} (id: {admin_user_id})")
                cur.execute("""
                    UPDATE admin_users 
                    SET password_hash=?, is_active=?, ink_coins=?, is_deleted=?
                    WHERE id=?
                """, (au['password_hash'], au['is_active'], au.get('ink_coins', 0), au.get('is_deleted', 0), admin_user_id))
            else:
                print(f"Inserting admin_user: {au['username']}")
                cur.execute("""
                    INSERT INTO admin_users (username, email, password_hash, is_active, ink_coins, created_at, updated_at, is_deleted)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (au['username'], au['email'], au['password_hash'], au['is_active'], au.get('ink_coins', 0), au['created_at'], au['updated_at'], au.get('is_deleted', 0)))
                
                cur.execute("SELECT id FROM admin_users WHERE username = ?", (au['username'],))
                admin_user_id = cur.fetchone()[0]

            # 3. Add roles for admin
            if au['username'] == 'admin':
                print(f"Assigning admin_user_roles for admin_user id {admin_user_id}...")
                cur.execute("DELETE FROM admin_user_roles WHERE user_id = ?", (admin_user_id,))
                for role_entry in data['admin_user_roles']:
                    if role_entry['user_id'] == 1: # in the exported JSON, admin had id 1
                        cur.execute("INSERT INTO admin_user_roles (user_id, role_id) VALUES (?, ?)", (admin_user_id, role_entry['role_id']))

        conn.commit()
        print("\nAll data imported successfully! Transaction committed.")
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        print(f"Error during import: {e}")
        print("Transaction rolled back.")
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    import_data('/app/users_export.json')
