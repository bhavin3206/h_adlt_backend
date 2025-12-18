#!/usr/bin/env python3
"""
Script to add dummy content to the database.
This creates sample content for all content types.
"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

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

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    
    # Define enums
    class UserRole(str, enum.Enum):
        ADMIN = "admin"
        FREE = "free"
        PREMIUM = "premium"
    
    class ContentType(str, enum.Enum):
        MMS = "mms"
        PREMIUM_VIDEO = "premium_video"
        OTT_CONTENT = "ott_content"
        LIVE = "live"
    
    # Define models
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
    
    class Content(Base):
        __tablename__ = "content"
        
        id = Column(Integer, primary_key=True, index=True)
        title = Column(String, nullable=False, index=True)
        description = Column(Text, nullable=True)
        content_type = Column(Enum(ContentType), nullable=False, index=True)
        file_url = Column(String, nullable=False)
        thumbnail_url = Column(String, nullable=True)
        duration = Column(Integer, nullable=True)
        is_premium = Column(Boolean, default=False, index=True)
        is_active = Column(Boolean, default=True, index=True)
        views_count = Column(Integer, default=0)
        uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
        created_at = Column(DateTime(timezone=True), server_default=func.now())
        updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def add_dummy_content():
        """Add dummy content to the database"""
        db = SessionLocal()
        try:
            # Get admin user
            admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
            if not admin:
                print("❌ Error: No admin user found!")
                print("   Please create an admin user first using create_admin_simple.py")
                return False
            
            # Dummy content data
            dummy_content = [
                # MMS Content
                {
                    "title": "Sample MMS Collection 1",
                    "description": "A collection of premium MMS content featuring high-quality images and videos.",
                    "content_type": ContentType.MMS,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=1",
                    "duration": None,
                    "is_premium": False,
                },
                {
                    "title": "Premium MMS Collection",
                    "description": "Exclusive premium MMS content available only for premium subscribers.",
                    "content_type": ContentType.MMS,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=2",
                    "duration": None,
                    "is_premium": True,
                },
                
                # Premium Videos
                {
                    "title": "Premium Video Series - Episode 1",
                    "description": "The first episode of our exclusive premium video series. High quality content for premium members.",
                    "content_type": ContentType.PREMIUM_VIDEO,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=3",
                    "duration": 596,
                    "is_premium": True,
                },
                {
                    "title": "Free Video Sample",
                    "description": "A sample video available for all users. Check out our premium content for more!",
                    "content_type": ContentType.PREMIUM_VIDEO,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=4",
                    "duration": 653,
                    "is_premium": False,
                },
                {
                    "title": "Premium Video Series - Episode 2",
                    "description": "Continue watching the premium series with episode 2. Exclusive content for premium subscribers.",
                    "content_type": ContentType.PREMIUM_VIDEO,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=5",
                    "duration": 15,
                    "is_premium": True,
                },
                
                # OTT Content
                {
                    "title": "OTT Exclusive Series - Season 1",
                    "description": "Original OTT content series. Watch exclusive episodes only on our platform.",
                    "content_type": ContentType.OTT_CONTENT,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=6",
                    "duration": 888,
                    "is_premium": False,
                },
                {
                    "title": "OTT Premium Movie",
                    "description": "An exclusive OTT movie available for premium subscribers. High-quality streaming.",
                    "content_type": ContentType.OTT_CONTENT,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/SubaruOutbackOnStreetAndDirt.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=7",
                    "duration": 240,
                    "is_premium": True,
                },
                {
                    "title": "OTT Documentary Series",
                    "description": "Exclusive documentary content. Learn and explore with our premium OTT content.",
                    "content_type": ContentType.OTT_CONTENT,
                    "file_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/TearsOfSteel.mp4",
                    "thumbnail_url": "https://picsum.photos/400/300?random=8",
                    "duration": 734,
                    "is_premium": False,
                },
                
                # Live Content
                {
                    "title": "Live Stream - Channel 1",
                    "description": "24/7 live streaming content. Watch live events and exclusive live shows.",
                    "content_type": ContentType.LIVE,
                    "file_url": "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
                    "thumbnail_url": "https://picsum.photos/400/300?random=9",
                    "duration": None,
                    "is_premium": False,
                },
                {
                    "title": "Premium Live Channel",
                    "description": "Exclusive live channel for premium members. Access premium live content.",
                    "content_type": ContentType.LIVE,
                    "file_url": "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
                    "thumbnail_url": "https://picsum.photos/400/300?random=10",
                    "duration": None,
                    "is_premium": True,
                },
                {
                    "title": "Live Event - Special Broadcast",
                    "description": "Special live event broadcast. Don't miss out on exclusive live content.",
                    "content_type": ContentType.LIVE,
                    "file_url": "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
                    "thumbnail_url": "https://picsum.photos/400/300?random=11",
                    "duration": None,
                    "is_premium": False,
                },
            ]
            
            # Add content
            added_count = 0
            for content_data in dummy_content:
                # Check if content with same title already exists
                existing = db.query(Content).filter(Content.title == content_data["title"]).first()
                if existing:
                    print(f"⚠️  Skipping: {content_data['title']} (already exists)")
                    continue
                
                content = Content(
                    **content_data,
                    uploaded_by=admin.id
                )
                db.add(content)
                added_count += 1
                print(f"✅ Added: {content_data['title']} ({content_data['content_type'].value})")
            
            db.commit()
            
            print(f"\n{'='*60}")
            print(f"✅ Successfully added {added_count} content items!")
            print(f"{'='*60}")
            print(f"\n📊 Content Summary:")
            print(f"   - MMS: {len([c for c in dummy_content if c['content_type'] == ContentType.MMS])} items")
            print(f"   - Premium Videos: {len([c for c in dummy_content if c['content_type'] == ContentType.PREMIUM_VIDEO])} items")
            print(f"   - OTT Content: {len([c for c in dummy_content if c['content_type'] == ContentType.OTT_CONTENT])} items")
            print(f"   - Live: {len([c for c in dummy_content if c['content_type'] == ContentType.LIVE])} items")
            print(f"\n🌐 View content at: http://localhost:4321")
            print(f"🔧 Manage content at: http://localhost:8000/admin")
            
            return True
            
        except Exception as e:
            db.rollback()
            print(f"\n❌ Error adding content: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            db.close()
    
    if __name__ == "__main__":
        print("="*60)
        print("Adding Dummy Content")
        print("="*60)
        print()
        add_dummy_content()

except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

