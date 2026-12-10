from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import BaseModel
import enum


class FoodSourceEnum(str, enum.Enum):
    USDA = "usda"
    EDAMAM = "edamam"
    INDIAN_DATASET = "indian_dataset"
    USER_GENERATED = "user_generated"


class FoodItem(BaseModel):
    __tablename__ = "food_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    search_terms = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    sub_category = Column(String(100), nullable=True)
    is_common_food = Column(Boolean, default=True)
    source = Column(Enum(FoodSourceEnum), nullable=False)
    provider_id = Column(String(200), nullable=True)
    data_retrieved_date = Column(DateTime, nullable=True)
    license_info = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    nutrients = relationship("FoodNutrient", back_populates="food_item", cascade="all, delete-orphan")
    meals = relationship("MealPlanItem", back_populates="food_item")


class FoodNutrient(BaseModel):
    __tablename__ = "food_nutrients"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    food_item_id = Column(String, ForeignKey("food_items.id"), nullable=False)
    nutrient_name = Column(String(100), nullable=False)
    amount_per_100g = Column(Float, nullable=True)
    amount_per_serving = Column(Float, nullable=True)
    unit = Column(String(50), nullable=True)
    is_estimated = Column(Boolean, default=False)
    source = Column(Enum(FoodSourceEnum), nullable=True)
    provider_nutrient_id = Column(String(200), nullable=True)

    food_item = relationship("FoodItem", back_populates="nutrients")


class FoodSourceRecord(BaseModel):
    __tablename__ = "food_source_records"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_name = Column(String(100), nullable=False)
    provider_record_id = Column(String(200), nullable=False)
    retrieval_date = Column(DateTime, nullable=True)
    dataset_version = Column(String(100), nullable=True)
    measurement_basis = Column(String(200), nullable=True)
    license_info = Column(String(500), nullable=True)

    __table_args__ = (
        {"sqlite_unique_provider": "UNIQUE(provider_name, provider_record_id)"},
    )


class Recipe(BaseModel):
    __tablename__ = "recipes"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    ingredients = relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan")
    prep_time_minutes = Column(Integer, nullable=True)
    cook_time_minutes = Column(Integer, nullable=True)
    total_time_minutes = Column(Integer, nullable=True)
    servings = Column(Integer, nullable=True)
    instructions = Column(Text, nullable=True)
    source = Column(Enum(FoodSourceEnum), nullable=True)
    provider_id = Column(String(200), nullable=True)
    total_calories = Column(Float, nullable=True)
    total_protein_g = Column(Float, nullable=True)
    total_carbs_g = Column(Float, nullable=True)
    total_fat_g = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class RecipeIngredient(BaseModel):
    __tablename__ = "recipe_ingredients"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    recipe_id = Column(String, ForeignKey("recipes.id"), nullable=False)
    food_item_id = Column(String, ForeignKey("food_items.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)
    order_index = Column(Integer, nullable=True)

    recipe = relationship("Recipe", back_populates="ingredients")


import uuid  # Added for default UUID generation