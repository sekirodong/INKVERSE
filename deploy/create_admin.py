import sys
sys.path.insert(0, '/app')

from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()

with app.app_context():
    email = "1079442879@qq.com"
    password = "123456"
    username = "Admin"
    
    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(
            email=email,
            username=username,
            uid=User.generate_uid(),
            is_active=True,
            is_verified=True,
            is_admin=True
        )
        db.session.add(user)
        print(f"Creating new admin user: {email}")
    else:
        user.is_admin = True
        user.is_verified = True
        user.is_active = True
        print(f"Updating existing user to admin: {email}")
        
    user.set_password(password)
    db.session.commit()
    print("Admin user created/updated successfully!")
