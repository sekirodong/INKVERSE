import sqlite3
import pprint

DB_PATH = '/app/instance/data.db'

def dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

def audit_remote_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cur = conn.cursor()
    
    print("\n" + "="*50)
    print("📋 ADMIN USERS AUDIT")
    print("="*50)
    
    cur.execute("SELECT id, username, email, is_active FROM admin_users")
    admin_users = cur.fetchall()
    
    for au in admin_users:
        print(f"\n👤 USER: {au['username']} (ID: {au['id']}) - Email: {au['email']} - Active: {au['is_active']}")
        
        # Get roles
        cur.execute('''
            SELECT r.id, r.name 
            FROM admin_roles r
            JOIN admin_user_roles aur ON r.id = aur.role_id
            WHERE aur.user_id = ?
        ''', (au['id'],))
        roles = cur.fetchall()
        
        if not roles:
            print("  ❌ WARNING: User has NO roles assigned!")
            continue
            
        for role in roles:
            print(f"  🔰 ROLE: {role['name']} (ID: {role['id']})")
            
            # Get permissions for this role
            cur.execute('''
                SELECT p.code, p.name
                FROM admin_permissions p
                JOIN admin_role_permissions arp ON p.id = arp.permission_id
                WHERE arp.role_id = ?
            ''', (role['id'],))
            permissions = cur.fetchall()
            
            if not permissions:
                print("    ❌ WARNING: Role has NO permissions assigned!")
            else:
                print(f"    🔑 PERMISSIONS ({len(permissions)}):")
                codes = [p['code'] for p in permissions]
                # Print them grouped nicely
                for i in range(0, len(codes), 5):
                    print("      " + ", ".join(codes[i:i+5]))

    print("\n" + "="*50)
    print("🔍 ORPHANED CHECKS")
    print("="*50)
    
    # Check if there are any roles that have permissions but no users
    cur.execute("SELECT id, name FROM admin_roles")
    all_roles = cur.fetchall()
    for role in all_roles:
        cur.execute("SELECT COUNT(*) as c FROM admin_user_roles WHERE role_id = ?", (role['id'],))
        count = cur.fetchone()['c']
        if count == 0:
            print(f"⚠️  Role '{role['name']}' (ID: {role['id']}) has NO users assigned to it.")
            
    conn.close()

if __name__ == "__main__":
    audit_remote_db()
