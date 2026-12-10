from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from app.api.auth import get_current_user
from app.schemas.activity import ActivityLog
from app.services.ai import NutritionAssistantService
from app.core.database import get_supabase_admin
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()
assistant_service = NutritionAssistantService()


@router.post("/message")
async def send_message(
    message: str,
    conversation_id: Optional[str] = Query(None),
    user_id: str = Query(None),
):
    """
    Send a message to the nutrition assistant.

    Returns AI-generated response with suggestions.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    # Get user profile for context
    profile_response = supabase.from_("profiles").select("*").eq("user_id", user_id).execute()

    profile_data = {}
    user_restrictions = []

    if profile_response.get("data"):
        profile = profile_response["data"][0]
        profile_data = {
            "dietary_preference": profile.get("dietary_preference"),
            "health_conditions": [],
            "allergies": [],
            "medical_restrictions": [],
        }

        # Get allergies
        allergies_response = supabase.from_("allergies").select("allergen_name").eq("user_id", user_id).execute()
        profile_data["allergies"] = [a["allergen_name"] for a in (allergies_response.get("data") or [])]

        # Get health conditions
        conditions_response = supabase.from_("user_health_conditions").select("condition_name").eq("user_id", user_id).execute()
        profile_data["health_conditions"] = [c["condition_name"] for c in (conditions_response.get("data") or [])]

        user_restrictions = profile_data["allergies"]

    # Get or create conversation
    if not conversation_id:
        conv_response = supabase.from_("chat_conversations").insert({
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
        }).execute()
        conversation_id = conv_response["data"][0]["id"] if conv_response.get("data") else f"temp_{datetime.utcnow().timestamp()}"

    # Log user message
    supabase.from_("chat_messages").insert({
        "conversation_id": conversation_id,
        "role": "user",
        "content": message,
        "created_at": datetime.utcnow().isoformat(),
    }).execute()

    # Get AI response
    try:
        response = await assistant_service.generate_response(message, profile_data, user_restrictions)
    except Exception as e:
        response = {
            "content": f"Error generating response: {str(e)}. The nutrition assistant may need additional configuration.",
            "safetly_warning": None,
            "disclaimer": "This is a general information response.",
        }

    # Log assistant response
    supabase.from_("chat_messages").insert({
        "conversation_id": conversation_id,
        "role": "assistant",
        "content": response.get("content", ""),
        "created_at": datetime.utcnow().isoformat(),
    }).execute()

    return response


@router.get("/conversations")
async def list_conversations(
    user_id: str = Query(None),
    limit: int = Query(10, ge=1, le=100),
):
    """
    List user's chat conversations.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    response = supabase.from_("chat_conversations").select("*").eq("user_id", user_id).order("updated_at", desc=True).limit(limit).execute()

    if response.get("error"):
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching conversations: {response['error']['message']}",
        )

    return response.get("data", [])


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    user_id: str = Query(None),
):
    """
    Get all messages in a conversation.
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    supabase = get_supabase_admin()

    # Verify user owns this conversation
    conv_check = supabase.from_("chat_conversations").select("id").eq("id", conversation_id).eq("user_id", user_id).execute()

    if conv_check.get("error") or not conv_check.get("data"):
        raise HTTPException(
            status_code=404,
            detail="Conversation not found or access denied",
        )

    messages = supabase.from_("chat_messages").select("*").eq("conversation_id", conversation_id).order("created_at").execute()

    return {
        "conversation_id": conversation_id,
        "messages": messages.get("data", []),
    }