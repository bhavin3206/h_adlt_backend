#!/usr/bin/env python3
"""
Script to create test users (free and premium) in the database.
Usage: python create_test_users.py
"""

import os
import sys
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.user import User, UserRole
from app.core.security import get_password_hash

def create_test_users():
    """Create free and premium test users"""
    
    # Get database URL from environment or .env file
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ Error: DATABASE_URL environment variable not set!")
        print("\nPlease set it in one of these ways:")
        print("1. Create a .env file with: DATABASE_URL=postgresql://user:pass@localhost:5432/dbname")
        print("2. Or set it directly: set DATABASE_URL=postgresql://user:pass@localhost:5432/dbname")
        print("\nExample:")
        print("  DATABASE_URL=postgresql://postgres:password@localhost:5432/h_adlt_db")
        return False
    
    try:
        # Create database engine
        engine = create_engine(database_url)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Test connection
        db.execute(text("SELECT 1"))
        print("✅ Database connection successful!")
        
        # Check if users already exist
        existing_free = db.query(User).filter(User.email == "freeuser@test.com").first()
        existing_premium = db.query(User).filter(User.email == "premiumuser@test.com").first()
        
        if existing_free:
            print("⚠️  Free user already exists. Updating...")
            free_user = existing_free
        else:
            print("📝 Creating free user...")
            free_user = User(
                email="freeuser@test.com",
                username="freeuser",
                hashed_password=get_password_hash("freeuser123"),
                role=UserRole.FREE,
                is_active=True
            )
            db.add(free_user)
        
        if existing_premium:
            print("⚠️  Premium user already exists. Updating...")
            premium_user = existing_premium
        else:
            print("📝 Creating premium user...")
            premium_user = User(
                email="premiumuser@test.com",
                username="premiumuser",
                hashed_password=get_password_hash("premiumuser123"),
                role=UserRole.PREMIUM,
                is_active=True,
                premium_expires_at=datetime.utcnow() + timedelta(days=365)  # 1 year from now
            )
            db.add(premium_user)
        
        # Update premium user to ensure it's premium
        premium_user.role = UserRole.PREMIUM
        premium_user.premium_expires_at = datetime.utcnow() + timedelta(days=365)
        
        # Commit changes
        db.commit()
        
        # Refresh to get IDs
        db.refresh(free_user)
        db.refresh(premium_user)
        
        print("\n✅ Test users created successfully!")
        print("\n📋 User Details:")
        print(f"\n1. FREE USER:")
        print(f"   Email: {free_user.email}")
        print(f"   Username: {free_user.username}")
        print(f"   Password: freeuser123")
        print(f"   Role: {free_user.role.value}")
        print(f"   Can access: Free content only")
        
        print(f"\n2. PREMIUM USER:")
        print(f"   Email: {premium_user.email}")
        print(f"   Username: {premium_user.username}")
        print(f"   Password: premiumuser123")
        print(f"   Role: {premium_user.role.value}")
        print(f"   Premium expires: {premium_user.premium_expires_at}")
        print(f"   Can access: Free + Premium content")
        
        print("\n🔐 Login Credentials:")
        print("   Free User: freeuser@test.com / freeuser123")
        print("   Premium User: premiumuser@test.com / premiumuser123")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Creating test users...")
    print("=" * 50)
    success = create_test_users()
    if success:
        print("\n" + "=" * 50)
        print("✅ Done! You can now login with these users.")
    else:
        print("\n" + "=" * 50)
        print("❌ Failed to create users. Please check the error above.")
        sys.exit(1)

