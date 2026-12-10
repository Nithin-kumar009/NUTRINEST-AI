from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.models.base import BaseModel
import enum


class ActivityTypeEnum(str, enum.Enum):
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


class IntensityEnum(str, enum.Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class ActivityLog(BaseModel):
    __tablename__ = "activity_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    activity_type = Column(Enum(ActivityTypeEnum), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    intensity = Column(Enum(IntensityEnum), default=IntensityEnum.MODERATE)
    distance_km = Column(Float, nullable=True)
    calories_burned = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    activity_date = Column(date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        {"sqlite_user_activity_unique": "UNIQUE(user_id, activity_type, activity_date, created_at)"},
    )


class WeightLog(BaseModel):
    __tablename__ = "weight_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    weight_kg = Column(Float, nullable=False)
    logged_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)

    __table_args__ = (
        {"sqlite_user_weight_unique": "UNIQUE(user_id, logged_at)"},
    )


import uuid  # Added for default UUID generation