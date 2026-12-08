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
    auth_user = run_gh(["api", "user", "--jq", ".login"])
    return auth_user

def resolve_repository(repo: str | None = None) -> str:
    args = ["repo", "view"]
    
    if repo:
        args.append(repo)
    args.extend(["--json", "nameWithOwner", "--jq", ".nameWithOwner"])
    repo_info = run_gh(args).strip()

    return repo_info

def get_assignable_users(repo: str) -> list[str]:
    endpoint = f"https://api.github.com/repos/{repo}/assignees?per_page=100"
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
    