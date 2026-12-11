from fastapi import APIRouter, Depends, HTTPException, status
from app.api.auth import get_current_user
from app.schemas.health import (
    HealthConditionCreate,
    HealthConditionResponse,
    AllergyCreate,
    AllergyResponse,
    DietaryPreferenceCreate,
    DietaryPreferenceResponse,
    FoodIntoleranceCreate,
    FoodIntoleranceResponse,
)
from app.core.database import get_supabase_admin
from typing import Annotated

router = APIRouter()


async def get_user_id(current_user: dict = Depends(get_current_user)) -> str:
    """Extract user ID from authenticated user."""
    return current_user["id"]


@router.post("/conditions", response_model=HealthConditionResponse, status_code=status.HTTP_201_CREATED)
async def create_health_condition(
    condition_in: HealthConditionCreate,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Create a health condition for the user."""
    supabase = get_supabase_admin()

    data = condition_in.model_dump(exclude_none=True)
    data["user_id"] = user_id

    response = supabase.from_("user_health_conditions").insert(data).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return HealthConditionResponse(
        id=response["data"][0]["id"],
        user_id=user_id,
        condition_name=response["data"][0]["condition_name"],
        is_active=response["data"][0]["is_active"],
        notes=response["data"][0].get("notes"),
        created_at=response["data"][0].get("created_at"),
    )


@router.get("/conditions", response_model=list[HealthConditionResponse])
async def list_health_conditions(user_id: Annotated[str, Depends(get_user_id)]):
    """List user's health conditions."""
    supabase = get_supabase_admin()

    response = supabase.from_("user_health_conditions").select("*").eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return [
        HealthConditionResponse(
            id=item["id"],
            user_id=user_id,
            condition_name=item["condition_name"],
            is_active=item["is_active"],
            notes=item.get("notes"),
            created_at=item.get("created_at"),
        )
        for item in response.get("data", [])
    ]


@router.delete("/conditions/{condition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_health_condition(
    condition_id: str,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Delete a health condition."""
    supabase = get_supabase_admin()

    response = supabase.from_("user_health_conditions").delete().eq("id", condition_id).eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return None


@router.post("/allergies", response_model=AllergyResponse, status_code=status.HTTP_201_CREATED)
async def create_allergy(
    allergy_in: AllergyCreate,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Create a food allergy for the user."""
    supabase = get_supabase_admin()

    data = allergy_in.model_dump(exclude_none=True)
    data["user_id"] = user_id

    response = supabase.from_("allergies").insert(data).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return AllergyResponse(
        id=response["data"][0]["id"],
        user_id=user_id,
        allergen_name=response["data"][0]["allergen_name"],
        severity=response["data"][0]["severity"],
        reaction_notes=response["data"][0].get("reaction_notes"),
        created_at=response["data"][0].get("created_at"),
    )


@router.get("/allergies", response_model=list[AllergyResponse])
async def list_allergies(user_id: Annotated[str, Depends(get_user_id)]):
    """List user's allergies."""
    supabase = get_supabase_admin()

    response = supabase.from_("allergies").select("*").eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return [
        AllergyResponse(
            id=item["id"],
            user_id=user_id,
            allergen_name=item["allergen_name"],
            severity=item["severity"],
            reaction_notes=item.get("reaction_notes"),
            created_at=item.get("created_at"),
        )
        for item in response.get("data", [])
    ]


@router.delete("/allergies/{allergy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_allergy(
    allergy_id: str,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Delete an allergy."""
    supabase = get_supabase_admin()

    response = supabase.from_("allergies").delete().eq("id", allergy_id).eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return None


@router.delete("/dietary-preferences/{preference_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dietary_preference(
    preference_id: str,
    user_id: Annotated[str, Depends(get_user_id)],
):
    """Delete a dietary preference."""
    supabase = get_supabase_admin()

    response = supabase.from_("dietary_preferences").delete().eq("id", preference_id).eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response["error"]["message"],
        )

    return None