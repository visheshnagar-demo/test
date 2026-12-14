from datetime import datetime, timedelta
from typing import Optional, Tuple
import bcrypt
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from server.config import settings
from server.models.user import User


def get_password_hash(password: str) -> str:
    """Hash a plaintext password using bcrypt with 72-byte safety truncation."""
    pwd_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    try:
        pwd_bytes = plain_password.encode("utf-8")[:72]
        hash_bytes = hashed_password.encode("utf-8")
        return bcrypt.checkpw(pwd_bytes, hash_bytes)
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a signed JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    expected_role: Optional[str] = None,
) -> Tuple[Optional[User], Optional[str]]:
    """
    Authenticate user by email and password.
    Returns (User, None) on success.
    Returns (None, error_reason) on failure:
      - 'invalid_credentials' if email not found or password incorrect or user inactive
      - 'role_mismatch' if user found but role does not match expected_role
    """
    user = db.query(User).filter(User.email == email.lower().strip()).first()
    if not user:
        return None, "invalid_credentials"

    if not verify_password(password, user.hashed_password):
        return None, "invalid_credentials"

    if not user.is_active:
        return None, "account_inactive"

    if expected_role:
        normalized_expected = expected_role.lower().strip()
        normalized_user_role = user.role.lower().strip()
        if (
            normalized_expected != normalized_user_role
            and normalized_user_role != "admin"
        ):
            return None, "role_mismatch"

    return user, None
