#!/usr/bin/env python3
"""
Script to check database connection.
Tests if the database is accessible and tables exist.
"""

import os
import sys
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import OperationalError, ProgrammingError

# Try to load from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def check_database():
    """Check database connection and tables"""
    print("=" * 60)
    print("Database Connection Check")
    print("=" * 60)
    
    # Get DATABASE_URL
    DATABASE_URL = os.getenv("DATABASE_URL")
    if not DATABASE_URL:
        print("\n❌ Error: DATABASE_URL not found!")
        print("\nPlease set DATABASE_URL in one of these ways:")
        print("1. Create a .env file with DATABASE_URL")
        print("2. Set environment variable: $env:DATABASE_URL='...'")
        print("\nExample:")
        print("  DATABASE_URL=postgresql://postgres:password@localhost:5432/h_adlt_db")
        return False
    
    print(f"\n📋 Database URL: {DATABASE_URL.split('@')[0]}@***")  # Hide password
    
    try:
        # Create engine
        print("\n🔄 Connecting to database...")
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            print("✅ Connection successful!")
            
            # Check database version
            try:
                result = conn.execute(text("SELECT version()"))
                version = result.fetchone()[0]
                print(f"\n📊 Database Version: {version.split(',')[0]}")
            except Exception as e:
                print(f"⚠️  Could not get version: {e}")
            
            # Check if database exists and is accessible
            try:
                result = conn.execute(text("SELECT current_database()"))
                db_name = result.fetchone()[0]
                print(f"📁 Current Database: {db_name}")
            except Exception as e:
                print(f"⚠️  Could not get database name: {e}")
            
            # Check for required tables
            print("\n🔍 Checking for required tables...")
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            
            required_tables = ["users", "content"]
            missing_tables = []
            
            for table in required_tables:
                if table in tables:
                    print(f"   ✅ {table} - exists")
                    
                    # Count rows
                    try:
                        result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                        count = result.fetchone()[0]
                        print(f"      └─ Rows: {count}")
                    except Exception as e:
                        print(f"      └─ Could not count rows: {e}")
                else:
                    print(f"   ❌ {table} - missing")
                    missing_tables.append(table)
            
            # Check for alembic_version table (migrations)
            if "alembic_version" in tables:
                try:
                    result = conn.execute(text("SELECT version_num FROM alembic_version"))
                    version = result.fetchone()[0]
                    print(f"\n📦 Alembic Version: {version}")
                except Exception as e:
                    print(f"\n⚠️  Could not get alembic version: {e}")
            else:
                print("\n⚠️  Alembic version table not found - migrations may not have been run")
            
            # Summary
            print("\n" + "=" * 60)
            if missing_tables:
                print("⚠️  WARNING: Some tables are missing!")
                print(f"   Missing: {', '.join(missing_tables)}")
                print("\n   To create tables, run:")
                print("   alembic upgrade head")
                return False
            else:
                print("✅ All required tables exist!")
                print("✅ Database is ready to use!")
                return True
            
    except OperationalError as e:
        print(f"\n❌ Connection failed!")
        print(f"   Error: {str(e)}")
        print("\n   Common issues:")
        print("   1. PostgreSQL server is not running")
        print("   2. Wrong host/port in DATABASE_URL")
        print("   3. Database doesn't exist")
        print("   4. Wrong username/password")
        return False
        
    except ProgrammingError as e:
        print(f"\n❌ Database error!")
        print(f"   Error: {str(e)}")
        print("\n   Possible issues:")
        print("   1. Database doesn't exist - create it first")
        print("   2. User doesn't have permissions")
        return False
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = check_database()
    sys.exit(0 if success else 1)

