from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base

class ContentType(str, enum.Enum):
    MMS = "mms"
    PREMIUM_VIDEO = "premium_video"
    OTT_CONTENT = "ott_content"
    LIVE = "live"

class Content(Base):
    __tablename__ = "content"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    content_type = Column(Enum(ContentType), nullable=False, index=True)
    file_url = Column(String, nullable=False)  # CDN URL
    thumbnail_url = Column(String, nullable=True)  # Thumbnail CDN URL
    duration = Column(Integer, nullable=True)  # Duration in seconds (for videos)
    is_premium = Column(Boolean, default=False, index=True)  # Premium content requires premium subscription
    is_active = Column(Boolean, default=True, index=True)
    views_count = Column(Integer, default=0)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    uploader = relationship("User", backref="uploaded_content")

