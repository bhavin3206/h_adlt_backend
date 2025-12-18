from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import User, UserRole
from app.api.dependencies import get_current_user
from pydantic import BaseModel
from typing import Literal

router = APIRouter()

class SubscriptionRequest(BaseModel):
    plan_type: Literal["monthly", "yearly"]

class SubscriptionResponse(BaseModel):
    success: bool
    message: str
    expires_at: datetime | None = None

class SubscriptionStatusResponse(BaseModel):
    is_premium: bool
    expires_at: datetime | None = None

@router.post("/subscribe", response_model=SubscriptionResponse)
async def create_subscription(
    subscription_data: SubscriptionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a premium subscription for the current user.
    In production, this would integrate with Stripe/PayPal/etc.
    For now, this is a mock implementation that upgrades the user.
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    # Check if user is already premium
    if current_user.role == UserRole.PREMIUM:
        # Check if subscription is still valid
        if current_user.premium_expires_at and current_user.premium_expires_at > datetime.utcnow():
            return SubscriptionResponse(
                success=True,
                message="You already have an active premium subscription",
                expires_at=current_user.premium_expires_at
            )
    
    # Calculate expiration date
    if subscription_data.plan_type == "monthly":
        expires_at = datetime.utcnow() + timedelta(days=30)
    else:  # yearly
        expires_at = datetime.utcnow() + timedelta(days=365)
    
    # Update user to premium
    current_user.role = UserRole.PREMIUM
    current_user.premium_expires_at = expires_at
    
    db.commit()
    db.refresh(current_user)
    
    return SubscriptionResponse(
        success=True,
        message=f"Successfully subscribed to {subscription_data.plan_type} premium plan",
        expires_at=expires_at
    )

@router.post("/cancel", response_model=SubscriptionResponse)
async def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cancel premium subscription. User will remain premium until expiration.
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    if current_user.role != UserRole.PREMIUM:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You don't have an active premium subscription"
        )
    
    # In production, this would cancel the subscription in the payment provider
    # For now, we'll just mark it for cancellation at expiration
    # The subscription will expire naturally
    
    return SubscriptionResponse(
        success=True,
        message="Subscription will remain active until expiration date",
        expires_at=current_user.premium_expires_at
    )

@router.get("/status", response_model=SubscriptionStatusResponse)
async def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current subscription status for the user.
    """
    if not current_user:
        return SubscriptionStatusResponse(
            is_premium=False,
            expires_at=None
        )
    
    is_premium = current_user.role == UserRole.PREMIUM
    
    # Check if premium subscription has expired
    if is_premium and current_user.premium_expires_at:
        if current_user.premium_expires_at < datetime.utcnow():
            # Downgrade to free
            current_user.role = UserRole.FREE
            db.commit()
            is_premium = False
    
    expires_at = current_user.premium_expires_at if is_premium else None
    
    return SubscriptionStatusResponse(
        is_premium=is_premium,
        expires_at=expires_at
    )

