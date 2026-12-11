from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List, Literal
from enum import Enum


class MealType(str, Enum):
    BREAKFAST = "breakfast"
    MID_MORNING_SNACK = "mid_morning_snack"
    LUNCH = "lunch"
    EVENING_SNACK = "evening_snack"
    DINNER = "dinner"


class MealPlanStatus(str, Enum):
    DRAFT = "draft"
    GENERATED = "generated"
    ACCEPTED = "accepted"
    REGENERATED = "regenerated"


class MealPlanBase(BaseModel):
    plan_date: date
    notes: Optional[str] = Field(None, max_length=1000)
    status: MealPlanStatus = MealPlanStatus.DRAFT


class MealPlanCreate(MealPlanBase):
    user_id: str


class MealPlanResponse(MealPlanBase):
    id: str
    user_id: str
    total_calories: Optional[float] = None
    total_protein_g: Optional[float] = None
    total_carbs_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Alias for backwards compatibility
MealPlan = MealPlanResponse


class MealPlanMeal(BaseModel):
    meal_type: MealType
    items: List[dict] = Field(default_factory=list)
    total_calories: Optional[float] = None
    preparation_instructions: Optional[str] = None
    explanation: Optional[str] = None
    safety_warnings: Optional[str] = None


class WeeklyMealPlan(BaseModel):
    start_date: date
    end_date: date
    meals_by_day: dict
    generated_by_ai: Optional[str] = None
    confidence_score: Optional[float] = Field(None, ge=0, le=1)


class MealRecommendation(BaseModel):
    meal_type: MealType
    food_name: str
    portion_grams: float
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    preparation_instructions: Optional[str] = None
    explanation: Optional[str] = None
    safety_warnings: Optional[str] = None
    is_alternative: bool = False
    alternative_to: Optional[str] = None


class MealItem(BaseModel):
    """Individual food item in a meal."""
    food_name: str
    portion_grams: float
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    preparation_instructions: Optional[str] = None