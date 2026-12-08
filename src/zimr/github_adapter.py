import subprocess


def run_gh(
    args: list[str],
    *,
    input_text: str | None = None,
) -> str:
    result = subprocess.run(
        ["gh", *args],
        input=input_text,
        text=True,
        check=True,
        timeout=30,
        capture_output=True,
    )

    return result.stdout

def get_active_account() -> str:
    auth_user = run_gh(["api", "user", "--jq", ".login"]).strip()
    return auth_user

def resolve_repository(repo: str | None = None) -> str:
    args = ["repo", "view"]
    
    if repo:
        args.append(repo)
    args.extend(["--json", "nameWithOwner", "--jq", ".nameWithOwner"])
    repo_info = run_gh(args).strip()

    return repo_info

def get_assignable_users(repo: str) -> list[str]:
    endpoint = f"repos/{repo}/assignees?per_page=100"
    args = ["api","--hostname", "github.com", "--paginate", endpoint, "--jq", ".[].login"]
    response = run_gh(args)
    return response.splitlines()

def resolve_assignee(
    repo: str,
    assignee: str | None = None
) -> str | None:
    if assignee is None:
        return None

    if assignee == "@me":
        assignee = get_active_account()

    assignable_users = get_assignable_users(repo)

    if assignee not in assignable_users:
        raise ValueError(
            f"Assignee {assignee} is not eligible for repository {repo}"
        )

    return assignee

def get_repo_labels(repo: str) -> list[str]:
    endpoint = f"repos/{repo}/labels?per_page=20"
    args = ["api","--hostname", "github.com", "--paginate", endpoint, "--jq", ".[].name"]
    response = run_gh(args)
    return response.splitlines()

def validate_labels(repo: str, labels: list[str]) -> list[str]:  
    if not labels:
        return []

    available_labels = get_repo_labels(repo)

    invalid_labels = [label for label in labels if label not in available_labels]

    if invalid_labels:
        raise ValueError(f"Invalid labels: {invalid_labels}")

    return labels