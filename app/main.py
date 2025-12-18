from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from sqladmin import Admin
from app.core.config import settings
from app.core.database import engine
from app.api.v1 import api_router
from app.admin.views import UserAdmin, ContentAdmin, authentication_backend

app = FastAPI(
    title="H Adult Content API",
    description="Backend API for adult content platform",
    version="1.0.0"
)

# Session middleware (required for admin authentication)
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:4321",
        "http://127.0.0.1:4321",
        "https://blanch-chlorophyllous-son.ngrok-free.dev",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Setup SQLAdmin
admin = Admin(
    app,
    engine,
    authentication_backend=authentication_backend,
    title="H Content Admin Panel",
    base_url="/admin",
)

# Register admin views
admin.add_view(UserAdmin)
admin.add_view(ContentAdmin)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "H Adult Content API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

