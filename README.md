# H Adult Content Backend

Backend API for adult content platform built with FastAPI.

## Features

- User authentication with free and premium roles
- Admin-only content management
- Direct CDN upload support (AWS S3)
- Content types: MMS, Premium Videos, OTT Content, Live
- Access control based on user subscription level

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

3. Update `.env` with your configuration:
   - Database URL (PostgreSQL)
   - Secret key for JWT tokens
   - AWS S3 credentials for CDN

4. Run database migrations:
```bash
alembic upgrade head
```

5. Create an admin user (run this in Python shell):
```python
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()
admin = User(
    email="admin@example.com",
    username="admin",
    hashed_password=get_password_hash("admin123"),
    role=UserRole.ADMIN
)
db.add(admin)
db.commit()
```

6. Run the server:
```bash
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user (free)
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user info

### Content (Public/User)
- `GET /api/v1/content/` - List content (filtered by subscription)
- `GET /api/v1/content/{id}` - Get content details
- `GET /api/v1/content/types/list` - Get content types

### Admin
- `POST /api/v1/admin/upload` - Upload content file directly
- `POST /api/v1/admin/upload-presigned` - Get presigned URL for direct upload
- `POST /api/v1/admin/content` - Create content record
- `PUT /api/v1/admin/content/{id}` - Update content
- `DELETE /api/v1/admin/content/{id}` - Delete content
- `GET /api/v1/admin/content` - List all content (admin view)
- `GET /api/v1/admin/content/{id}` - Get content details (admin view)

## Documentation

API documentation available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

