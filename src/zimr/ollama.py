import json
from urllib.request import Request, urlopen


MODEL = "gemma4:12b"

def chat(
    messages: list[dict[str, str]],
    *,
    response_format: dict | None = None
) -> str:
    payload = {
        "model": MODEL,
        "stream": False,
        "think": False,
        "messages": messages,
    }

    if response_format is not None:
        payload["format"] = response_format

    request = Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        result = json.load(response)

    return result["message"]["content"].strip()
