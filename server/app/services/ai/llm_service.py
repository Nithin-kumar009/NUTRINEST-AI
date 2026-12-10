"""Language Model service for AI interactions."""

from pydantic import BaseModel, ConfigDict
from typing import Optional, Literal
import httpx
import os
from app.core.config import get_settings


class Message(BaseModel):
    """Chat message structure."""
    role: Literal["system", "user", "assistant"]
    content: str


class LLMResponse(BaseModel):
    """Standardized AI response structure."""
    model_config = ConfigDict(extra="allow")

    content: str
    finish_reason: Optional[str] = None
    usage: Optional[dict] = None


class LLMService:
    """Service for interacting with LLM providers."""

    def __init__(self):
        settings = get_settings()
        self.provider = settings.AI_PROVIDER.lower()
        self.api_key = settings.AI_API_KEY
        self.model = settings.AI_MODEL

        if self.provider == "openai":
            self._client = None  # Use httpx directly
        elif self.provider == "anthropic":
            self._client = None
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

    async def generate_completion(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        response_format: Optional[str] = None,
    ) -> LLMResponse:
        """Generate a chat completion."""
        if not self.api_key:
            raise ValueError("AI API key not configured")

        if self.provider == "openai":
            return await self._call_openai(messages, temperature, max_tokens, response_format)
        elif self.provider == "anthropic":
            return await self._call_anthropic(messages, temperature, max_tokens)

        raise ValueError(f"Unsupported provider: {self.provider}")

    async def _call_openai(
        self,
        messages: list[Message],
        temperature: float,
        max_tokens: Optional[int],
        response_format: Optional[str],
    ) -> LLMResponse:
        """Call OpenAI API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "temperature": temperature,
        }

        if max_tokens:
            payload["max_tokens"] = max_tokens

        if response_format:
            payload["response_format"] = {"type": response_format}

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()
            data = response.json()

        choices = data.get("choices", [])
        if choices:
            message = choices[0].get("message", {})
            return LLMResponse(
                content=message.get("content", ""),
                finish_reason=choices[0].get("finish_reason"),
                usage=data.get("usage"),
            )

        return LLMResponse(content="", finish_reason="error")

    async def _call_anthropic(
        self,
        messages: list[Message],
        temperature: float,
        max_tokens: Optional[int],
    ) -> LLMResponse:
        """Call Anthropic API."""
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
        }

        # Convert messages to Anthropic format
        anthropic_messages = []
        for msg in messages:
            if msg.role != "system":  # Anthropic handles system separately
                anthropic_messages.append(msg.model_dump())

        payload = {
            "model": self.model,
            "messages": anthropic_messages,
            "temperature": temperature,
        }

        if max_tokens:
            payload["max_tokens"] = max_tokens

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()
            data = response.json()

        return LLMResponse(
            content=data.get("content", [{}])[0].get("text", ""),
            finish_reason=data.get("stop_reason"),
        )

    @property
    def is_configured(self) -> bool:
        """Check if LLM service is properly configured."""
        return bool(self.api_key)