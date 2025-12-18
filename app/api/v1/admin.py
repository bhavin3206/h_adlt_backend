from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.cdn import cdn_service
from app.models.content import Content, ContentType
from app.models.user import User
from app.schemas.content import ContentCreate, ContentUpdate, ContentResponse, ContentListResponse
from app.api.dependencies import get_current_admin

router = APIRouter()

@router.post("/upload", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
async def upload_content(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    content_type: ContentType = Form(...),
    is_premium: bool = Form(False),
    duration: Optional[int] = Form(None),
    file: UploadFile = File(...),
    thumbnail: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Upload content file directly to CDN and create content record.
    Admin only endpoint.
    """
    # Determine folder based on content type
    folder_map = {
        ContentType.MMS: "mms",
        ContentType.PREMIUM_VIDEO: "premium-videos",
        ContentType.OTT_CONTENT: "ott-content",
        ContentType.LIVE: "live"
    }
    folder = folder_map.get(content_type, "content")
    
    # Upload main file to CDN
    file_content = await file.read()
    file_url = cdn_service.upload_file(
        file_content=file_content,
        file_name=file.filename or "file",
        content_type=file.content_type or "application/octet-stream",
        folder=folder
    )
    
    if not file_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file to CDN"
        )
    
    # Upload thumbnail if provided
    thumbnail_url = None
    if thumbnail:
        thumbnail_content = await thumbnail.read()
        thumbnail_url = cdn_service.upload_file(
            file_content=thumbnail_content,
            file_name=thumbnail.filename or "thumbnail",
            content_type=thumbnail.content_type or "image/jpeg",
            folder=f"{folder}/thumbnails"
        )
    
    # Create content record
    new_content = Content(
        title=title,
        description=description,
        content_type=content_type,
        file_url=file_url,
        thumbnail_url=thumbnail_url,
        duration=duration,
        is_premium=is_premium,
        uploaded_by=current_user.id
    )
    
    db.add(new_content)
    db.commit()
    db.refresh(new_content)
    
    return new_content

@router.post("/upload-presigned", response_model=dict)
async def get_presigned_upload_url(
    file_name: str = Form(...),
    content_type: ContentType = Form(...),
    current_user: User = Depends(get_current_admin)
):
    """
    Generate presigned URL for direct upload to CDN from client.
    Admin only endpoint.
    """
    folder_map = {
        ContentType.MMS: "mms",
        ContentType.PREMIUM_VIDEO: "premium-videos",
        ContentType.OTT_CONTENT: "ott-content",
        ContentType.LIVE: "live"
    }
    folder = folder_map.get(content_type, "content")
    
    presigned_data = cdn_service.generate_presigned_url(
        file_name=file_name,
        folder=folder
    )
    
    if not presigned_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate presigned URL"
        )
    
    return presigned_data

@router.post("/content", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
async def create_content(
    content_data: ContentCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Create content record (when file is already uploaded to CDN).
    Admin only endpoint.
    """
    new_content = Content(
        **content_data.dict(),
        uploaded_by=current_user.id
    )
    
    db.add(new_content)
    db.commit()
    db.refresh(new_content)
    
    return new_content

@router.put("/content/{content_id}", response_model=ContentResponse)
async def update_content(
    content_id: int,
    content_data: ContentUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Update content metadata.
    Admin only endpoint.
    """
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    update_data = content_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(content, field, value)
    
    db.commit()
    db.refresh(content)
    
    return content

@router.delete("/content/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_content(
    content_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Delete content and remove file from CDN.
    Admin only endpoint.
    """
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    # Delete file from CDN
    if content.file_url:
        cdn_service.delete_file(content.file_url)
    
    # Delete thumbnail from CDN
    if content.thumbnail_url:
        cdn_service.delete_file(content.thumbnail_url)
    
    db.delete(content)
    db.commit()
    
    return None

@router.get("/content", response_model=ContentListResponse)
async def list_all_content(
    content_type: Optional[ContentType] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    List all content (including inactive).
    Admin only endpoint.
    """
    query = db.query(Content)
    
    if content_type:
        query = query.filter(Content.content_type == content_type)
    
    total = query.count()
    skip = (page - 1) * page_size
    items = query.order_by(Content.created_at.desc()).offset(skip).limit(page_size).all()
    
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/content/{content_id}", response_model=ContentResponse)
async def get_content_admin(
    content_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get content details (admin view, includes inactive).
    Admin only endpoint.
    """
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    return content

