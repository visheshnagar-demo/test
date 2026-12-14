import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from server.config import settings
from server.database import get_db
from server.dependencies.auth import get_current_user
from server.models.user import User
from server.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from server.schemas.user import UserResponse
from server.services.auth import (
    authenticate_user,
    create_access_token,
    get_password_hash,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate User and Issue JWT Token",
    description="Authenticates doctor, patient, or admin credentials with optional role verification.",
)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate doctor or patient and issue access token."""
    user, error_reason = authenticate_user(
        db=db,
        email=login_data.email,
        password=login_data.password,
        expected_role=login_data.role,
    )

    if error_reason == "role_mismatch":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Role mismatch: user credentials do not match the selected role '{login_data.role}'",
            headers={"WWW-Authenticate": "Bearer"},
        )
    elif error_reason == "account_inactive":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated. Please contact hospital administration.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    elif error_reason == "invalid_credentials" or user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate JWT Token
    token_payload = {
        "sub": user.email,
        "id": user.id,
        "name": user.name,
        "role": user.role,
    }
    access_token = create_access_token(data=token_payload)
    expires_in_seconds = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=expires_in_seconds,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register New User (Doctor or Patient)",
)
def register(register_data: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new patient or doctor in the hospital system."""
    normalized_email = register_data.email.lower().strip()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists",
        )

    hashed_pw = get_password_hash(register_data.password)
    role = register_data.role.lower().strip() if register_data.role else "patient"

    new_user = User(
        id=str(uuid.uuid4()),
        email=normalized_email,
        hashed_password=hashed_pw,
        name=register_data.name.strip(),
        role=role,
        phone=register_data.phone,
        specialization=register_data.specialization,
        is_active=True,
        is_verified=True,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return UserResponse.model_validate(new_user)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get Current Authenticated User Details",
)
def get_me(current_user: User = Depends(get_current_user)):
    """Return profile details for the currently authenticated user."""
    return UserResponse.model_validate(current_user)


@router.post(
    "/logout",
    summary="User Logout",
)
def logout(current_user: User = Depends(get_current_user)):
    """Acknowledge user logout and session termination."""
    return {"detail": "Logged out successfully", "user_id": current_user.id}
