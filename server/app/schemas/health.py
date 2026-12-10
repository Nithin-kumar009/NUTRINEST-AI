from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class HealthConditionCreate(BaseModel):
    condition_name: str = Field(..., min_length=1, max_length=200)
    is_active: bool = True
    notes: Optional[str] = Field(None, max_length=500)


class HealthConditionResponse(BaseModel):
    id: str
    user_id: str
    condition_name: str
    is_active: bool
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AllergyCreate(BaseModel):
    allergen_name: str = Field(..., min_length=1, max_length=200)
    severity: str = "mild"
    reaction_notes: Optional[str] = Field(None, max_length=500)


class AllergyResponse(BaseModel):
    id: str
    user_id: str
    allergen_name: str
    severity: str
    reaction_notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DietaryPreferenceCreate(BaseModel):
    preference_type: str = Field(..., min_length=1, max_length=100)
    is_custom: bool = False
    notes: Optional[str] = Field(None, max_length=500)


class DietaryPreferenceResponse(BaseModel):
    id: str
    user_id: str
    preference_type: str
    is_custom: bool
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MedicalRestriction(BaseModel):
    restriction_type: str = Field(..., min_length=1, max_length=100)
    limit_description: Optional[str] = Field(None, max_length=500)


class FoodIntoleranceCreate(BaseModel):
    food_name: str = Field(..., min_length=1, max_length=200)
    intolerance_type: Optional[str] = None
    severity: str = "mild"
    notes: Optional[str] = Field(None, max_length=500)


class FoodIntoleranceResponse(BaseModel):
    id: str
    user_id: str
    food_name: str
    intolerance_type: Optional[str] = None
    severity: str
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True