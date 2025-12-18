# Setup Guide

## Backend Setup

1. **Install Python dependencies:**
```bash
cd h_adlt_backend
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
```

Edit `.env` and configure:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: A random secret key for JWT tokens
- AWS S3 credentials for CDN uploads

3. **Set up database:**
```bash
# Create database migrations
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

4. **Create admin user:**

You have two options:

**Option 1: Interactive Script (Recommended)**
```bash
python create_admin.py
```
This will prompt you for email, username, and password.

**Option 2: Quick Default Admin**
```bash
python create_admin_simple.py
```
This creates a default admin with:
- Email: `admin@example.com`
- Username: `admin`
- Password: `admin123`

⚠️ **Important**: Change the default password after first login!

**Option 3: Python Shell**
```python
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()
admin = User(
    email="admin@example.com",
    username="admin",
    hashed_password=get_password_hash("your-secure-password"),
    role=UserRole.ADMIN,
    is_active=True
)
db.add(admin)
db.commit()
print("Admin user created!")
```

5. **Run the backend server:**
```bash
uvicorn app.main:app --reload --port 8000
```

Backend API will be available at: http://localhost:8000
API Documentation: http://localhost:8000/docs
**Admin Panel**: http://localhost:8000/admin (login with admin credentials)

## Frontend Setup

1. **Install dependencies:**
```bash
cd h_adlt_frontend
npm install
```

2. **Set up environment variables:**
```bash
cp .env.example .env
```

Edit `.env` and set:
```
PUBLIC_API_URL=http://localhost:8000/api/v1
```

3. **Run the development server:**
```bash
npm run dev
```

Frontend will be available at: http://localhost:4321

## Features

### User Roles
- **Free**: Can view non-premium content
- **Premium**: Can view all content including premium
- **Admin**: Full access including content management

### Content Types
1. MMS
2. Premium Videos
3. OTT Content
4. Live

### Admin Features
- Upload content directly to CDN (AWS S3)
- Manage all content (view, update, delete)
- View content statistics

### User Features
- Browse content by type
- View content details
- Premium content access control

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user info

### Content
- `GET /api/v1/content/` - List content (filtered by subscription)
- `GET /api/v1/content/{id}` - Get content details
- `GET /api/v1/content/types/list` - Get content types

### Admin
- `POST /api/v1/admin/upload` - Upload content file
- `POST /api/v1/admin/upload-presigned` - Get presigned URL for direct upload
- `POST /api/v1/admin/content` - Create content record
- `PUT /api/v1/admin/content/{id}` - Update content
- `DELETE /api/v1/admin/content/{id}` - Delete content
- `GET /api/v1/admin/content` - List all content (admin view)

