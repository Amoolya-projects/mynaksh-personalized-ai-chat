
import ollama

MODEL_NAME = "qwen3.5:0.8b"


def generate_response(message, conversation_history, memories) -> str:

    memory_context = "\n".join(
        f"- {memory['memory_key']}: {memory['memory_value']}"
        for memory in memories
    )

    history_context = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in conversation_history[-4:]
    )

    preferred_language = next(
        (
            memory["memory_value"]
            for memory in memories
            if memory["memory_key"] == "language_preference"
        ),
        None
    )

    instructions = [
        "Answer the user's current message directly.",
        "Use the conversation history to understand the current context.",
        "Use stored memories only when they are relevant.",
        "Do not invent personal details or assume information that is not provided.",
        "Keep the response clear, natural and useful."
    ]

    if preferred_language:
        instructions.append(
            f"Respond entirely in {preferred_language}."
        )

    prompt = f"""
You are a helpful personalised AI assistant.

STORED USER MEMORIES:
{memory_context or "No stored memories available."}

RECENT CONVERSATION:
{history_context or "No previous messages in this session."}

CURRENT USER MESSAGE:
{message}

INSTRUCTIONS:
{chr(10).join(f"{i + 1}. {instruction}" for i, instruction in enumerate(instructions))}

Write your response:
"""

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful and natural conversational assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2,
                "num_predict": 350,
                "num_ctx": 2048
            },
            think=False,
            keep_alive="5m"
        )

        content = response.get("message", {}).get(
            "content", ""
        ).strip()

        if not content:
            raise ValueError("Empty response from Ollama")

        return content

    except Exception as error:
        print("LLM ERROR:", str(error))

        return (
            "I'm having trouble generating a response right now. "
            "Please try again."
        )

