#!/usr/bin/env python3
"""
Minimal script to create an admin user - only requires DATABASE_URL.
Usage: python create_admin_minimal.py
Or set DATABASE_URL environment variable
"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("❌ Error: DATABASE_URL environment variable not set!")
    print("\nPlease set it in one of these ways:")
    print("1. Create a .env file with: DATABASE_URL=postgresql://user:pass@localhost:5432/dbname")
    print("2. Or set it directly: set DATABASE_URL=postgresql://user:pass@localhost:5432/dbname")
    print("\nExample:")
    print("  DATABASE_URL=postgresql://postgres:password@localhost:5432/h_adlt_db")
    sys.exit(1)

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    
    # Define User model inline
    from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
    from sqlalchemy.sql import func
    import enum
    
    class UserRole(str, enum.Enum):
        ADMIN = "admin"
        FREE = "free"
        PREMIUM = "premium"
    
    class User(Base):
        __tablename__ = "users"
        
        id = Column(Integer, primary_key=True, index=True)
        email = Column(String, unique=True, index=True, nullable=False)
        username = Column(String, unique=True, index=True, nullable=False)
        hashed_password = Column(String, nullable=False)
        role = Column(Enum(UserRole), default=UserRole.FREE, nullable=False)
        is_active = Column(Boolean, default=True)
        created_at = Column(DateTime(timezone=True), server_default=func.now())
        updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Default admin credentials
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
                    print(f"   Username: {existing.username}")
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
            db.refresh(admin)
            
            print("\n" + "="*50)
            print("✅ Default admin user created successfully!")
            print("="*50)
            print(f"   Email: {DEFAULT_EMAIL}")
            print(f"   Username: {DEFAULT_USERNAME}")
            print(f"   Password: {DEFAULT_PASSWORD}")
            print(f"\n⚠️  WARNING: Change the default password after first login!")
            print(f"\n📝 Admin Panel: http://localhost:8000/admin")
            print("="*50)
            
        except Exception as e:
            db.rollback()
            print(f"\n❌ Error creating admin: {e}")
            print("\nCommon issues:")
            print("1. Database not running - Start PostgreSQL")
            print("2. Wrong DATABASE_URL - Check connection string")
            print("3. Database doesn't exist - Create it first")
            print("4. Tables not created - Run: alembic upgrade head")
            sys.exit(1)
        finally:
            db.close()
    
    if __name__ == "__main__":
        create_default_admin()
        
except Exception as e:
    print(f"❌ Error connecting to database: {e}")
    print("\nMake sure:")
    print("1. PostgreSQL is running")
    print("2. DATABASE_URL is correct")
    print("3. Database exists")
    sys.exit(1)

