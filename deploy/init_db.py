#!/usr/bin/env python3
"""
Used to initialize the database from scratch using SQLAlchemy's create_all().
This bypasses Alembic migrations and creates all tables directly from models.
Then stamps the alembic_version to 'head' so future migrations work.
"""
import sys
sys.path.insert(0, '/app')

from app import create_app
from app.extensions import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("Dropping all tables...")
    with db.engine.connect() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
        conn.execute(text("GRANT ALL ON SCHEMA public TO postgres"))
        conn.execute(text("GRANT ALL ON SCHEMA public TO public"))
        conn.commit()
    print("Schema reset done.")
    
    print("Creating all tables from models...")
    db.create_all()
    print("Tables created!")
    
    # List tables
    with db.engine.connect() as conn:
        result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public'"))
        tables = [row[0] for row in result]
    print("Tables:", tables)
    
    print("Done! Now stamp alembic version...")
