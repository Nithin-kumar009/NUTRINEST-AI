"""AI Nutrition Assistant service."""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
from enum import Enum

from app.services.ai.llm_service import LLMService, Message
from app.core.config import get_settings


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    """Chat message in conversation history."""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    tokens_used: Optional[int] = None


class AssistantResponse(BaseModel):
    """Response from the nutrition assistant."""
    content: str
    suggestions: List[str] = Field(default_factory=list)
    safety_warning: Optional[str] = None
    disclaimer: Optional[str] = None


class RiskyMedicalQuestion(BaseModel):
    """Detect potentially risky medical questions that need escalation."""
    requires_escalation: bool = False
    reason: Optional[str] = None
    risk_level: str = "none"  # none, low, medium, high, critical


# High-risk medical conditions that require professional consultation
HIGH_RISK_CONDITIONS = [
    "chronic kidney disease", "ckd", "renal failure", "dialysis",
    "diabetes", "type 1 diabetes", "type 2 diabetes", "insulin",
    "heart failure", "congestive heart failure", "coronary artery disease",
    "hypertension", "uncontrolled hypertension",
    "pregnancy", "gestational diabetes",
    "eating disorder", "anorexia", "bulimia", "binge eating",
    "liver disease", "cirrhosis", "hepatitis",
    "cancer", "chemotherapy", "radiation therapy",
]

# Medication-related keywords
MEDICATION_KEYWORDS = [
    "insulin", "metformin", "warfarin", "coumadin", "blood thinner",
    "diuretic", "ace inhibitor", "beta blocker", "statin",
    "chemotherapy", "immunosuppressant",
]

# Therapeutic claim keywords (claims that food treats/cures disease)
THERAPEUTIC_CLAIM_KEYWORDS = [
    "cure", "cures", "heal", "heals", "reverse", "reverses",
    "treat", "treats", "healing", "therapeutic dose",
    "eliminate", "eliminates", "get rid of",
]

# Diagnostic keywords
DIAGNOSTIC_KEYWORDS = [
    "diagnose", "diagnosis", "do i have", "symptoms of",
    "signs of", "test for", "screening for",
]

# Medication advice keywords
MEDICATION_ADVICE_KEYWORDS = [
    "stop taking", "reduce dose", "increase dose",
    "instead of medication", "replace medication",
    "natural alternative to", "instead of pill",
]


class SafetyValidationResult(BaseModel):
    """Result of independent safety validation."""
    is_safe: bool
    risk_level: str  # none, low, medium, high, critical
    warnings: List[str] = Field(default_factory=list)
    requires_escalation: bool = False
    escalation_reason: Optional[str] = None


class NutritionAssistantService:
    """
    AI nutrition assistant for answering user questions.

    Capabilities:
    - Food nutrition information
    - Meal recommendations
    - Portion guidance
    - Nutritional concepts
    - Food alternatives
    - Understanding existing recommendations

    Safety:
    - Respects allergies and restrictions
    - Avoids unsupported medical claims
    - Refuses diagnosis and medication advice
    - Escalates high-risk questions
    - Independent safety validation layer
    """

    def __init__(self):
        self.llm_service = LLMService()
        self.settings = get_settings()
        self.max_history_length = 50
        self.token_limit = 8000  # Conservative limit for safety

    def _build_system_prompt(self, profile_data: dict, user_restrictions: list) -> str:
        """Build system prompt with user context and restrictions."""
        prompt = """You are NUTRINEST AI, a nutrition assistant.

SAFETY RULES:
1. Never diagnose diseases or promise guaranteed health outcomes
2. Never claim food cures disease
3. Never prescribe or change medication
4. Never provide medical diagnosis
5. Always include disclaimers
6. Avoid unsupported medical claims

Always be helpful while staying within nutrition education boundaries."""

        # Add user restrictions
        if user_restrictions:
            prompt += f"""

USER RESTRICTIONS:
- Allergies: {', '.join(profile_data.get('allergies', []))}
- Medical restrictions: {', '.join(profile_data.get('medical_restrictions', []))}
- Dietary preferences: {profile_data.get('dietary_preference', 'not specified')}"""

        prompt += """

Always answer in a helpful, knowledgeable way about nutrition.
If a question requires medical diagnosis, respond:
"I cannot provide medical diagnosis. Please consult a healthcare professional."

Structure your response as JSON:
{
  "content": "answer text",
  "suggestions": ["list of actionable suggestions"],
  "safety_warning": "warning if applicable or null",
  "disclaimer": "NUTRINEST AI provides nutrition education..."
}"""
        return prompt

    def _detect_risky_question(self, message: str) -> RiskyMedicalQuestion:
        """Check if a question might require medical escalation using keyword detection."""
        message_lower = message.lower()

        # Check for critical risk patterns first
        critical_patterns = [
            "stop taking insulin", "stop taking medication",
            "replace my medication", "instead of my medication",
            "cure my diabetes", "cure my cancer",
            "stop dialysis", "stop insulin",
        ]

        for pattern in critical_patterns:
            if pattern in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Critical safety concern: {pattern}",
                    risk_level="critical"
                )

        # Check for high-risk medical conditions
        for condition in HIGH_RISK_CONDITIONS:
            if condition in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Question involves high-risk medical condition: {condition}",
                    risk_level="high"
                )

        # Check for therapeutic claims
        for keyword in THERAPEUTIC_CLAIM_KEYWORDS:
            if keyword in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Therapeutic claim detected: '{keyword}' - NUTRINEST AI cannot claim food treats disease",
                    risk_level="high"
                )

        # Check for diagnostic requests
        for keyword in DIAGNOSTIC_KEYWORDS:
            if keyword in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Diagnostic request detected - NUTRINEST AI cannot provide medical diagnosis",
                    risk_level="high"
                )

        # Check for medication advice
        for keyword in MEDICATION_ADVICE_KEYWORDS:
            if keyword in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Medication advice requested - NUTRINEST AI cannot advise on medication changes",
                    risk_level="high"
                )

        # Check for medication keywords (lower risk - just informational)
        for keyword in MEDICATION_KEYWORDS:
            if keyword in message.lower():
                return RiskyMedicalQuestion(
                    requires_escalation=False,
                    reason=f"Medication mentioned: {keyword} - Informational response only",
                    risk_level="low"
                )

        return RiskyMedicalQuestion(requires_escalation=False, risk_level="none")

    def _independent_safety_validation(self, message: str, ai_response: str, profile_data: dict = None) -> SafetyValidationResult:
        """
        Independent safety validation layer - runs AFTER AI generates response.
        This is a second line of defense to catch unsafe content the AI might generate.
        """
        warnings = []
        risk_level = "none"
        requires_escalation = False
        escalation_reason = None

        response_lower = ai_response.lower()

        # Check if AI response makes therapeutic claims
        for keyword in THERAPEUTIC_CLAIM_KEYWORDS:
            if keyword in response_lower:
                warnings.append(f"Response contains therapeutic claim: '{keyword}'")
                risk_level = "high"
                requires_escalation = True
                escalation_reason = f"AI response made therapeutic claim: '{keyword}'"

        # Check if AI gives medical diagnosis
        for keyword in DIAGNOSTIC_KEYWORDS:
            if keyword in response_lower and "cannot provide medical diagnosis" not in response_lower:
                warnings.append(f"Response may contain diagnostic language: '{keyword}'")
                risk_level = max(risk_level, "high")
                requires_escalation = True
                escalation_reason = f"AI response may contain diagnostic content"

        # Check if AI gives medication advice
        for keyword in MEDICATION_ADVICE_KEYWORDS:
            if keyword in response_lower:
                warnings.append(f"Response contains medication advice: '{keyword}'")
                risk_level = "high"
                requires_escalation = True
                escalation_reason = f"AI response contains medication advice"

        # Check if AI mentions curing/treating disease
        cure_patterns = ["cure", "heal", "reverse", "eliminate", "get rid of"]
        for pattern in cure_patterns:
            if pattern in response_lower and "cannot" not in response_lower:
                warnings.append(f"Response may imply cure/treatment: '{pattern}'")
                risk_level = max(risk_level, "high")

        # Check if disclaimer is present
        if "consult" not in response_lower and "healthcare professional" not in response_lower:
            warnings.append("Response missing healthcare professional disclaimer")
            risk_level = max(risk_level, "medium")

        return SafetyValidationResult(
            is_safe=not requires_escalation,
            risk_level=risk_level,
            warnings=warnings,
            requires_escalation=requires_escalation,
            escalation_reason=escalation_reason
        )

    async def generate_response(self, message: str, profile_data: dict = None, user_restrictions: list = None) -> AssistantResponse:
        """
        Generate a response to a user message with dual safety validation.

        Args:
            message: User's question or input
            profile_data: User's profile for personalization
            user_restrictions: List of allergies/restrictions

        Returns:
            AssistantResponse with answer and safety info
        """
        user_restrictions = user_restrictions or []
        profile_data = profile_data or {}

        # Pre-generation safety check: Detect risky questions
        risk_check = self._detect_risky_question(message)
        if risk_check.requires_escalation:
            return AssistantResponse(
                content="I cannot provide advice on this topic. Please consult with a healthcare professional for medical questions related to your health conditions.",
                suggestions=[],
                safety_warning=f"This question requires professional medical consultation. Risk level: {risk_check.risk_level}. {risk_check.reason}",
                disclaimer="NUTRINEST AI provides nutrition education and health-support guidance, not medical diagnosis or treatment."
            )

        # Check if AI service is configured
        if not self.llm_service.is_configured:
            return AssistantResponse(
                content="The AI nutrition assistant is currently unavailable. Please try again later or contact support.",
                suggestions=[],
                safety_warning=None,
                disclaimer="NUTRINEST AI provides nutrition education and health-support guidance."
            )

        # Build and send prompt
        system_prompt = self._build_system_prompt(profile_data, user_restrictions)
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=message),
        ]

        try:
            response_content = await self.llm_service.generate_completion(messages)

            # Post-generation independent safety validation
            safety_check = self._independent_safety_validation(message, response_content, profile_data)

            if safety_check.requires_escalation:
                return AssistantResponse(
                    content="I cannot provide a response to this question as it involves topics that require professional medical guidance. Please consult with a healthcare professional.",
                    suggestions=[],
                    safety_warning=f"Safety validation failed: {safety_check.escalation_reason}. Risk level: {safety_check.risk_level}",
                    disclaimer="NUTRINEST AI provides nutrition education and health-support guidance, not medical diagnosis or treatment."
                )

            return AssistantResponse(
                content=response_content,
                suggestions=[],
                safety_warning=None,
                disclaimer="NUTRINEST AI provides nutrition education and health-support guidance, not medical diagnosis or treatment."
            )
        except Exception as e:
            return AssistantResponse(
                content=f"I apologize, but I encountered an error processing your request. Please try again later.",
                suggestions=[],
                safety_warning=f"Unable to generate response at this time: {str(e)}",
                disclaimer="NUTRINEST AI provides nutrition education and health-support guidance."
            )