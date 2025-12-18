from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.content import ContentType

class ContentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    content_type: ContentType
    file_url: str
    thumbnail_url: Optional[str] = None
    duration: Optional[int] = None
    is_premium: bool = False

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[int] = None
    is_premium: Optional[bool] = None
    is_active: Optional[bool] = None

class ContentResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    content_type: ContentType
    file_url: str
    thumbnail_url: Optional[str]
    duration: Optional[int]
    is_premium: bool
    is_active: bool
    views_count: int
    uploaded_by: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class ContentListResponse(BaseModel):
    items: list[ContentResponse]
    total: int
    page: int
    page_size: int

