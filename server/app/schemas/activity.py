from pydantic import BaseModel, Field
from datetime import datetime, date, timedelta
from typing import Optional, Literal
from enum import Enum


class ActivityType(str, Enum):
    CARDIO = "cardio"
    STRENGTH = "strength"
    FLEXIBILITY = "flexibility"
    BALANCE = "balance"
    WALKING = "walking"
    RUNNING = "running"
    CYCLING = "cycling"
    SWIMMING = "swimming"
    YOGA = "yoga"
    PILATES = "pilates"
    OTHER = "other"


class Intensity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class ExerciseRecommendation(BaseModel):
    name: str
    activity_type: ActivityType
    suggested_duration_minutes: Optional[int] = None
    intensity: Intensity = Intensity.MODERATE
    explanation: Optional[str] = None
    precautions: Optional[str] = None
    alternative_activities: list[str] = Field(default_factory=list)
    calories_burned_estimate: Optional[float] = None


class ActivityLogBase(BaseModel):
    activity_type: ActivityType
    duration_minutes: int = Field(..., gt=0)
    intensity: Intensity = Intensity.MODERATE
    distance_km: Optional[float] = None
    calories_burned: Optional[float] = None
    notes: Optional[str] = Field(None, max_length=500)


class ActivityLogCreate(ActivityLogBase):
    user_id: str
    log_date: date


class ActivityLogResponse(ActivityLogBase):
    id: str
    user_id: str
    log_date: date
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Alias for backwards compatibility
ActivityLog = ActivityLogResponse


class ActivitySummary(BaseModel):
    total_minutes: int
    total_calories_burned: Optional[float] = None
    activities_by_type: dict[str, int] = Field(default_factory=dict)
    date: date


class WeeklyExercisePlan(BaseModel):
    """Weekly exercise plan with safety considerations."""
    activities: List[ExerciseRecommendation] = Field(default_factory=list)
    total_weekly_minutes: Optional[int] = None
    overall_safety_rating: str = "safe"
    safety_notes: Optional[str] = None
    disclaimer: str = (
        "Exercise recommendations are general guidance only. "
        "Consult a healthcare provider before starting any exercise program, "
        "especially if you have health conditions or are on medication."
    )