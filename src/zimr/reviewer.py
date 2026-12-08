import json
from urllib.request import Request, urlopen


MODEL = "gemma4:12b"


def review_diff(diff: str) -> str:
    payload = {
        "model": MODEL,
        "stream": False,
        "think": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Review the staged Git diff. Summarize the change in one "
                    "sentence. If you find a concrete bug, explain when it occurs. "
                    "Base your review only on the supplied diff."
                ),
            },
            {"role": "user", "content": diff},
        ],
    }
    request = Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        result = json.load(response)

    return result["message"]["content"].strip()