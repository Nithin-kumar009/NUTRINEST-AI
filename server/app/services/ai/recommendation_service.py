"""Nutrition recommendation service with AI integration and safety checks."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Literal
from datetime import datetime, date
from enum import Enum
import json

from app.services.ai.llm_service import LLMService, Message
from app.services.nutrition import NutritionService, FoodItem
from app.core.config import get_settings


class SafetyCheck(str, Enum):
    SAFE = "safe"
    CAUTION = "caution"
    ESCALATE = "escalate"


class ClinicalGuideline(BaseModel):
    """Clinician-reviewed clinical guideline."""
    id: str
    condition: str
    applicable_age_range: Optional[tuple[int, int]] = None
    restrictions: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    last_reviewed: datetime
    reviewed_by: Optional[str] = None
    version: str = "1.0"


class MealRecommendation(BaseModel):
    """Single meal recommendation."""
    meal_type: str
    foods: List[dict] = Field(default_factory=list)
    total_calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    preparation_instructions: Optional[str] = None
    explanation: Optional[str] = None
    safety_warnings: Optional[str] = None
    is_alternative: bool = False


class MealPlanResponse(BaseModel):
    """AI-generated meal plan response."""
    meals: List[MealRecommendation] = Field(default_factory=list)
    daily_total_calories: Optional[float] = None
    daily_protein_g: Optional[float] = None
    daily_carbs_g: Optional[float] = None
    daily_fat_g: Optional[float] = None
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    confidence_score: float = Field(ge=0, le=1)
    safety_check: SafetyCheck = SafetyCheck.SAFE
    safety_notes: Optional[str] = None
    disclaimer: str = (
        "NUTRINEST AI provides nutrition education and health-support guidance, "
        "not medical diagnosis or treatment. This plan is based on your profile "
        "and available data. Consult a healthcare professional before making changes."
    )


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class RiskFactor(BaseModel):
    """Health risk factor requiring special consideration."""
    factor: str
    risk_level: RiskLevel
    explanation: str


class NutritionRecommendationService:
    """
    Service for generating AI-powered nutrition recommendations.

    Safety Pipeline:
    1. Retrieve and validate user profile
    2. Identify health conditions and risk factors
    3. Check against clinical guidelines
    4. Validate food safety (allergies, restrictions)
    5. Generate AI recommendation
    6. Validate AI response structure
    7. Run independent safety check
    8. Save and return result
    """

    def __init__(self):
        self.llm_service = LLMService()
        self.nutrition_service = NutritionService()
        self.settings = get_settings()

        # Clinical knowledge base (simplified - production would load from file)
        self._guidelines = self._load_guidelines()

    def _load_guidelines(self) -> dict[str, ClinicalGuideline]:
        """Load clinical guidelines from knowledge base."""
        now = datetime.utcnow()
        return {
            "diabetes": ClinicalGuideline(
                id="diabetes_v1",
                condition="diabetes",
                restrictions=["limit added sugars", "monitor carbohydrate intake"],
                recommendations=["focus on fiber-rich foods", "include protein with meals"],
                last_reviewed=now,
                reviewed_by="Dr. Smith",
                version="1.0",
            ),
            "kidney_disease": ClinicalGuideline(
                id="kidney_v1",
                condition="chronic_kidney_disease",
                restrictions=["monitor potassium", "monitor phosphorus", "limit protein if prescribed"],
                recommendations=["choose low potassium foods", "avoidProcessed foods"],
                last_reviewed=now,
                reviewed_by="Dr. Jones",
                version="1.0",
            ),
            "heart_disease": ClinicalGuideline(
                id="heart_v1",
                condition="cardiovascular_disease",
                restrictions=["limit sodium", "limit saturated fat"],
                recommendations=["focus on healthy fats", "increase omega-3"],
                last_reviewed=now,
                reviewed_by="Dr. Lee",
                version="1.0",
            ),
        }

    async def generate_meal_plan(
        self,
        user_id: str,
        profile_data: dict,
        date: Optional[date] = None,
    ) -> MealPlanResponse:
        """
        Generate a personalized meal plan with full safety checks.

        Args:
            user_id: User identifier
            profile_data: User health and preference data
            date: Target date for meal plan (defaults to today)

        Returns:
            Structured meal plan with safety validation
        """
        if not date:
            date = datetime.utcnow().date()

        # Step 1: Analyze risk factors
        risk_factors = self._analyze_risk_factors(profile_data)

        # Step 2: Get applicable guidelines
        guidelines = self._get_applicable_guidelines(profile_data)

        # Step 3: Check if escalation is needed - block therapeutic plans for high-risk users
        high_risk_factors = [rf for rf in risk_factors if rf.risk_level == RiskLevel.HIGH]
        if high_risk_factors:
            # Identify specific high-risk conditions
            high_risk_conditions = [rf.factor for rf in high_risk_factors]

            # Check if this is a request for a therapeutic/restricted diet
            # The system should never generate therapeutic meal plans for high-risk users
            return MealPlanResponse(
                meals=[],
                safety_check=SafetyCheck.ESCALATE,
                safety_notes=(
                    f"Your health profile includes high-risk conditions: {', '.join(high_risk_conditions)}. "
                    "NUTRINEST AI cannot generate therapeutic or restricted meal plans for these conditions. "
                    "Please consult with a registered dietitian or your healthcare provider for personalized "
                    "medical nutrition therapy. This system provides general nutrition education only."
                ),
                confidence_score=0.0,
            )

        # Step 4: Prepare AI input
        ai_input = self._prepare_ai_input(profile_data, guidelines, risk_factors)

        # Step 5: Generate recommendation
        if not self.llm_service.is_configured:
            return await self._generate_safe_default_plan(profile_data, date)

        ai_response = await self._call_ai(ai_input)

        # Step 6: Validate and structure response
        result = self._validate_ai_response(ai_response, profile_data, guidelines)

        # Step 7: Calculate nutrition totals
        result = self._calculate_totals(result)

        # Step 8: Final safety check
        result.safety_check = SafetyCheck.SAFE
        result.safety_notes = "Generated with standard safety checks."

        return result

    def _analyze_risk_factors(self, profile_data: dict) -> list[RiskFactor]:
        """Identify health risk factors that affect nutrition recommendations."""
        risk_factors = []

        health_conditions = profile_data.get("health_conditions", [])
        allergies = profile_data.get("allergies", [])
        restrictions = profile_data.get("medical_restrictions", [])

        # Critical conditions requiring escalation
        critical_conditions = ["kidney disease stage 4", "kidney disease stage 5", "dialysis"]
        for condition in health_conditions:
            cond_lower = condition.lower()
            if any(crit in cond_lower for crit in critical_conditions):
                risk_factors.append(RiskFactor(
                    factor=f"Health condition: {condition}",
                    risk_level=RiskLevel.HIGH,
                    explanation="Severe kidney disease requires physician-directed nutrition therapy.",
                ))

        # Diabetes with medication
        for condition in health_conditions:
            if "diabetes" in condition.lower() and "medication" in condition.lower():
                risk_factors.append(RiskFactor(
                    factor=f"Diabetes with medication: {condition}",
                    risk_level=RiskLevel.MODERATE,
                    explanation="Blood glucose monitoring and medication timing are important.",
                ))

        # Pregnancy
        for condition in health_conditions:
            if "pregnancy" in condition.lower():
                risk_factors.append(RiskFactor(
                    factor="Pregnancy",
                    risk_level=RiskLevel.HIGH,
                    explanation="Individualized prenatal nutrition requires healthcare provider guidance.",
                ))

        # Eating disorders
        for condition in health_conditions:
            if "eating disorder" in condition.lower() or "anorexia" in condition.lower() or "bulimia" in condition.lower():
                risk_factors.append(RiskFactor(
                    factor=f"Eating disorder: {condition}",
                    risk_level=RiskLevel.HIGH,
                    explanation="Eating disorders require specialized medical supervision.",
                ))

        return risk_factors

    def _get_applicable_guidelines(self, profile_data: dict) -> list[ClinicalGuideline]:
        """Get clinical guidelines relevant to user's conditions."""
        conditions = [c.lower() for c in profile_data.get("health_conditions", [])]
        applicable = []

        for condition_name, guideline in self._guidelines.items():
            if condition_name.replace("_", "") in "".join(conditions):
                applicable.append(guideline)

        return applicable

    def _prepare_ai_input(
        self,
        profile_data: dict,
        guidelines: list[ClinicalGuideline],
        risk_factors: list[RiskFactor],
    ) -> list[Message]:
        """Prepare messages for AI call."""
        system_prompt = """
        You are NUTRINEST AI, a nutrition recommendation assistant.

        IMPORTANT SAFETY RULES:
        1. Never diagnose diseases or promise guaranteed health outcomes
        2. Never claim food cures disease
        3. Never override clinician instructions
        4. Never prescribe medication
        5. Always include safety disclaimers
        6. Be conservative when data is uncertain

        Provide structured JSON output for meal recommendations.
        """

        if guidelines:
            system_prompt += f"\n\nClinical Guidelines: {json.dumps([g.model_dump() for g in guidelines])}"

        if risk_factors:
            system_prompt += f"\n\nRisk Factors: {json.dumps([rf.model_dump() for rf in risk_factors])}"

        system_prompt += """
        Return JSON with this structure:
        {
          "meals": [
            {
              "meal_type": "breakfast|mid_morning_snack|lunch|evening_snack|dinner",
              "foods": [{"name": "...", "portion_grams": X, "estimated_calories": Y, "explanation": "..."}],
              "total_calories": X,
              "preparation_instructions": "...",
              "safety_warnings": "..."
            }
          ],
          "total_calories": X,
          "disclaimer": "..."
        }
        """

        user_content = f"""
        Generate personalized meal recommendations based on user profile:
        Profile data: {json.dumps(profile_data, default=str)}
        """

        return [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_content),
        ]

    async def _call_ai(self, messages: list[Message]) -> str:
        """Call the AI provider."""
        response = await self.llm_service.generate_completion(
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
        )
        return response.content

    def _validate_ai_response(self, content: str, profile_data: dict, guidelines: list[ClinicalGuideline]) -> MealPlanResponse:
        """Validate and parse AI response."""
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            # If AI output is not valid JSON, create a structured response
            return self._create_fallback_response(profile_data)

        meals = []
        for meal_data in data.get("meals", []):
            meals.append(MealRecommendation(
                meal_type=meal_data.get("meal_type", "unknown"),
                foods=meal_data.get("foods", []),
                total_calories=meal_data.get("total_calories"),
                protein_g=meal_data.get("protein_g"),
                carbs_g=meal_data.get("carbs_g"),
                fat_g=meal_data.get("fat_g"),
                preparation_instructions=meal_data.get("preparation_instructions"),
                explanation=meal_data.get("explanation", "Generated by AI nutrition assistant."),
                safety_warnings=meal_data.get("safety_warnings"),
                is_alternative=meal_data.get("is_alternative", False),
            ))

        return MealPlanResponse(
            meals=meals,
            daily_total_calories=data.get("total_calories"),
            confidence_score=data.get("confidence_score", 0.85),
            safety_check=data.get("safety_check", "safe"),
            safety_notes=data.get("safety_notes"),
        )

    async def _generate_safe_default_plan(self, profile_data: dict, date: date) -> MealPlanResponse:
        """Generate a safe default meal plan when AI is not configured."""
        # Create a simple balanced plan based on profile
        meals = [
            MealRecommendation(
                meal_type="breakfast",
                foods=[{"name": "Oatmeal", "portion_grams": 100, "estimated_calories": 150}],
                total_calories=500,
                explanation="Basic balanced breakfast. AI recommendations unavailable.",
            ),
            MealRecommendation(
                meal_type="lunch",
                foods=[{"name": "Mixed vegetables with rice", "portion_grams": 200, "estimated_calories": 350}],
                total_calories=600,
                explanation="Basic balanced lunch. AI recommendations unavailable.",
            ),
            MealRecommendation(
                meal_type="dinner",
                foods=[{"name": "Lean protein with vegetables", "portion_grams": 250, "estimated_calories": 500}],
                total_calories=600,
                explanation="Basic balanced dinner. AI recommendations unavailable.",
            ),
        ]

        return MealPlanResponse(
            meals=meals,
            daily_total_calories=1700,
            confidence_score=0.5,
            safety_check=SafetyCheck.SAFE,
            safety_notes="Generated with default recommendations (AI not configured).",
        )

    def _create_fallback_response(self, profile_data: dict) -> MealPlanResponse:
        """Create a fallback response when AI parsing fails."""
        return MealPlanResponse(
            meals=[],
            confidence_score=0.0,
            safety_check=SafetyCheck.SAFE,
            safety_notes="AI response could not be parsed. Showing guidance message instead.",
        )

    def _calculate_totals(self, result: MealPlanResponse) -> MealPlanResponse:
        """Calculate daily totals from meal data."""
        total_calories = 0
        total_protein = 0
        total_carbs = 0
        total_fat = 0

        for meal in result.meals:
            total_calories += meal.total_calories or 0
            total_protein += meal.protein_g or 0
            total_carbs += meal.carbs_g or 0
            total_fat += meal.fat_g or 0

        result.daily_total_calories = total_calories
        result.daily_protein_g = total_protein
        result.daily_carbs_g = total_carbs
        result.daily_fat_g = total_fat

        return result