from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Literal
from enum import Enum


class FoodSource(str, Enum):
    USDA = "usda"
    EDAMAM = "edamam"
    INDIAN_DATASET = "indian_dataset"
    USER_GENERATED = "user_generated"


class Nutrient(BaseModel):
    name: str
    amount: float
    unit: str
    source: Optional[FoodSource] = None
    provider_id: Optional[str] = None
    is_estimated: bool = False


class FoodItem(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    servings_per_container: Optional[float] = None
    serving_size: Optional[float] = None
    serving_unit: Optional[str] = None
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    source: FoodSource
    provider_id: Optional[str] = None
    nutrients: List[Nutrient] = Field(default_factory=list)
    data_retrieved_date: Optional[datetime] = None
    license_info: Optional[str] = None

    class Config:
        from_attributes = True


class FoodSearch(BaseModel):
    query: str
    max_results: int = 10
    page: int = 1


class FoodSearchResult(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    source: FoodSource
    provider_id: Optional[str] = None


class MealItemBase(BaseModel):
    food_id: str
    food_name: str
    portion_grams: float
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None


class MealItemCreate(MealItemBase):
    preparation_notes: Optional[str] = None


class MealItemResponse(MealItemBase):
    id: str
    meal_plan_id: str
    preparation_notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RecipeBase(BaseModel):
    name: str
    description: Optional[str] = None
    ingredients: List[MealItemBase] = Field(default_factory=list)
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    total_time_minutes: Optional[int] = None
    servings: Optional[int] = None
    instructions: Optional[str] = None
    source: Optional[FoodSource] = None
    provider_id: Optional[str] = None


class RecipeCreate(RecipeBase):
    pass


class RecipeResponse(RecipeBase):
    id: str
    total_calories: Optional[float] = None
    total_protein_g: Optional[float] = None
    total_carbs_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True