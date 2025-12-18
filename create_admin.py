#!/usr/bin/env python3
"""
Script to create an admin user for the H Adult Content platform.
Run this script to create an admin user in the database.
"""

import sys
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

def create_admin(email: str, username: str, password: str):
    """Create an admin user"""
    db = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()
        
        if existing_user:
            print(f"❌ Error: User with email '{email}' or username '{username}' already exists!")
            print(f"   User ID: {existing_user.id}, Role: {existing_user.role.value}")
            
            # Ask if user wants to upgrade to admin
            if existing_user.role != UserRole.ADMIN:
                response = input(f"\nDo you want to upgrade this user to admin? (y/n): ")
                if response.lower() == 'y':
                    existing_user.role = UserRole.ADMIN
                    existing_user.is_active = True
                    db.commit()
                    print(f"✅ User '{username}' has been upgraded to admin!")
                    return
            else:
                print("   User is already an admin.")
                return
        
        # Create new admin user
        admin = User(
            email=email,
            username=username,
            hashed_password=get_password_hash(password),
            role=UserRole.ADMIN,
            is_active=True
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        print("\n✅ Admin user created successfully!")
        print(f"   Email: {admin.email}")
        print(f"   Username: {admin.username}")
        print(f"   Role: {admin.role.value}")
        print(f"   ID: {admin.id}")
        print(f"\n📝 You can now login to the admin panel at: http://localhost:8000/admin")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating admin user: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 50)
    print("Create Admin User")
    print("=" * 50)
    
    # Get user input
    email = input("Enter admin email: ").strip()
    if not email:
        print("❌ Email is required!")
        sys.exit(1)
    
    username = input("Enter admin username: ").strip()
    if not username:
        print("❌ Username is required!")
        sys.exit(1)
    
    password = input("Enter admin password: ").strip()
    if not password:
        print("❌ Password is required!")
        sys.exit(1)
    
    if len(password) < 6:
        print("❌ Password must be at least 6 characters!")
        sys.exit(1)
    
    confirm_password = input("Confirm admin password: ").strip()
    if password != confirm_password:
        print("❌ Passwords do not match!")
        sys.exit(1)
    
    print("\nCreating admin user...")
    create_admin(email, username, password)

