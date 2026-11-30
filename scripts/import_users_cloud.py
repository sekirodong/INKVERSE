import json
import psycopg2
import sys
import os

DB_CONFIG = {
    'dbname': 'astryx',
    'user': 'postgres',
    'password': 'password',
    'host': 'localhost',
    'port': '5432'
}

def import_data(json_path):
    print(f"Loading data from {json_path}")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Note: the script expects to be run on the cloud server, inside or outside the container.
    # If run outside the container, it connects to localhost:5432 (mapped port).
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False
        cur = conn.cursor()
        
        print("Connected to PostgreSQL.")

        # 1. Update/Insert users
        print(f"--- Processing {len(data['users'])} records for 'users' table ---")
        for u in data['users']:
            cur.execute("SELECT id FROM users WHERE email = %s OR username = %s", (u['email'], u['username']))
            existing = cur.fetchone()
            
            if existing:
                print(f"Updating user: {u['email']} (id: {existing[0]})")
                cur.execute("""
                    UPDATE users 
                    SET password_hash=%s, is_active=%s, is_verified=%s, is_admin=%s, ink_coins=%s
                    WHERE id=%s
                """, (u['password_hash'], u['is_active'], u['is_verified'], u['is_admin'], u['ink_coins'], existing[0]))
            else:
                print(f"Inserting user: {u['email']}")
                # Only inserting specific critical columns to avoid constraint issues, letting DB handle defaults
                cur.execute("""
                    INSERT INTO users (uid, email, username, password_hash, is_active, is_verified, is_admin, ink_coins, created_at, last_read_announcement_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (u['uid'], u['email'], u['username'], u['password_hash'], u['is_active'], u['is_verified'], u['is_admin'], u['ink_coins'], u['created_at'], u['last_read_announcement_id']))

        # 2. Update/Insert admin_users
        print(f"\n--- Processing {len(data['admin_users'])} records for 'admin_users' table ---")
        for au in data['admin_users']:
            cur.execute("SELECT id FROM admin_users WHERE username = %s OR email = %s", (au['username'], au['email']))
            existing = cur.fetchone()
            
            if existing:
                admin_user_id = existing[0]
                print(f"Updating admin_user: {au['username']} (id: {admin_user_id})")
                cur.execute("""
                    UPDATE admin_users 
                    SET password_hash=%s, is_active=%s, ink_coins=%s, is_deleted=%s
                    WHERE id=%s
                """, (au['password_hash'], au['is_active'], au.get('ink_coins', 0), au.get('is_deleted', 0), admin_user_id))
            else:
                print(f"Inserting admin_user: {au['username']}")
                cur.execute("""
                    INSERT INTO admin_users (username, email, password_hash, is_active, ink_coins, created_at, updated_at, is_deleted)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (au['username'], au['email'], au['password_hash'], au['is_active'], au.get('ink_coins', 0), au['created_at'], au['updated_at'], au.get('is_deleted', 0)))
                admin_user_id = cur.fetchone()[0]

            # 3. Add roles for admin
            if au['username'] == 'admin':
                print(f"Assigning admin_user_roles for admin_user id {admin_user_id}...")
                cur.execute("DELETE FROM admin_user_roles WHERE user_id = %s", (admin_user_id,))
                for role_entry in data['admin_user_roles']:
                    if role_entry['user_id'] == 1: # in the exported JSON, admin had id 1
                        cur.execute("INSERT INTO admin_user_roles (user_id, role_id) VALUES (%s, %s)", (admin_user_id, role_entry['role_id']))

        conn.commit()
        print("\nAll data imported successfully! Transaction committed.")
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        print(f"Error during import: {e}")
        print("Transaction rolled back.")
        sys.exit(1)
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    import_data('users_export.json')
