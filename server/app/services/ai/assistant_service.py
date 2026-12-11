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


RISKY_MEDICAL_KEYWORDS = [
    "diabetes", "diabetic", "insulin", "blood sugar", "glucose",
    "kidney", "renal", "dialysis", "creatinine",
    "heart", "cardiac", "coronary", "angina", "heart attack",
    "blood pressure", "hypertension", "bp",
    "pregnancy", "pregnant", "fetus", "unborn",
    "eating disorder", "anorexia", "bulimia", "binge eating",
    "medication", "pill", "drug", "prescription",
    "cure", "treat", "reverse", "heal",
]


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
        """Check if a question might require medical escalation."""
        message_lower = message.lower()
        for keyword in RISKY_MEDICAL_KEYWORDS:
            if keyword in message_lower:
                return RiskyMedicalQuestion(
                    requires_escalation=True,
                    reason=f"Question may require medical consultation regarding {keyword}"
                )
        return RiskyMedicalQuestion(requires_escalation=False)

    async def generate_response(self, message: str, profile_data: dict = None, user_restrictions: list = None) -> AssistantResponse:
        """
        Generate a response to a user message.

        Args:
            message: User's question or input
            profile_data: User's profile for personalization
            user_restrictions: List of allergies/restrictions

        Returns:
            AssistantResponse with answer and safety info
        """
        user_restrictions = user_restrictions or []
        profile_data = profile_data or {}

        # Safety check: Detect risky medical questions
        risk_check = self._detect_risky_question(message)
        if risk_check.requires_escalation:
            return AssistantResponse(
                content="I cannot provide advice on this topic. Please consult with a healthcare professional for medical questions related to your health conditions.",
                suggestions=[],
                safety_warning="This question requires professional medical consultation. NUTRINEST AI cannot provide medical advice.",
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
                safety_warning=f"Unable to generate response at this time",
                disclaimer="NUTRINEST AI provides nutrition education and health-support guidance."
            )