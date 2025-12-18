# How to Create an Admin User

There are several ways to create an admin user for the platform. Choose the method that works best for you.

## Method 1: Interactive Script (Recommended)

This is the easiest and most user-friendly method:

```bash
python create_admin.py
```

The script will:
- Prompt you for email, username, and password
- Check if the user already exists
- Create the admin user
- Provide confirmation and login details

**Example:**
```
$ python create_admin.py
==================================================
Create Admin User
==================================================
Enter admin email: admin@example.com
Enter admin username: admin
Enter admin password: ********
Confirm admin password: ********

Creating admin user...
✅ Admin user created successfully!
   Email: admin@example.com
   Username: admin
   Role: admin
   ID: 1

📝 You can now login to the admin panel at: http://localhost:8000/admin
```

## Method 2: Quick Default Admin

For quick setup with default credentials:

```bash
python create_admin_simple.py
```

This creates an admin with:
- **Email**: `admin@example.com`
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Security Warning**: Change the password immediately after first login!

## Method 3: Python Shell

You can also create an admin directly in Python:

```python
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

# Create admin user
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
db.close()
```

## Method 4: Upgrade Existing User to Admin

If you already have a user and want to make them an admin:

```python
from app.core.database import SessionLocal
from app.models.user import User, UserRole

db = SessionLocal()

# Find the user
user = db.query(User).filter(User.email == "user@example.com").first()

if user:
    user.role = UserRole.ADMIN
    user.is_active = True
    db.commit()
    print(f"User {user.email} is now an admin!")
else:
    print("User not found!")

db.close()
```

## After Creating Admin

1. **Start the server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

2. **Access Admin Panel:**
   - URL: `http://localhost:8000/admin`
   - Login with your admin credentials

3. **Change Default Password:**
   - If you used default credentials, change the password immediately
   - Go to Users → Edit → Update password

## Troubleshooting

### "User already exists" Error
- The email or username is already in use
- Use the interactive script - it will offer to upgrade existing users to admin

### "Database connection error"
- Make sure PostgreSQL is running
- Check your `DATABASE_URL` in `.env` file
- Run migrations: `alembic upgrade head`

### "Module not found" Error
- Install dependencies: `pip install -r requirements.txt`
- Make sure you're in the project root directory

### Can't Login to Admin Panel
- Verify user has `role=admin` in database
- Check `is_active=True`
- Clear browser cookies and try again

## Security Best Practices

1. **Use Strong Passwords**: Minimum 12 characters with mix of letters, numbers, and symbols
2. **Change Default Passwords**: Never use default passwords in production
3. **Limit Admin Users**: Only create admin users when necessary
4. **Regular Audits**: Periodically review admin users and remove unnecessary ones
5. **Two-Factor Authentication**: Consider adding 2FA for admin accounts (future enhancement)

## Multiple Admin Users

You can create multiple admin users - there's no limit. Each admin will have full access to:
- User management
- Content management
- All admin panel features

To create additional admins, simply run `create_admin.py` again with different credentials.

