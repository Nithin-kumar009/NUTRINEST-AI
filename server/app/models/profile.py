from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import BaseModel
import enum


class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class ActivityLevelEnum(str, enum.Enum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTREMELY_ACTIVE = "extremely_active"


class DietaryPreferenceEnum(str, enum.Enum):
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    NON_VEGETARIAN = "non_vegetarian"
    EGG_LOVING = "egg_loving"
    OMNIVORE = "omnivore"
    OTHER = "other"


class MealFrequencyEnum(str, enum.Enum):
    ONE = "one"
    TWO = "two"
    THREE = "three"
    FOUR = "four"
    FIVE_SIX = "five_six"


class Profile(BaseModel):
    __tablename__ = "profiles"

    user_id = Column(String, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    gender = Column(Enum(GenderEnum), nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    activity_level = Column(Enum(ActivityLevelEnum), nullable=False, default=ActivityLevelEnum.SEDENTARY)
    dietary_preference = Column(Enum(DietaryPreferenceEnum), nullable=False, default=DietaryPreferenceEnum.OMNIVORE)
    meal_frequency = Column(Enum(MealFrequencyEnum), nullable=False, default=MealFrequencyEnum.THREE)
    nutrition_goals = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Computed properties (calculated at query time)
    @property
    def age(self) -> int | None:
        if self.date_of_birth:
            return (datetime.utcnow() - self.date_of_birth).days // 365
        return None

    @property
    def bmi(self) -> float | None:
        if self.height_cm and self.weight_kg and self.height_cm > 0:
            height_m = self.height_cm / 100
            return self.weight_kg / (height_m * height_m)
        return None