from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import get_settings
from app.schemas.auth import UserCreate, UserResponse, Token
from app.core.database import get_supabase_admin, get_supabase_anon
from typing import Annotated
import httpx

router = APIRouter()
settings = get_settings()
bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]
) -> dict:
    """Extract and validate user from Supabase JWT token."""
    token = credentials.credentials
    headers = {
        "Authorization": f"Bearer {token}",
        "apikey": settings.SUPABASE_ANON_KEY,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.SUPABASE_URL}/auth/v1/user",
            headers=headers,
            timeout=10.0,
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return response.json()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_in: UserCreate):
    """Register a new user."""
    supabase = get_supabase_admin()

    existing_user = supabase.auth.admin.get_user_by_email(user_in.email)
    if existing_user.get("user"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already registered",
        )

    response = supabase.auth.admin.create_user(
        email=user_in.email,
        password=user_in.password,
        user_metadata={"full_name": user_in.full_name},
    )

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    user = response.get("data")
    return UserResponse(
        id=user["id"],
        email=user["email"],
        full_name=user["user_metadata"].get("full_name", ""),
        created_at=user["created_at"],
        is_active=user["confirmed"],
    )


@router.post("/login", response_model=Token)
async def login_user(email: str, password: str):
    """Login and get access token."""
    supabase = get_supabase_anon()

    response = supabase.auth.sign_in_with_password(
        email=email,
        password=password,
    )

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    session = response.get("data", {})
    return Token(
        access_token=session.get("access_token", ""),
        token_type="bearer",
    )


@router.post("/logout")
async def logout_user(current_user: dict = Depends(get_current_user)):
    """Logout user and revoke token."""
    supabase = get_supabase_anon()

    response = supabase.auth.sign_out()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile."""
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["user_metadata"].get("full_name", ""),
        created_at=current_user["created_at"],
        is_active=True,
    )