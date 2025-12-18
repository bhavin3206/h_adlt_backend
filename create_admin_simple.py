#!/usr/bin/env python3
"""
Quick script to create an admin user with default credentials.
Usage: python create_admin_simple.py
"""

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

# Default admin credentials (change these!)
DEFAULT_EMAIL = "admin@example.com"
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"

def create_default_admin():
    """Create a default admin user"""
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing = db.query(User).filter(User.email == DEFAULT_EMAIL).first()
        if existing:
            if existing.role == UserRole.ADMIN:
                print(f"✅ Admin user already exists: {DEFAULT_EMAIL}")
                return
            else:
                # Upgrade to admin
                existing.role = UserRole.ADMIN
                existing.is_active = True
                db.commit()
                print(f"✅ User upgraded to admin: {DEFAULT_EMAIL}")
                return
        
        # Create new admin
        admin = User(
            email=DEFAULT_EMAIL,
            username=DEFAULT_USERNAME,
            hashed_password=get_password_hash(DEFAULT_PASSWORD),
            role=UserRole.ADMIN,
            is_active=True
        )
        
        db.add(admin)
        db.commit()
        
        print("✅ Default admin user created!")
        print(f"   Email: {DEFAULT_EMAIL}")
        print(f"   Username: {DEFAULT_USERNAME}")
        print(f"   Password: {DEFAULT_PASSWORD}")
        print(f"\n⚠️  WARNING: Change the default password after first login!")
        print(f"   Admin Panel: http://localhost:8000/admin")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_admin()

