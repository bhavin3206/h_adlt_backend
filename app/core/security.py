from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from app.core.config import settings

# Workaround for passlib bug detection issue with bcrypt 72-byte limit
# Patch bcrypt.hashpw to truncate passwords to 72 bytes before hashing
import bcrypt as _bcrypt

# Store original hashpw
_original_hashpw = _bcrypt.hashpw

def _patched_hashpw(secret, salt):
    """Patched hashpw that truncates passwords to 72 bytes"""
    if isinstance(secret, bytes):
        if len(secret) > 72:
            secret = secret[:72]
    elif isinstance(secret, str):
        secret_bytes = secret.encode('utf-8')
        if len(secret_bytes) > 72:
            secret = secret_bytes[:72]
        else:
            secret = secret_bytes
    return _original_hashpw(secret, salt)

# Apply the patch to bcrypt module BEFORE importing CryptContext
_bcrypt.hashpw = _patched_hashpw

# Now import CryptContext after patching bcrypt
from passlib.context import CryptContext

# Initialize password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against bcrypt hash.
    Bcrypt has a 72-byte limit, so we truncate if necessary.
    """
    try:
        # Convert to bytes to check length
        password_bytes = plain_password.encode('utf-8')
        if len(password_bytes) > 72:
            # Truncate to 72 bytes (bcrypt limit)
            plain_password = password_bytes[:72].decode('utf-8', errors='ignore')
        return pwd_context.verify(plain_password, hashed_password)
    except (ValueError, Exception):
        # If verification fails, return False
        return False

def get_password_hash(password: str) -> str:
    """
    Hash password using bcrypt.
    Bcrypt has a 72-byte limit, so we truncate if necessary.
    """
    # Convert to bytes to check length
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        # Truncate to 72 bytes (bcrypt limit)
        password = password_bytes[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
