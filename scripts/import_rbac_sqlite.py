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

        def get_table_columns(table_name):
            cur.execute(f"PRAGMA table_info({table_name})")
            return [row[1] for row in cur.fetchall()]

        def upsert_records(table_name, records, primary_keys=['id']):
            if not records: return
            valid_cols = get_table_columns(table_name)
            print(f"--- Processing {len(records)} records for '{table_name}' table ---")
            print(f"Valid columns in {table_name}: {valid_cols}")
            
            for record in records:
                # filter record to only valid columns
                clean_record = {k: v for k, v in record.items() if k in valid_cols}
                
                # Check exist
                pk_conditions = " AND ".join(f"{pk} = ?" for pk in primary_keys if pk in valid_cols)
                pk_values = tuple(record[pk] for pk in primary_keys if pk in valid_cols)
                
                cur.execute(f"SELECT 1 FROM {table_name} WHERE {pk_conditions}", pk_values)
                existing = cur.fetchone()
                
                if existing:
                    # Update
                    set_cols = [k for k in clean_record.keys() if k not in primary_keys]
                    if set_cols:
                        set_stmt = ", ".join(f"{k}=?" for k in set_cols)
                        update_vals = tuple(clean_record[k] for k in set_cols) + pk_values
                        cur.execute(f"UPDATE {table_name} SET {set_stmt} WHERE {pk_conditions}", update_vals)
                else:
                    # Insert
                    cols = list(clean_record.keys())
                    placeholders = ", ".join(["?"] * len(cols))
                    insert_vals = tuple(clean_record[c] for c in cols)
                    cur.execute(f"INSERT INTO {table_name} ({', '.join(cols)}) VALUES ({placeholders})", insert_vals)

        # 1. admin_permissions
        upsert_records('admin_permissions', data['admin_permissions'], ['id'])

        # 2. admin_roles
        upsert_records('admin_roles', data['admin_roles'], ['id'])

        # 3. admin_role_permissions
        print(f"--- Processing {len(data['admin_role_permissions'])} records for 'admin_role_permissions' table ---")
        cur.execute("DELETE FROM admin_role_permissions")
        upsert_records('admin_role_permissions', data['admin_role_permissions'], ['role_id', 'permission_id'])


        conn.commit()
        print("\nAll RBAC data imported successfully! Transaction committed.")
        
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
    import_data('/app/rbac_export.json')
