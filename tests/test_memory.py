
import pytest

from app.database import get_connection, init_db
from app.memory_service import (
    extract_memories,
    save_memories,
    retrieve_memories,
    get_all_memories
)


@pytest.fixture(autouse=True)
def setup_database(tmp_path, monkeypatch):
    """
    Give every test its own temporary SQLite database.
    This prevents tests from modifying your actual project database.
    """
    import app.database as database

    test_db = tmp_path / "test_mynaksh.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))

    init_db()


def test_extract_career_and_language_memories():
    message = (
        "I'm planning to switch jobs next year, "
        "and I prefer advice in Hindi."
    )

    memories = extract_memories(message)

    assert len(memories) == 2

    career = next(
        m for m in memories
        if m["memory_key"] == "career_goal"
    )

    language = next(
        m for m in memories
        if m["memory_key"] == "language_preference"
    )

    assert "switch jobs" in career["memory_value"]
    assert language["memory_value"] == "Hindi"


def test_memory_update_replaces_old_value():
    user_id = "user_101"

    save_memories(user_id, [
        {
            "memory_key": "career_goal",
            "memory_value": "I want to switch jobs",
            "category": "goals"
        }
    ])

    save_memories(user_id, [
        {
            "memory_key": "career_goal",
            "memory_value": "I want to grow in my current company",
            "category": "goals"
        }
    ])

    memories = get_all_memories(user_id)

    career_memories = [
        m for m in memories
        if m["memory_key"] == "career_goal"
    ]

    assert len(career_memories) == 1

    assert (
        career_memories[0]["memory_value"]
        == "I want to grow in my current company"
    )


def test_user_memory_isolation():
    save_memories("user_101", [
        {
            "memory_key": "career_goal",
            "memory_value": "Grow in my current company",
            "category": "goals"
        }
    ])

    save_memories("user_202", [
        {
            "memory_key": "career_goal",
            "memory_value": "Start my own business",
            "category": "goals"
        }
    ])

    user_101_memories = get_all_memories("user_101")
    user_202_memories = get_all_memories("user_202")

    assert len(user_101_memories) == 1
    assert len(user_202_memories) == 1

    assert (
        user_101_memories[0]["memory_value"]
        == "Grow in my current company"
    )

    assert (
        user_202_memories[0]["memory_value"]
        == "Start my own business"
    )


def test_retrieve_relevant_memories():
    save_memories("user_101", [
        {
            "memory_key": "career_goal",
            "memory_value": "Grow in my current company",
            "category": "goals"
        },
        {
            "memory_key": "language_preference",
            "memory_value": "Hindi",
            "category": "preferences"
        },
        {
            "memory_key": "interest",
            "memory_value": "Photography",
            "category": "interests"
        }
    ])

    memories = retrieve_memories(
        "user_101",
        "What should I focus on in my career?"
    )

    keys = [m["memory_key"] for m in memories]

    assert "career_goal" in keys
    assert "language_preference" in keys
    assert "interest" not in keys


def test_extract_positive_job_switch_decision():
    memories = extract_memories(
        "I have decided to switch jobs next year."
    )

    assert len(memories) == 1
    assert memories[0]["memory_key"] == "career_goal"
    assert memories[0]["memory_value"] == (
        "I have decided to switch jobs next year"
    )
