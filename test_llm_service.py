
from unittest.mock import patch

from app.llm_service import generate_response


def test_generate_response_uses_ollama():
    mock_response = {
        "message": {
            "content": "You should focus on developing your skills."
        },
        "done_reason": "stop"
    }

    with patch("app.llm_service.ollama.chat", return_value=mock_response) as mock_chat:

        response = generate_response(
            message="What should I focus on for my career?",
            conversation_history=[],
            memories=[
                {
                    "memory_key": "career_goal",
                    "memory_value": "I want to grow in my current company",
                    "category": "goals"
                }
            ]
        )

    assert response == "You should focus on developing your skills."

    mock_chat.assert_called_once()


def test_generate_response_handles_empty_ollama_response():

    mock_response = {
        "message": {
            "content": ""
        }
    }

    with patch("app.llm_service.ollama.chat", return_value=mock_response):

        response = generate_response(
            message="Hello",
            conversation_history=[],
            memories=[]
        )

    assert response == (
        "I'm having trouble generating a response right now. "
        "Please try again."
    )

