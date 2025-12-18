from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.content import Content, ContentType
from app.models.user import User, UserRole
from app.schemas.content import ContentResponse, ContentListResponse
from app.api.dependencies import get_current_user_optional

router = APIRouter()

@router.get("/", response_model=ContentListResponse)
async def get_content(
    content_type: Optional[ContentType] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get content list. Free users can only see non-premium content.
    Premium users and admins can see all content.
    """
    query = db.query(Content).filter(Content.is_active == True)
    
    # Filter by content type if provided
    if content_type:
        query = query.filter(Content.content_type == content_type)
    
    # Filter premium content based on user role
    if not current_user or current_user.role == UserRole.FREE:
        query = query.filter(Content.is_premium == False)
    
    # Get total count
    total = query.count()
    
    # Pagination
    skip = (page - 1) * page_size
    items = query.order_by(Content.created_at.desc()).offset(skip).limit(page_size).all()
    
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/{content_id}", response_model=ContentResponse)
async def get_content_by_id(
    content_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get specific content. Premium content requires premium subscription.
    """
    content = db.query(Content).filter(
        Content.id == content_id,
        Content.is_active == True
    ).first()
    
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    # Check premium access
    if content.is_premium:
        if not current_user or current_user.role == UserRole.FREE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Premium subscription required to access this content"
            )
    
    # Increment view count
    content.views_count += 1
    db.commit()
    db.refresh(content)
    
    return content

@router.get("/types/list", response_model=list[str])
async def get_content_types():
    """Get list of available content types"""
    return [ct.value for ct in ContentType]

