"""Authentication API routes."""

from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate, User as UserSchema, Token, LoginRequest, 
    RefreshTokenRequest, PasswordChangeRequest, UserUpdate
)
from app.services.auth_service import (
    authenticate_user, create_tokens_for_user, get_password_hash, 
    verify_token, get_user_by_email, get_current_user, get_current_active_user
)

router = APIRouter()


@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> UserSchema:
    """
    Register a new user account.
    
    Creates a new user with hashed password and default patient role.
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email address is already registered"
        )
    
    # Check username if provided
    if user_data.username:
        existing_username = await db.execute(
            select(User).where(User.username == user_data.username)
        )
        if existing_username.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is already taken"
            )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        phone_number=user_data.phone_number,
        date_of_birth=user_data.date_of_birth,
        hashed_password=hashed_password,
        role=user_data.role,
        is_active=True,
        is_verified=False,  # Email verification can be added later
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return UserSchema.model_validate(new_user)


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Authenticate user and return JWT tokens.
    
    Returns access token and refresh token for valid credentials.
    """
    user = await authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login time
    user.last_login_at = datetime.utcnow()
    await db.commit()
    
    # Create tokens
    tokens = create_tokens_for_user(user)
    return Token(**tokens)


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Refresh access token using refresh token.
    
    Returns new access token and refresh token.
    """
    try:
        # Verify refresh token
        token_data = await verify_token(refresh_data.refresh_token, "refresh")
        
        # Get user
        user = await get_user_by_email(db, token_data.email)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new tokens
        tokens = create_tokens_for_user(user)
        return Token(**tokens)
        
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.get("/me", response_model=UserSchema)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
) -> UserSchema:
    """
    Get current authenticated user information.
    
    Returns user profile data for the authenticated user.
    """
    return UserSchema.model_validate(current_user)


@router.put("/me", response_model=UserSchema)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserSchema:
    """
    Update current user profile.
    
    Allows users to update their profile information.
    """
    # Check if email is being changed and already exists
    if user_update.email and user_update.email != current_user.email:
        existing_user = await get_user_by_email(db, user_update.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email address is already registered"
            )
        current_user.email = user_update.email
    
    # Check username
    if user_update.username and user_update.username != current_user.username:
        existing_username = await db.execute(
            select(User).where(User.username == user_update.username)
        )
        if existing_username.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is already taken"
            )
        current_user.username = user_update.username
    
    # Update other fields
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    if user_update.phone_number is not None:
        current_user.phone_number = user_update.phone_number
    if user_update.date_of_birth is not None:
        current_user.date_of_birth = user_update.date_of_birth
    
    await db.commit()
    await db.refresh(current_user)
    
    return UserSchema.model_validate(current_user)


@router.post("/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Change user password.
    
    Requires current password for verification.
    """
    from app.services.auth_service import verify_password
    
    # Verify current password
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.hashed_password = get_password_hash(password_data.new_password)
    await db.commit()
    
    return {"message": "Password updated successfully"}


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """
    Logout user.
    
    Note: In a more complete implementation, you might want to 
    blacklist the JWT token or store it in Redis for invalidation.
    """
    # In a production system, you would typically:
    # 1. Add the token to a blacklist
    # 2. Clear any user sessions from Redis
    # 3. Log the logout event
    
    return {"message": "Successfully logged out"}


@router.delete("/me")
async def delete_account(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Delete user account.
    
    Soft delete by setting is_active to False.
    """
    # Soft delete
    current_user.is_active = False
    await db.commit()
    
    return {"message": "Account deactivated successfully"}