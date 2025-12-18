#!/usr/bin/env python3
"""
Script to fix broken placeholder image URLs in the database.
Replaces via.placeholder.com URLs with picsum.photos URLs.
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Try to load from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("❌ Error: DATABASE_URL environment variable not set!")
    sys.exit(1)

def fix_placeholder_urls():
    """Fix broken placeholder URLs in the database"""
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all content with via.placeholder.com URLs
        result = db.execute(text("""
            SELECT id, title, thumbnail_url 
            FROM content 
            WHERE thumbnail_url LIKE '%via.placeholder.com%'
        """))
        
        content_items = result.fetchall()
        
        if not content_items:
            print("✅ No content with broken placeholder URLs found!")
            return True
        
        print(f"📋 Found {len(content_items)} content items with broken placeholder URLs")
        print("="*60)
        
        # Update each URL
        updated_count = 0
        for item in content_items:
            content_id, title, old_url = item
            
            # Generate a new URL using picsum.photos with content ID as seed
            new_url = f"https://picsum.photos/400/300?random={content_id}"
            
            # Update the database
            db.execute(
                text("UPDATE content SET thumbnail_url = :new_url WHERE id = :content_id"),
                {"new_url": new_url, "content_id": content_id}
            )
            
            updated_count += 1
            print(f"✅ Updated: {title[:50]}...")
            print(f"   Old: {old_url[:60]}...")
            print(f"   New: {new_url}")
            print()
        
        db.commit()
        
        print("="*60)
        print(f"✅ Successfully updated {updated_count} content items!")
        print("="*60)
        
        return True
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error fixing URLs: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("Fixing Broken Placeholder URLs")
    print("="*60)
    print()
    fix_placeholder_urls()

