from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from datetime import datetime, date, timedelta
from app.api.auth import get_current_user
from app.schemas.activity import ActivityLog, ActivityLogCreate, WeeklyExercisePlan, ExerciseRecommendation, ActivityType, Intensity
from app.services.ai import ExerciseRecommendationService
from app.core.database import get_supabase_admin
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()
exercise_service = ExerciseRecommendationService()


@router.get("/recommendations", response_model=WeeklyExercisePlan)
async def get_exercise_recommendations(
    user_id: str = Query(None),
):
    """
    Get personalized exercise recommendations for the week.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    # Get user profile for personalization
    profile_response = supabase.from_("profiles").select("*").eq("user_id", user_id).execute()

    if profile_response.get("error") or not profile_response.get("data"):
        raise HTTPException(
            status_code=404,
            detail="User profile not found",
        )

    profile = profile_response["data"][0]

    # Get health conditions for safety checks
    conditions_response = supabase.from_("user_health_conditions").select("condition_name").eq("user_id", user_id).eq("is_active", True).execute()

    health_conditions = [c["condition_name"] for c in (conditions_response.get("data") or [])]

    profile_data = {
        "activity_level": profile.get("activity_level"),
        "age": calculate_age(profile.get("date_of_birth")),
        "health_conditions": health_conditions,
    }

    return await exercise_service.generate_weekly_plan(user_id, profile_data)


@router.post("/log")
async def log_activity(
    log_in: ActivityLogCreate,
    user_id: str = Query(None),
):
    """
    Log a physical activity.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    log_data = log_in.model_dump(exclude_none=True)
    log_data["user_id"] = user_id

    response = supabase.from_("activity_logs").insert(log_data).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error logging activity: {response['error']['message']}",
        )

    return {
        "id": response["data"][0]["id"],
        "activity_type": log_data["activity_type"],
        "duration_minutes": log_data["duration_minutes"],
        "intensity": log_data["intensity"],
    }


@router.get("/history", response_model=List[ActivityLog])
async def get_activity_history(
    user_id: str = Query(None),
    days: int = Query(7, ge=1, le=365),
):
    """
    Get activity history for the past N days.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    cutoff_date = (date.today() - timedelta(days=days)).isoformat()

    response = supabase.from_("activity_logs").select("*").eq("user_id", user_id).gte("activity_date", cutoff_date).order("activity_date", desc=True).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching activity history: {response['error']['message']}",
        )

    return [
        ActivityLog(
            id=item["id"],
            activity_type=item["activity_type"],
            duration_minutes=item["duration_minutes"],
            intensity=item["intensity"],
            distance_km=item.get("distance_km"),
            calories_burned=item.get("calories_burned"),
            notes=item.get("notes"),
            activity_date=item["activity_date"],
        )
        for item in response.get("data", [])
    ]


@router.delete("/{log_id}")
async def delete_activity_log(
    log_id: str,
    user_id: str = Query(None),
):
    """
    Delete an activity log.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    response = supabase.from_("activity_logs").delete().eq("id", log_id).eq("user_id", user_id).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting activity log: {response['error']['message']}",
        )

    return {"status": "success", "message": "Activity log deleted"}


def calculate_age(date_of_birth: str) -> Optional[int]:
    """Calculate age from date of birth string."""
    if not date_of_birth:
        return None

    try:
        if isinstance(date_of_birth, str):
            dob = datetime.fromisoformat(date_of_birth.replace("Z", "+00:00"))
        else:
            dob = date_of_birth

        today = datetime.now(dob.tzinfo) if dob.tzinfo else datetime.utcnow()
        age = (today - dob).days // 365
        return max(1, age)
    except (ValueError, TypeError):
        return None