import argparse
import subprocess


def read_staged_diff() -> str:
    result = subprocess.run(
        ["git", "diff", "--staged"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout

def review_diff(diff: str) -> str:
    prompt = (
        "Review this staged Git diff. In one sentence, summarize what changes. "
        "If you see a concrete bug, explain when it would occur. "
        "Base your review only on the diff below.\n\n"
        + diff
    )
    result = subprocess.run(
        ["ollama", "run", "gemma4:12b"],
        input=prompt,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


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
    except FileNotFoundError as exc:
        parser.exit(1, f"zimr: command not found: {exc.filename}\n")
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() if exc.stderr else str(exc)
        parser.exit(1, f"zimr: {detail}\n")


if __name__ == "__main__":
    main()