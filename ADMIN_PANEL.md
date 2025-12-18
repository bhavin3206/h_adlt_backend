# Admin Panel Documentation

## Overview

The FastAPI Admin Panel is built using SQLAdmin, providing a web-based interface for managing users and content. The admin panel is accessible at `/admin` and requires admin authentication.

## Access

1. **URL**: `http://localhost:8000/admin`
2. **Login**: Use admin credentials (email and password of a user with `admin` role)
3. **Authentication**: Only users with `role=admin` can access the admin panel

## Features

### User Management

The User Admin panel allows you to:

- **View Users**: See all users in a table with columns:
  - ID
  - Email
  - Username
  - Role (admin, free, premium)
  - Active Status
  - Created Date

- **Create Users**: 
  - Click "Create" button
  - Fill in email, username, role, and password
  - Set active status
  - Default password for new users (if not provided): `changeme123`

- **Edit Users**:
  - Click on a user row or use "Edit" button
  - Update email, username, role, active status
  - Change password (optional - leave empty to keep current password)
  - Password must be at least 6 characters

- **Delete Users**: 
  - Click "Delete" button on any user
  - Confirm deletion

- **Search Users**: 
  - Use search box to filter by email or username

- **Sort Users**: 
  - Click column headers to sort by ID, email, or created date

### Content Management

The Content Admin panel allows you to:

- **View Content**: See all content in a table with columns:
  - ID
  - Title
  - Content Type (MMS, Premium Video, OTT Content, Live)
  - Premium Status
  - Active Status
  - Views Count
  - Created Date

- **Create Content**:
  - Click "Create" button
  - Fill in:
    - Title (required)
    - Description (optional)
    - Content Type (required)
    - File URL (CDN URL - required)
    - Thumbnail URL (optional)
    - Duration in seconds (optional)
    - Premium status (checkbox)
    - Active status (checkbox)
    - Uploaded By (user ID - required)

- **Edit Content**:
  - Click on content row or use "Edit" button
  - Update any field
  - File URLs are clickable links

- **Delete Content**:
  - Click "Delete" button
  - This will also delete files from CDN (if configured)

- **View Details**:
  - Click on any content to see full details
  - View all fields including file URLs, thumbnail URLs, view counts, etc.

- **Search Content**:
  - Use search box to filter by title or description

- **Sort Content**:
  - Click column headers to sort by ID, created date, or views count

## Security

- **Authentication Required**: All admin panel routes require admin authentication
- **Session-Based**: Uses secure session cookies for authentication
- **Role-Based Access**: Only users with `admin` role can access
- **Password Security**: Passwords are hashed using bcrypt before storage

## Creating Admin User

To create an admin user, you can:

1. **Via Python Script** (recommended):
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

2. **Via Admin Panel** (if you already have an admin):
   - Login to admin panel
   - Go to Users section
   - Click "Create"
   - Fill in details and set role to "admin"

## Tips

- **File URLs**: When creating content, you can use the `/api/v1/admin/upload` endpoint to upload files and get CDN URLs, or manually enter CDN URLs
- **Bulk Operations**: Currently, operations are done one at a time. For bulk operations, use the API endpoints
- **Password Reset**: To reset a user's password, edit the user and enter a new password
- **User Roles**: 
  - `admin`: Full access including admin panel
  - `premium`: Access to all content including premium
  - `free`: Access to non-premium content only

## Troubleshooting

- **Can't Login**: Ensure user has `role=admin` and `is_active=True`
- **Session Expired**: Logout and login again
- **Password Not Working**: Use the "Edit" function to set a new password
- **Files Not Uploading**: Ensure AWS S3 credentials are configured in `.env`

