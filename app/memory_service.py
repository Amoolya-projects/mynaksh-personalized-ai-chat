
import re

from app.database import get_connection


# --------------------------------------------------
# 1. MEMORY EXTRACTION
# --------------------------------------------------

def extract_memories(message: str) -> list[dict]:
    """
    Extract useful information from a user message.
    Uses deterministic rule-based extraction.
    """

    memories = []
    text = message.strip()
    lower_text = text.lower()

    # Career goals and plans
    career_value = None

    # Detect an explicit decision not to switch jobs
    no_switch = re.search(
        r"(?:i've decided|i have decided|i decided)\s+"
        r"not to switch jobs?"
        r"(?:\s+(?:next year|this year|soon))?",
        text,
        re.IGNORECASE
    )

    # Detect a goal to grow in the current company
    grow_current_company = re.search(
        r"(?:i want to|i plan to|i'd like to|"
        r"i would like to)\s+"
        r"grow\s+(?:in|within)\s+"
        r"(?:my\s+)?current company",
        text,
        re.IGNORECASE
    )

    # Detect a decision to stay in the current company
    stay_current_company = re.search(
        r"(?:i want to|i plan to|i've decided to|"
        r"i have decided to|i decided to)\s+"
        r"stay in my current company",
        text,
        re.IGNORECASE
    )

    if no_switch and grow_current_company:
        career_value = (
            "I do not plan to switch jobs. "
            "I want to grow in my current company."
        )

    elif no_switch and stay_current_company:
        career_value = (
            "I have decided not to switch jobs "
            "and to stay in my current company."
        )

    elif no_switch:
        career_value = no_switch.group(0).strip()

    elif grow_current_company:
        career_value = grow_current_company.group(0).strip()

    elif stay_current_company:
        career_value = stay_current_company.group(0).strip()

    else:
        # Other career-related statements
        career_patterns = [
            r"\b(?:i am|i'm|i plan to|i want to|i'm planning to|"
	    r"i have decided to|i've decided to|i decided to)\s+"
            r"(?:switch|change|look for)\s+(?:my\s+)?jobs?"
            r"(?:\s+(?:next year|this year|soon))?",

            r"\b(?:i want to|i plan to)\s+"
            r"(?:grow|progress|advance)\s+"
            r"in my career"
        ]

        for pattern in career_patterns:
            match = re.search(pattern, text, re.IGNORECASE)

            if match:
                career_value = match.group(0).strip()
                break

    if career_value:
        memories.append({
            "memory_key": "career_goal",
            "memory_value": career_value,
            "category": "goals"
        })

    # Language preferences
    language_match = re.search(
        r"(?:i prefer|i like|please use|respond in|reply in)"
        r"\s+(?:advice in\s+)?"
        r"(hindi|english|tamil|telugu|kannada)",
        lower_text
    )

    if language_match:
        memories.append({
            "memory_key": "language_preference",
            "memory_value": language_match.group(1).capitalize(),
            "category": "preferences"
        })

    # Interests
    interest_match = re.search(
        r"(?:i am interested in|i'm interested in|i love|i enjoy)"
        r"\s+(.+?)(?:[.!?]|$)",
        text,
        re.IGNORECASE
    )

    if interest_match:
        memories.append({
            "memory_key": "interest",
            "memory_value": interest_match.group(1).strip(),
            "category": "interests"
        })

    return memories


# --------------------------------------------------
# 2. SAVE OR UPDATE MEMORY
# --------------------------------------------------

def save_memories(user_id: str, memories: list[dict]):
    """
    Insert new memories or update existing memories.

    The combination of user_id and memory_key is unique.
    A new value replaces the previous value for that user.
    """

    with get_connection() as conn:

        for memory in memories:

            conn.execute(
                """
                INSERT INTO memories (
                    user_id,
                    memory_key,
                    memory_value,
                    category,
                    updated_at
                )
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)

                ON CONFLICT(user_id, memory_key)
                DO UPDATE SET
                    memory_value = excluded.memory_value,
                    category = excluded.category,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    user_id,
                    memory["memory_key"],
                    memory["memory_value"],
                    memory["category"]
                )
            )


# --------------------------------------------------
# 3. MEMORY RETRIEVAL
# --------------------------------------------------

def retrieve_memories(user_id: str, query: str) -> list[dict]:
    """
    Retrieve relevant memories based on query categories.
    Memories are always restricted to the requesting user.
    """

    lower_query = query.lower()

    category_keywords = {
        "goals": [
            "career", "job", "work", "profession",
            "switch", "company", "goal", "plan",
            "grow", "promotion"
        ],

        "interests": [
            "interest", "hobby", "like", "enjoy",
            "passion", "favourite"
        ],

        "preferences": [
            "prefer", "language", "hindi", "english",
            "tamil", "telugu", "kannada"
        ]
    }

    selected_categories = {
        category
        for category, keywords in category_keywords.items()
        if any(keyword in lower_query for keyword in keywords)
    }

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT memory_key, memory_value, category
            FROM memories
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,)
        ).fetchall()

    relevant_memories = []

    for row in rows:

        memory = dict(row)

        # Always include the user's language preference
        if memory["memory_key"] == "language_preference":
            relevant_memories.append(memory)

        elif memory["category"] in selected_categories:
            relevant_memories.append(memory)

    return relevant_memories


# --------------------------------------------------
# 4. GET ALL USER MEMORIES
# --------------------------------------------------

def get_all_memories(user_id: str) -> list[dict]:
    """
    Return all memories belonging to a particular user.
    """

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT memory_key, memory_value, category
            FROM memories
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,)
        ).fetchall()

    return [dict(row) for row in rows]

