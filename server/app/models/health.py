from sqlalchemy import Column, String, Integer, DateTime, Enum, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import BaseModel
import enum


class HealthCondition(BaseModel):
    __tablename__ = "health_conditions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    category = Column(String(100), nullable=True)
    clinical_guideline_ref = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user_conditions = relationship("UserHealthCondition", back_populates="health_condition")


class UserHealthCondition(BaseModel):
    __tablename__ = "user_health_conditions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    condition_id = Column(String, ForeignKey("health_conditions.id"), nullable=False)
    diagnosis_date = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    health_condition = relationship("HealthCondition", back_populates="user_conditions")


class Allergy(BaseModel):
    __tablename__ = "allergies"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    allergen_name = Column(String(200), nullable=False)
    allergen_type = Column(String(100), nullable=True)
    severity = Column(String(50), default="mild")
    reaction_notes = Column(Text, nullable=True)
    confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        {"sqlite_unique_name": "user_allergen_unique"},
    )


class DietaryPreference(BaseModel):
    __tablename__ = "dietary_preferences"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    preference_type = Column(String(100), nullable=False)
    is_custom = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class FoodIntolerance(BaseModel):
    __tablename__ = "food_intolerances"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    food_name = Column(String(200), nullable=False)
    intolerance_type = Column(String(100), nullable=True)
    severity = Column(String(50), default="mild")
    symptoms = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MedicalRestriction(BaseModel):
    __tablename__ = "medical_restrictions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("auth.users.id"), nullable=False)
    restriction_type = Column(String(100), nullable=False)
    limit_description = Column(Text, nullable=True)
    severity = Column(String(50), default="moderate")
    created_at = Column(DateTime, default=datetime.utcnow)


import uuid  # Added for default UUID generation