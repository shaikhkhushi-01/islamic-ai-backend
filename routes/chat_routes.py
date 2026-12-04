from fastapi import APIRouter, Depends

from auth import get_current_user
from models.schemas import Message
from ai_engine import handle_greeting
from services.chat_service import process_chat
from utils.logger import logger

router = APIRouter()


@router.post("/chat")
def chat(
    data: Message,
    current_user: dict = Depends(get_current_user)
):
    user_msg = (data.message or "").strip()

    if not user_msg:
        return {
            "reply": "Please ask something meaningful.",
            "related_topics": [],
            "confidence": "20%",
            "source": "Input validation"
        }

    greeting = handle_greeting(user_msg)
    if greeting:
        return {
            "reply": greeting,
            "related_topics": [],
            "references": [],
            "confidence": "85%",
            "source": "Greeting Engine"
        }

    try:
        return process_chat(user_msg, current_user)
    except Exception:
        # Keep unexpected internal exceptions from becoming an unhandled
        # request failure. Full details remain in server logs for debugging.
        logger.exception("Unhandled error while processing chat request")
        return {
            "reply": (
                "I ran into an internal issue while preparing that answer. "
                "Please try asking it in a different way. The issue has been logged."
            ),
            "related_topics": [],
            "references": [],
            "confidence": "20%",
            "source": "Chat service fallback"
        }
