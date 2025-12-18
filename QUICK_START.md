# Quick Start - Create Admin User

## Step 1: Set up Environment Variables

First, create a `.env` file in the backend directory with your database connection:

**Create `.env` file:**
```bash
# Database
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/h_adlt_db

# JWT Secret (generate a random string)
SECRET_KEY=your-secret-key-change-this-in-production

# AWS S3 (can be dummy values for now if not using CDN uploads)
AWS_ACCESS_KEY_ID=dummy
AWS_SECRET_ACCESS_KEY=dummy
AWS_REGION=us-east-1
S3_BUCKET_NAME=dummy
S3_BASE_URL=https://dummy.s3.amazonaws.com

# CORS
FRONTEND_URL=http://localhost:4321
```

**For Windows PowerShell:**
```powershell
# Create .env file
@"
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/h_adlt_db
SECRET_KEY=your-secret-key-change-this-in-production
AWS_ACCESS_KEY_ID=dummy
AWS_SECRET_ACCESS_KEY=dummy
AWS_REGION=us-east-1
S3_BUCKET_NAME=dummy
S3_BASE_URL=https://dummy.s3.amazonaws.com
FRONTEND_URL=http://localhost:4321
"@ | Out-File -FilePath .env -Encoding utf8
```

## Step 2: Make sure database exists and migrations are run

```bash
# Create database (if not exists)
# In PostgreSQL:
# CREATE DATABASE h_adlt_db;

# Run migrations
alembic upgrade head
```

## Step 3: Create Admin User

Now you can run:

```bash
python create_admin_simple.py
```

Or use the minimal version (only needs DATABASE_URL):

```bash
# Set DATABASE_URL temporarily
$env:DATABASE_URL="postgresql://postgres:password@localhost:5432/h_adlt_db"
python create_admin_minimal.py
```

## Default Admin Credentials

After running the script, you'll have:
- **Email**: `admin@example.com`
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Change password after first login!**

## Access Admin Panel

1. Start server: `uvicorn app.main:app --reload --port 8000`
2. Go to: `http://localhost:8000/admin`
3. Login with admin credentials

