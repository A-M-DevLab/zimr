from .ollama import chat

def review_diff(diff: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "Review the staged Git diff. Summarize the change in one "
                "sentence. If you find a concrete bug, explain when it occurs. "
                "Base your review only on the supplied diff."
            ),
        },
        {"role": "user", "content": diff},
    ]

    return chat(messages)