import argparse
import subprocess
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def read_staged_diff() -> str:
    result = subprocess.run(
        ["git", "diff", "--staged"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout

def review_diff(diff: str) -> str:
    payload = {
        "model": "gemma4:12b",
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


def main() -> None:
    parser = argparse.ArgumentParser(prog="zimr")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("review", help="Review staged Git changes with Gemma")
    parser.parse_args()

    try:
        subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        )

        diff = read_staged_diff()
        if not diff:
            print("No staged changes.")
            return

        print("Reviewing staged changes with gemma4:12b...", flush=True)
        print(review_diff(diff))
    except HTTPError as exc:
        parser.exit(1, f"zimr: Ollama returned HTTP {exc.code}: {exc.reason}\n")
    except URLError as exc:
        parser.exit(1, f"zimr: could not reach Ollama: {exc.reason}\n")
    except TimeoutError:
        parser.exit(1, "zimr: timed out waiting for Ollama's review\n")    
    except FileNotFoundError as exc:
        parser.exit(1, f"zimr: command not found: {exc.filename}\n")
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() if exc.stderr else str(exc)
        parser.exit(1, f"zimr: {detail}\n")


if __name__ == "__main__":
    main()