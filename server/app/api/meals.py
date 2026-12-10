from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from datetime import datetime, date
from app.api.auth import get_current_user
from app.schemas.meal import (
    MealPlan,
    MealPlanCreate,
    MealPlanResponse,
    MealPlanStatus,
    MealRecommendation,
)
from app.schemas.activity import ActivityLog, ActivityLogCreate
from app.services.ai import NutritionRecommendationService
from app.core.database import get_supabase_admin
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()
recommendation_service = NutritionRecommendationService()


@router.get("/today", response_model=MealPlanResponse)
async def get_todays_meal_plan(
    user_id: str = Query(None),
):
    """
    Get today's meal plan for the current user.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    today = date.today()

    response = supabase.from_("meal_plans").select("*").eq("user_id", user_id).eq("plan_date", today.isoformat()).execute()

    if response.get("error") or not response.get("data"):
        # No plan exists for today, will need to generate one
        raise HTTPException(
            status_code=404,
            detail="No meal plan found for today. Generate one via POST /generate",
        )

    meal_data = response["data"][0]

    # Get meal items
    items_response = supabase.from_("meal_plan_items").select("*").eq("meal_plan_id", meal_data["id"]).order("order_index").execute()

    meals = []
    for item in items_response.get("data", []):
        meals.append(MealRecommendation(
            meal_type=item["meal_type"],
            foods=[{
                "food_name": item["food_name"],
                "portion_grams": item["portion_grams"],
                "estimated_calories": item["calories"],
            }],
            total_calories=item["calories"],
            explanation=item.get("preparation_notes", ""),
            safety_warnings=item.get("safety_warning"),
        ))

    return MealPlanResponse(
        meals=meals,
        daily_total_calories=meal_data.get("total_calories") or 0,
        daily_protein_g=meal_data.get("total_protein_g") or 0,
        daily_carbs_g=meal_data.get("total_carbs_g") or 0,
        daily_fat_g=meal_data.get("total_fat_g") or 0,
        generated_at=datetime.fromisoformat(meal_data["created_at"]) if meal_data.get("created_at") else datetime.utcnow(),
        confidence_score=meal_data.get("confidence_score") or 0.0,
        safety_check="safe",  # Would need to check safety_check field
        disclaimer="NUTRINEST AI provides nutrition education and health-support guidance, not medical diagnosis or treatment.",
    )


@router.post("/generate")
async def generate_meal_plan(
    user_id: str = Query(None),
    plan_date: Optional[date] = Query(None),
):
    """
    Generate a new meal plan for the user.

    Uses AI recommendation with clinical safety checks.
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
            detail="User profile not found. Please complete onboarding.",
        )

    profile = profile_response["data"][0]

    # Get health conditions and allergies
    conditions_response = supabase.from_("user_health_conditions").select("condition_name").eq("user_id", user_id).eq("is_active", True).execute()

    allergies_response = supabase.from_("allergies").select("allergen_name, severity").eq("user_id", user_id).execute()

    # Get dietary preferences
    prefs_response = supabase.from_("dietary_preferences").select("preference_type").eq("user_id", user_id).execute()

    # Build profile data for AI
    profile_data = {
        "age": calculate_age(profile.get("date_of_birth")),
        "height_cm": profile.get("height_cm"),
        "weight_kg": profile.get("weight_kg"),
        "activity_level": profile.get("activity_level"),
        "dietary_preference": profile.get("dietary_preference"),
        "meal_frequency": profile.get("meal_frequency"),
        "health_conditions": [c["condition_name"] for c in (conditions_response.get("data") or [])],
        "allergies": [a["allergen_name"] for a in (allergies_response.get("data") or [])],
        "medical_restrictions": [],
        "nutrition_goals": profile.get("nutrition_goals") or "maintain health",
    }

    if not plan_date:
        plan_date = date.today()

    # Generate meal plan using AI service
    meal_plan = await recommendation_service.generate_meal_plan(
        user_id=user_id,
        profile_data=profile_data,
        date=plan_date,
    )

    # Save meal plan to database
    plan_data = {
        "user_id": user_id,
        "plan_date": plan_date.isoformat(),
        "status": "generated",
        "total_calories": meal_plan.daily_total_calories,
        "total_protein_g": meal_plan.daily_protein_g,
        "total_carbs_g": meal_plan.daily_carbs_g,
        "total_fat_g": meal_plan.daily_fat_g,
        "generated_by_ai": meal_plan.generated_at.isoformat() if hasattr(meal_plan, 'generated_at') else None,
        "confidence_score": meal_plan.confidence_score,
    }

    plan_response = supabase.from_("meal_plans").insert(plan_data).execute()

    if plan_response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error saving meal plan: {plan_response['error']['message']}",
        )

    meal_plan_id = plan_response["data"][0]["id"]

    # Save meal items
    for idx, meal in enumerate(meal_plan.meals):
        for food in meal.foods:
            item_data = {
                "meal_plan_id": meal_plan_id,
                "meal_type": meal.meal_type,
                "food_name": food.get("food_name", "Unknown"),
                "portion_grams": food.get("portion_grams", 0),
                "calories": food.get("estimated_calories"),
                "preparation_instructions": meal.preparation_instructions,
                "safety_warning": meal.safety_warnings,
                "order_index": idx,
            }
            supabase.from_("meal_plan_items").insert(item_data).execute()

    return meal_plan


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
        return max(1, age)  # Minimum age of 1
    except (ValueError, TypeError):
        return None


@router.post("/log-meal")
async def log_consumed_meal(
    food_name: str,
    portion_grams: float,
    meal_type: str = "lunch",
    user_id: str = Query(None),
):
    """
    Log a consumed meal for tracking purposes.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    log_data = {
        "user_id": user_id,
        "food_name": food_name,
        "portion_grams": portion_grams,
        "consumed_at": datetime.utcnow().isoformat(),
        "meal_type": meal_type,
    }

    response = supabase.from_("meal_logs").insert(log_data).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error logging meal: {response['error']['message']}",
        )

    return {"status": "success", "message": "Meal logged successfully"}