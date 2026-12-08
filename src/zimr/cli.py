import argparse
import subprocess
from urllib.error import HTTPError, URLError

from .git_adapter import read_staged_diff
from .ollama import MODEL
from .reviewer import review_diff


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="zimr",
        description="Review staged Git changes with a local Ollama model.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("review", help="Review staged Git changes")
    parser.parse_args()

    try:
        diff = read_staged_diff()
        if not diff:
            print("No staged changes.")
            return

        print(f"Reviewing staged changes with {MODEL}...", flush=True)
        print(review_diff(diff))

    except FileNotFoundError as exc:
        parser.exit(1, f"zimr: command not found: {exc.filename}\n")
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() if exc.stderr else str(exc)
        parser.exit(1, f"zimr: {detail}\n")
    except HTTPError as exc:
        parser.exit(1, f"zimr: Ollama returned HTTP {exc.code}: {exc.reason}\n")
    except URLError as exc:
        parser.exit(1, f"zimr: could not reach Ollama: {exc.reason}\n")
    except TimeoutError:
        parser.exit(1, "zimr: timed out waiting for Ollama's review\n")


if __name__ == "__main__":
    main()