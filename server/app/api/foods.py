from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from app.api.auth import get_current_user
from app.schemas.food import FoodItem, FoodSearch
from app.services.nutrition import NutritionService, Nutrient, FoodSource
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()
nutrition_service = NutritionService()


async def get_user_id(current_user: dict = Depends(get_current_user)) -> str:
    """Extract user ID from authenticated user."""
    return current_user["id"]


@router.get("/search", response_model=List[FoodItem])
async def search_foods(
    query: str = Query(..., min_length=1, max_length=100),
    max_results: int = Query(10, ge=1, le=50),
    user_id: str = Depends(get_user_id),
):
    """
    Search for food items by name or keyword.

    Returns nutrition data traceable to USDA, Edamam, or Indian datasets.
    """
    try:
        results = await nutrition_service.search_food(query, max_results)
        return [r.food for r in results]
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching foods: {str(e)}",
        )


@router.get("/{food_id}", response_model=FoodItem)
async def get_food_details(food_id: str, user_id: str = Depends(get_user_id)):
    """
    Get detailed nutritional information for a specific food.

    Food IDs are in format: usda_<id>, edamam_<id>, or indian_<name>
    """
    food = await nutrition_service.get_food_nutrition(food_id)

    if not food:
        raise HTTPException(
            status_code=404,
            detail=f"Food '{food_id}' not found in any nutrition database",
        )

    return food


@router.get("/provider-status")
async def get_provider_status(user_id: str = Depends(get_user_id)):
    """
    Get status of all nutrition data providers.

    Useful for checking if USDA or Edamam API keys are configured.
    """
    return nutrition_service.get_provider_status()


@router.get("/nutrition/{food_id}/per-serving")
async def get_nutrition_per_serving(
    food_id: str,
    serving_grams: float,
    user_id: str = Depends(get_user_id),
):
    """
    Calculate nutrition values for a given serving size.

    Args:
        food_id: Unique food identifier
        serving_grams: Target serving size in grams
    """
    food = await nutrition_service.get_food_nutrition(food_id)

    if not food:
        raise HTTPException(
            status_code=404,
            detail=f"Food '{food_id}' not found",
        )

    result = nutrition_service.calculate_nutrition_per_serving(food, serving_grams)

    # Add traceability info
    result["data_source"] = {
        "provider": food.source.value,
        "provider_id": food.provider_id,
        "retrieval_date": food.data_retrieved_date.isoformat() if food.data_retrieved_date else None,
        "license_info": food.license_info,
    }

    return result


@router.get("/nutrition/{food_id}/trace")
async def get_data_trace(food_id: str, user_id: str = Depends(get_user_id)):
    """
    Get complete source metadata for data traceability requirements.
    """
    food = await nutrition_service.get_food_nutrition(food_id)

    if not food:
        raise HTTPException(
            status_code=404,
            detail=f"Food '{food_id}' not found",
        )

    return nutrition_service.trace_data_source(food)