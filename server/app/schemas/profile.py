from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, Literal
from enum import Enum


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTREMELY_ACTIVE = "extremely_active"


class DietaryPreference(str, Enum):
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    NON_VEGETARIAN = "non_vegetarian"
    EGG_LOVING = "egg_loving"
    OMNIVORE = "omnivore"
    OTHER = "other"


class MealFrequency(str, Enum):
    ONE = "one"
    TWO = "two"
    THREE = "three"
    FOUR = "four"
    FIVE_SIX = "five_six"


class ProfileCreate(BaseModel):
    user_id: str
    full_name: str = Field(..., min_length=1, max_length=100)
    gender: Optional[Gender] = None
    date_of_birth: Optional[datetime] = None
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    activity_level: ActivityLevel = ActivityLevel.SEDENTARY
    dietary_preference: DietaryPreference = DietaryPreference.OMNIVORE
    meal_frequency: MealFrequency = MealFrequency.THREE
    nutrition_goals: Optional[str] = Field(None, max_length=500)

    @field_validator("height_cm", "weight_kg")
    @classmethod
    def validate_positive(cls, v: float) -> float:
        if v is not None and v <= 0:
            raise ValueError("Value must be positive")
        return v


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    gender: Optional[Gender] = None
    date_of_birth: Optional[datetime] = None
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    activity_level: Optional[ActivityLevel] = None
    dietary_preference: Optional[DietaryPreference] = None
    meal_frequency: Optional[MealFrequency] = None
    nutrition_goals: Optional[str] = Field(None, max_length=500)


class ProfileResponse(BaseModel):
    user_id: str
    full_name: str
    gender: Optional[Gender] = None
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    activity_level: ActivityLevel
    dietary_preference: DietaryPreference
    meal_frequency: MealFrequency
    nutrition_goals: Optional[str] = None
    bmi: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

    @field_validator("bmi", "age", "height_cm", "weight_kg", mode="before")
    @classmethod
    def round_floats(cls, v: float) -> float:
        if v is not None:
            return round(v, 2)
        return v