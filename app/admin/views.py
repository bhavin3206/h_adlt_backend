from sqladmin import ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from starlette.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.models.content import Content
from app.core.database import SessionLocal
from app.core.security import verify_password, decode_access_token


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        try:
            form = await request.form()
            # SQLAdmin's default form uses "username" field
            # But we can accept both "username" (which will be email) and "email"
            username_or_email = form.get("username") or form.get("email")
            password = form.get("password")
            
            if not username_or_email or not password:
                print(f"Missing credentials: username={username_or_email}, password={'*' if password else None}")
                return False
            
            db = SessionLocal()
            try:
                # Try to find user by email first (most common)
                user = db.query(User).filter(User.email == username_or_email).first()
                # If not found by email, try username
                if not user:
                    user = db.query(User).filter(User.username == username_or_email).first()
                
                if not user:
                    print(f"User not found: {username_or_email}")
                    return False
                
                if not verify_password(password, user.hashed_password):
                    print(f"Invalid password for user: {user.email}")
                    return False
                
                if user.role != UserRole.ADMIN:
                    print(f"User {user.email} is not an admin (role: {user.role.value})")
                    return False
                
                if not user.is_active:
                    print(f"User {user.email} is not active")
                    return False
                
                # Store user info in session
                request.session.update({"admin_user_id": user.id, "admin_email": user.email})
                print(f"Admin login successful: {user.email}")
                return True
            except Exception as e:
                print(f"Database error during login: {e}")
                import traceback
                traceback.print_exc()
                return False
            finally:
                db.close()
        except Exception as e:
            print(f"Login form error: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        admin_user_id = request.session.get("admin_user_id")
        if not admin_user_id:
            return False
        
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == admin_user_id).first()
            if not user or user.role != UserRole.ADMIN or not user.is_active:
                request.session.clear()
                return False
            return True
        finally:
            db.close()


from app.core.config import settings

# Create authentication backend with custom login template support
authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY)


class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"
    
    column_list = [User.id, User.email, User.username, User.role, User.is_active, User.created_at]
    column_details_list = [User.id, User.email, User.username, User.role, User.is_active, User.created_at, User.updated_at]
    column_searchable_list = [User.email, User.username]
    column_sortable_list = [User.id, User.email, User.created_at]
    
    # Use form_excluded_columns instead of form_columns to exclude password and timestamps
    form_excluded_columns = [User.hashed_password, User.created_at, User.updated_at]
    
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    
    async def on_model_change(self, data: dict, model: User, is_created: bool, request: Request) -> None:
        """Handle password hashing when creating/updating users"""
        # Password handling is done via form, but we need to ensure hashed_password is set
        if is_created and "hashed_password" not in data:
            # Set a default password if creating new user without password
            from app.core.security import get_password_hash
            data["hashed_password"] = get_password_hash("changeme123")
    
    def scaffold_form(self):
        """Add password field to form"""
        from wtforms import PasswordField, StringField
        from wtforms.validators import Optional, Email, Length
        
        form_class = super().scaffold_form()
        
        # Add password field for new users
        form_class.password = PasswordField(
            "Password (required for new users, optional for updates)",
            validators=[Optional(), Length(min=6)]
        )
        
        return form_class
    
    async def insert_model(self, request: Request, data: dict) -> None:
        """Handle password hashing on insert"""
        if "password" in data and data["password"]:
            from app.core.security import get_password_hash
            data["hashed_password"] = get_password_hash(data["password"])
            del data["password"]
        elif "hashed_password" not in data:
            from app.core.security import get_password_hash
            data["hashed_password"] = get_password_hash("changeme123")
        
        await super().insert_model(request, data)
    
    async def update_model(self, request: Request, pk: int, data: dict) -> None:
        """Handle password hashing on update"""
        if "password" in data and data["password"]:
            from app.core.security import get_password_hash
            data["hashed_password"] = get_password_hash(data["password"])
            del data["password"]
        # If password is not provided, don't update it
        
        await super().update_model(request, pk, data)


class ContentAdmin(ModelView, model=Content):
    name = "Content"
    name_plural = "Content"
    icon = "fa-solid fa-video"
    
    column_list = [
        Content.id,
        Content.title,
        Content.content_type,
        Content.is_premium,
        Content.is_active,
        Content.views_count,
        Content.created_at
    ]
    column_details_list = [
        Content.id,
        Content.title,
        Content.description,
        Content.content_type,
        Content.file_url,
        Content.thumbnail_url,
        Content.duration,
        Content.is_premium,
        Content.is_active,
        Content.views_count,
        Content.uploaded_by,
        Content.created_at,
        Content.updated_at
    ]
    column_searchable_list = [Content.title, Content.description]
    column_sortable_list = [Content.id, Content.created_at, Content.views_count]
    
    form_columns = [
        Content.title,
        Content.description,
        Content.content_type,
        Content.file_url,
        Content.thumbnail_url,
        Content.duration,
        Content.is_premium,
        Content.is_active,
        Content.uploaded_by
    ]
    
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    
    column_formatters = {
        Content.file_url: lambda m, a: f'<a href="{m.file_url}" target="_blank">View File</a>' if m.file_url else '',
        Content.thumbnail_url: lambda m, a: f'<a href="{m.thumbnail_url}" target="_blank">View Thumbnail</a>' if m.thumbnail_url else '',
    }
    
    column_formatters_detail = {
        Content.file_url: lambda m, a: f'<a href="{m.file_url}" target="_blank">{m.file_url}</a>' if m.file_url else '',
        Content.thumbnail_url: lambda m, a: f'<a href="{m.thumbnail_url}" target="_blank">{m.thumbnail_url}</a>' if m.thumbnail_url else '',
    }

