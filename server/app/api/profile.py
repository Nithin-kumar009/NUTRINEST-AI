from fastapi import APIRouter, Depends, HTTPException, status
from app.api.auth import get_current_user
from app.schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse
from app.core.database import get_supabase_admin
from typing import Annotated
from datetime import datetime

router = APIRouter()


async def get_user_id(current_user: dict = Depends(get_current_user)) -> str:
    """Extract user ID from authenticated user."""
    return current_user["id"]


@router.post("/", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    profile_in: ProfileCreate,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Create user profile."""
    supabase = get_supabase_admin()

    existing = supabase.from_("profiles").select("*").eq("user_id", user_id).execute()

    if existing.get("data"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists",
        )

    profile_data = profile_in.model_dump(exclude_none=True)
    profile_data["user_id"] = user_id

    response = supabase.from_("profiles").insert(profile_data).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    if not response.get("data"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Profile creation failed",
        )

    return ProfileResponse.model_validate(response["data"][0])


@router.get("/", response_model=ProfileResponse)
async def get_profile(user_id: Annotated[str, Depends(get_user_id)]):
    """Get user profile."""
    supabase = get_supabase_admin()

    response = supabase.from_("profiles").select("*").eq("user_id", user_id).execute()

    if response.get("error") or not response.get("data"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    return ProfileResponse.model_validate(response["data"][0])


@router.put("/", response_model=ProfileResponse)
async def update_profile(
    profile_in: ProfileUpdate,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Update user profile."""
    supabase = get_supabase_admin()

    update_data = profile_in.model_dump(exclude_unset=True, exclude_none=True)
    update_data["updated_at"] = datetime.utcnow().isoformat()

    response = supabase.from_("profiles").update(update_data).eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    if not response.get("data"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    return ProfileResponse.model_validate(response["data"][0])