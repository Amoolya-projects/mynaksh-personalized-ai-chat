
import time

from app.database import get_connection
from app.memory_service import (
    extract_memories,
    save_memories,
    retrieve_memories
)
from app.llm_service import generate_response


def get_recent_history(user_id: str, session_id: str, limit: int = 10):
    start = time.time()

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM messages
            WHERE user_id = ? AND session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, session_id, limit)
        ).fetchall()

    history = [
        {"role": row["role"], "content": row["content"]}
        for row in reversed(rows)
    ]

    print("History retrieval:", round(time.time() - start, 3), "seconds")

    return history


def save_message(user_id: str, session_id: str, role: str, content: str):
    start = time.time()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO messages (user_id, session_id, role, content)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, session_id, role, content)
        )

    print(
        f"Saving {role} message:",
        round(time.time() - start, 3),
        "seconds"
    )


def process_chat(user_id: str, session_id: str, message: str):

    total_start = time.time()

    print("\n========== NEW CHAT REQUEST ==========")

    # 1. Retrieve recent conversation history
    history_start = time.time()

    conversation_history = get_recent_history(
        user_id,
        session_id
    )

    print(
        "History step:",
        round(time.time() - history_start, 3),
        "seconds"
    )

    # 2. Save current user message
    save_message(
        user_id,
        session_id,
        "user",
        message
    )

    # 3. Extract memories
    memory_start = time.time()

    extracted_memories = extract_memories(message)

    print(
        "Memory extraction:",
        round(time.time() - memory_start, 3),
        "seconds"
    )

    # 4. Save extracted memories
    if extracted_memories:
        save_start = time.time()

        save_memories(user_id, extracted_memories)

        print(
            "Memory saving:",
            round(time.time() - save_start, 3),
            "seconds"
        )

    # 5. Retrieve relevant long-term memories
    retrieval_start = time.time()

    relevant_memories = retrieve_memories(
        user_id,
        message
    )

    print(
        "Memory retrieval:",
        round(time.time() - retrieval_start, 3),
        "seconds"
    )

    print("Memories retrieved:", [
        memory["memory_key"]
        for memory in relevant_memories
    ])

    # 6. Generate personalised response
    llm_start = time.time()

    print("Starting LLM generation...")

    response = generate_response(
        message,
        conversation_history,
        relevant_memories
    )

    print(
        "LLM generation completed:",
        round(time.time() - llm_start, 3),
        "seconds"
    )

    # 7. Save assistant response
    save_message(
        user_id,
        session_id,
        "assistant",
        response
    )

    print(
        "TOTAL CHAT PROCESSING TIME:",
        round(time.time() - total_start, 3),
        "seconds"
    )

    print("========== CHAT REQUEST COMPLETE ==========\n")

    return {
        "user_id": user_id,
        "session_id": session_id,
        "response": response,
        "context_used": [
            memory["memory_key"]
            for memory in relevant_memories
        ]
    }

