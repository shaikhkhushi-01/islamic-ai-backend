from fastapi import APIRouter, Depends

from auth import get_current_user
from models.schemas import Message
from services.chat_service import process_chat

router = APIRouter()


@router.post("/chat")
def chat(
    data: Message,
    current_user: dict = Depends(get_current_user)
):

    user_msg = data.message.strip()

    if not user_msg:

        return {
            "reply": "Please ask something meaningful."
        }

    return process_chat(
        user_msg,
        current_user
    )
