from fastapi import APIRouter, Depends
from pydantic import BaseModel, validator

from auth import get_current_user
from services.feedback_service import save_feedback

router = APIRouter(prefix="/feedback", tags=["Feedback"])


class Feedback(BaseModel):
    question: str
    answer: str
    rating: str

    @validator("question")
    def validate_question(cls, value):
        value = value.strip()
        if not value or len(value) > 5000:
            raise ValueError("Question must contain 1 to 5000 characters")
        return value

    @validator("answer")
    def validate_answer(cls, value):
        value = value.strip()
        if not value or len(value) > 20000:
            raise ValueError("Answer must contain 1 to 20000 characters")
        return value

    @validator("rating")
    def validate_rating(cls, value):
        value = value.strip()
        if not value or len(value) > 30:
            raise ValueError("Rating must contain 1 to 30 characters")
        return value


@router.post("/")
def feedback(data: Feedback, current_user: dict = Depends(get_current_user)):
    save_feedback(
        current_user["id"],
        data.question,
        data.answer,
        data.rating,
    )
    return {"message": "Feedback saved successfully"}
