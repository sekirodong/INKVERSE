#!/usr/bin/env python3
"""
Initialize Ink Coin Accounts
为现有用户初始化墨币账户

用途：为所有没有墨币账户的用户创建初始账户
使用方法：python scripts/init_ink_coins.py
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.ink_coin import InkCoin


def init_ink_coins():
    """为所有用户初始化墨币账户"""
    app = create_app()
    
    with app.app_context():
        print("Starting ink coin initialization...")
        
        # 获取所有没有墨币账户的用户
        users_without_coins = User.query.outerjoin(InkCoin).filter(InkCoin.id == None).all()
        
        if not users_without_coins:
            print("✓ All users already have ink coin accounts")
            return
        
        print(f"Found {len(users_without_coins)} users without ink coin accounts")
        
        # 为每个用户创建墨币账户
        created_count = 0
        for user in users_without_coins:
            try:
                ink_coin = InkCoin(
                    user_id=user.id,
                    balance=0,
                    total_earned=0,
                    total_spent=0
                )
                db.session.add(ink_coin)
                created_count += 1
                print(f"  - Created ink coin account for user {user.id} ({user.username})")
            except Exception as e:
                print(f"  ✗ Failed to create account for user {user.id}: {e}")
                db.session.rollback()
                continue
        
        # 提交所有更改
        try:
            db.session.commit()
            print(f"\n✓ Successfully initialized {created_count} ink coin accounts")
        except Exception as e:
            print(f"\n✗ Failed to commit changes: {e}")
            db.session.rollback()
            sys.exit(1)


def verify_ink_coins():
    """验证墨币账户初始化"""
    app = create_app()
    
    with app.app_context():
        total_users = User.query.count()
        total_accounts = InkCoin.query.count()
        
        print("\nVerification:")
        print(f"  Total users: {total_users}")
        print(f"  Total ink coin accounts: {total_accounts}")
        
        if total_users == total_accounts:
            print("  ✓ All users have ink coin accounts")
        else:
            print(f"  ✗ {total_users - total_accounts} users are missing ink coin accounts")


if __name__ == "__main__":
    print("=" * 60)
    print("Ink Coin Account Initialization")
    print("=" * 60)
    print()
    
    try:
        init_ink_coins()
        verify_ink_coins()
        print()
        print("=" * 60)
        print("Initialization completed successfully!")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ Initialization failed: {e}")
        sys.exit(1)
