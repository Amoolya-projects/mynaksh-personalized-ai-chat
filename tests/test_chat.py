
from fastapi.testclient import TestClient
from unittest.mock import patch

import app.database as database
from app.main import app


def test_chat_endpoint_with_memory(tmp_path, monkeypatch):
    """
    Test the complete /chat API workflow without calling Ollama.
    """

    # Use a temporary database
    test_db = tmp_path / "test_chat.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))

    # Mock LLM response
    with patch(
        "app.chat_service.generate_response",
        return_value="Focus on developing your skills in your current company."
    ) as mock_llm:

        with TestClient(app) as client:

            response = client.post(
                "/chat",
                json={
                    "user_id": "user_101",
                    "session_id": "session_1",
                    "message": (
                        "I want to grow in my current company."
                    )
                }
            )

    assert response.status_code == 200

    data = response.json()

    assert data["user_id"] == "user_101"
    assert data["session_id"] == "session_1"

    assert (
        data["response"]
        == "Focus on developing your skills in your current company."
    )

    assert "career_goal" in data["context_used"]

    mock_llm.assert_called_once()


def test_memory_persists_across_sessions(tmp_path, monkeypatch):
    test_db = tmp_path / "test_cross_session.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))

    with patch(
        "app.chat_service.generate_response",
        return_value="You should focus on growing in your current company."
    ):
        with TestClient(app) as client:

            # First session: user shares a career goal
            first_response = client.post(
                "/chat",
                json={
                    "user_id": "user_101",
                    "session_id": "session_1",
                    "message": "I want to grow in my current company."
                }
            )

            assert first_response.status_code == 200

            # Second session: user asks a related question
            second_response = client.post(
                "/chat",
                json={
                    "user_id": "user_101",
                    "session_id": "session_2",
                    "message": "What should I focus on for my career?"
                }
            )

            assert second_response.status_code == 200

            data = second_response.json()

            assert "career_goal" in data["context_used"]

