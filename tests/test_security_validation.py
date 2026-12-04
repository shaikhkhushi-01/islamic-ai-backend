import pytest
from pydantic import ValidationError

from models.schemas import RegisterUser
from routes.feedback_routes import Feedback


def test_registration_normalizes_email_and_username():
    user = RegisterUser(
        username="  Khushi  ",
        email="  USER@Example.com ",
        password="strong-pass-123",
    )
    assert user.username == "Khushi"
    assert user.email == "user@example.com"


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "x", "email": "user@example.com", "password": "strong-pass-123"},
        {"username": "Valid User", "email": "not-an-email", "password": "strong-pass-123"},
        {"username": "Valid User", "email": "user@example.com", "password": "short"},
        {"username": "Valid User", "email": "user@example.com", "password": "a" * 73},
    ],
)
def test_registration_rejects_invalid_fields(payload):
    with pytest.raises(ValidationError):
        RegisterUser(**payload)


def test_feedback_accepts_nonempty_rating_and_normalizes_text():
    feedback = Feedback(
        question="  Question  ",
        answer="  Answer  ",
        rating=" helpful ",
    )
    assert feedback.question == "Question"
    assert feedback.answer == "Answer"
    assert feedback.rating == "helpful"


@pytest.mark.parametrize(
    "payload",
    [
        {"question": " ", "answer": "Answer", "rating": "helpful"},
        {"question": "Question", "answer": "", "rating": "helpful"},
        {"question": "Question", "answer": "Answer", "rating": " "},
    ],
)
def test_feedback_rejects_empty_fields(payload):
    with pytest.raises(ValidationError):
        Feedback(**payload)
