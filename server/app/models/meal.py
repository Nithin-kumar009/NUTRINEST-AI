from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.models.base import BaseModel
import enum


class MealTypeEnum(str, enum.Enum):
    BREAKFAST = "breakfast"
    MID_MORNING_SNACK = "mid_morning_snack"
    LUNCH = "lunch"
    EVENING_SNACK = "evening_snack"
    DINNER = "dinner"


class MealPlanStatusEnum(str, enum.Enum):
    DRAFT = "draft"
    GENERATED = "generated"
    ACCEPTED = "accepted"
    REGENERATED = "regenerated"


class MealPlan(BaseModel):
    __tablename__ = "meal_plans"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    plan_date = Column(DateTime, nullable=False)
    status = Column(Enum(MealPlanStatusEnum), default=MealPlanStatusEnum.DRAFT)
    notes = Column(Text, nullable=True)
    total_calories = Column(Float, nullable=True)
    total_protein_g = Column(Float, nullable=True)
    total_carbs_g = Column(Float, nullable=True)
    total_fat_g = Column(Float, nullable=True)
    generated_by_ai = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = relationship("MealPlanItem", back_populates="meal_plan", cascade="all, delete-orphan")


class MealPlanItem(BaseModel):
    __tablename__ = "meal_plan_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    meal_plan_id = Column(String, ForeignKey("meal_plans.id"), nullable=False)
    meal_type = Column(String(50), nullable=False)
    food_item_id = Column(String, ForeignKey("food_items.id"), nullable=True)
    food_name = Column(String(300), nullable=False)
    portion_grams = Column(Float, nullable=True)
    calories = Column(Float, nullable=True)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fat_g = Column(Float, nullable=True)
    preparation_instructions = Column(Text, nullable=True)
    preparation_notes = Column(Text, nullable=True)
    is_alternative = Column(Boolean, default=False)
    alternative_to = Column(String, nullable=True)
    safety_warning = Column(Text, nullable=True)
    order_index = Column(Integer, nullable=True)

    meal_plan = relationship("MealPlan", back_populates="items")
    food_item = relationship("FoodItem", back_populates="meals")


class MealLog(BaseModel):
    __tablename__ = "meal_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    meal_plan_item_id = Column(String, ForeignKey("meal_plan_items.id"), nullable=True)
    food_name = Column(String(300), nullable=False)
    portion_grams = Column(Float, nullable=True)
    consumed_at = Column(DateTime, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        {"sqlite_user_meal_unique": "UNIQUE(user_id, food_name, consumed_at)"},
    )


import uuid  # Added for default UUID generation