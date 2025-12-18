from fastapi import APIRouter
from app.api.v1 import auth, content, admin, payment

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(payment.router, prefix="/payment", tags=["payment"])

