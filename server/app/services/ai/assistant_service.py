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