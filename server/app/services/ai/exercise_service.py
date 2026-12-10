"""Exercise recommendation service."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

from app.services.ai.llm_service import LLMService, Message
from app.core.config import get_settings


class ActivityIntensity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class ExerciseRecommendation(BaseModel):
    """Exercise activity recommendation."""
    name: str
    category: str
    suggested_duration_minutes: Optional[int] = None
    intensity: ActivityIntensity = ActivityIntensity.MODERATE
    frequency_per_week: Optional[int] = None
    explanation: Optional[str] = None
    precautions: Optional[str] = None
    alternative_activities: List[str] = Field(default_factory=list)
    calories_burned_estimate: Optional[float] = None
    equipment_needed: List[str] = Field(default_factory=list)
    difficulty_level: str = "beginner"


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


class ExerciseRecommendationService:
    """Service for generating exercise recommendations with safety checks."""

    def __init__(self):
        self.llm_service = LLMService()
        self.settings = get_settings()

    async def generate_weekly_plan(
        self,
        user_id: str,
        profile_data: dict,
    ) -> WeeklyExercisePlan:
        """
        Generate a weekly exercise plan based on user profile.

        Args:
            user_id: User identifier
            profile_data: User health and preference data including:
                - activity_level
                - age
                - health_conditions
                - mobility_limitations
        """
        activity_level = profile_data.get("activity_level", "sedentary")
        age = profile_data.get("age")
        health_conditions = profile_data.get("health_conditions", [])

        # Risk assessment
        high_risk_conditions = [
            "heart disease",
            "uncontrolled diabetes",
            "severe hypertension",
            "recent surgery",
            "pregnancy",
        ]

        is_high_risk = any(
            any(risk in cond.lower() for risk in high_risk_conditions)
            for cond in health_conditions
        )

        # Generate recommendations based on activity level
        activities = self._get_activities_for_level(activity_level, age, is_high_risk)

        total_minutes = sum(a.suggested_duration_minutes or 30 for a in activities)

        safety_notes = None
        if is_high_risk:
            safety_notes = (
                "You have conditions that require medical clearance before exercising. "
                "Please consult with your healthcare provider before starting any exercise program."
            )

        return WeeklyExercisePlan(
            activities=activities,
            total_weekly_minutes=total_minutes,
            safety_rating="caution" if is_high_risk else "safe",
            safety_notes=safety_notes,
        )

    def _get_activities_for_level(
        self,
        level: str,
        age: Optional[int] = None,
        is_high_risk: bool = False,
    ) -> List[ExerciseRecommendation]:
        """Get recommended activities for a given activity level."""
        base_activities = []

        if level == "sedentary":
            base_activities = [
                ExerciseRecommendation(
                    name="Brisk Walking",
                    category="cardio",
                    suggested_duration_minutes=20,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=3,
                    explanation="Start with short walks to build endurance.",
                    precautions="Start slowly and increase gradually.",
                    equipment_needed=["comfortable shoes"],
                ),
                ExerciseRecommendation(
                    name="Gentle Stretching",
                    category="flexibility",
                    suggested_duration_minutes=10,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=5,
                    explanation="Improves flexibility and reduces stiffness.",
                ),
            ]
        elif level == "lightly_active":
            base_activities = [
                ExerciseRecommendation(
                    name="Moderate Walking",
                    category="cardio",
                    suggested_duration_minutes=30,
                    intensity=ActivityIntensity.MODERATE,
                    frequency_per_week=4,
                    explanation="Regular walking improves cardiovascular health.",
                    alternative_activities=["cycling", "swimming"],
                ),
                ExerciseRecommendation(
                    name="Bodyweight Exercises",
                    category="strength",
                    suggested_duration_minutes=20,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=3,
                    explanation="Basic strength training using body weight.",
                    equipment_needed=["none"],
                ),
                ExerciseRecommendation(
                    name="Yoga",
                    category="flexibility",
                    suggested_duration_minutes=30,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=3,
                    explanation="Improves flexibility and mindfulness.",
                    alternative_activities=["tai chi", "Pilates"],
                ),
            ]
        elif level == "moderately_active":
            base_activities = [
                ExerciseRecommendation(
                    name="Brisk Walking or Jogging",
                    category="cardio",
                    suggested_duration_minutes=45,
                    intensity=ActivityIntensity.MODERATE,
                    frequency_per_week=4,
                    explanation="Improves cardiovascular fitness and endurance.",
                    alternative_activities=["cycling", "swimming"],
                    equipment_needed=["athletic shoes"],
                ),
                ExerciseRecommendation(
                    name="Strength Training",
                    category="strength",
                    suggested_duration_minutes=30,
                    intensity=ActivityIntensity.MODERATE,
                    frequency_per_week=3,
                    explanation="Target major muscle groups 2-3 times per week.",
                    equipment_needed=["weights or resistance bands"],
                ),
                ExerciseRecommendation(
                    name="Yoga or Stretching",
                    category="flexibility",
                    suggested_duration_minutes=30,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=2,
                ),
            ]
        elif level == "very_active":
            base_activities = [
                ExerciseRecommendation(
                    name="Moderate Cardio",
                    category="cardio",
                    suggested_duration_minutes=45,
                    intensity=ActivityIntensity.MODERATE,
                    frequency_per_week=3,
                    explanation="Include rest days for recovery.",
                ),
                ExerciseRecommendation(
                    name="Strength Training",
                    category="strength",
                    suggested_duration_minutes=45,
                    intensity=ActivityIntensity.HIGH,
                    frequency_per_week=3,
                    explanation="Focus on progressive overload.",
                ),
                ExerciseRecommendation(
                    name="Flexibility Work",
                    category="flexibility",
                    suggested_duration_minutes=20,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=2,
                ),
                ExerciseRecommendation(
                    name="Rest Day",
                    category="recovery",
                    suggested_duration_minutes=0,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=2,
                    explanation="Allow muscles to recover and rebuild.",
                ),
            ]
        else:  # extremely_active or unknown
            base_activities = [
                ExerciseRecommendation(
                    name="Active Recovery",
                    category="cardio",
                    suggested_duration_minutes=30,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=3,
                    explanation="Stay active with low-intensity activities.",
                ),
                ExerciseRecommendation(
                    name="Complete Rest",
                    category="recovery",
                    suggested_duration_minutes=0,
                    intensity=ActivityIntensity.LOW,
                    frequency_per_week=2,
                    explanation="Take time to recover fully.",
                ),
            ]

        # Adjust for high-risk conditions
        if is_high_risk:
            for activity in base_activities:
                activity.intensity = ActivityIntensity.LOW
                activity.precautions = (
                    "Medical clearance required. "
                    "Start with very low intensity."
                )
                activity.explanation = (
                    "Modified for your health conditions. "
                    "Please get medical approval first."
                )

        return base_activities

    def get_activity_logging_fields(self) -> dict:
        """Return fields for activity logging."""
        return {
            "activity_type": [
                "cardio", "strength", "flexibility", "balance",
                "walking", "running", "cycling", "swimming",
                "yoga", "pilates", "other",
            ],
            "intensity": ["low", "moderate", "high"],
        }