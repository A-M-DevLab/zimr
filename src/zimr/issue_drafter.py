from .ollama import chat
from .schemas import IssueDraft, IssueTitle


def draft_issue(
    note: str | None = None,
    *,
    title: str | None = None,
    description: str | None = None,
) -> IssueDraft:

    if note is not None and description is not None:
        raise ValueError(
            "Provide either a note or a description, not both."
        )

    if note is None and description is None:
        raise ValueError(
            "A note or description is required."
        )
    if note is not None and not note.strip():
        raise ValueError(
            "Note cannot be empty or whitespace."
        )

    if note is None and description is None:
        raise ValueError(
            "A note or description is required."
        )

    if note is not None and not note.strip():
        raise ValueError(
            "Note cannot be empty or whitespace."
        )

    # Path 1: Title and description provided.
    # No LLM needed.
    if title is not None and description is not None:
        return IssueDraft(title=title, body=description)

    # Path 2: Description provided.
    # Generate only the title.
    if description is not None:
        messages = [
            {
                "role": "system",
                "content": (
                    "Generate a concise, actionable GitHub issue title "
                    "based on the supplied description. "
                    "Do not introduce new requirements or assumptions."
                ),
            },
            {"role": "user", "content": description},
        ]

        response = chat(
            messages,
            response_format=IssueTitle.model_json_schema()
        )

        generated = IssueTitle.model_validate_json(response)

        return IssueDraft(
            title=generated.title,
            body=description
        )

    # Path 3: Natural-language note provided.
    # Generate both title and body.
    messages = [
        {
            "role": "system",
            "content": (
                "You are a software engineering assistant drafting GitHub issues. "
                "Generate a concise, actionable title and a clear Markdown body. "
                "Use only information provided in the user's note. "
                "Do not assume an architecture, framework, API, or user interface. "
                "Do not introduce additional requirements or expand the scope. "
                "Include acceptance criteria only when supported by the note. "
                "Keep the body concise and proportional to the task. "
                "Return a JSON object matching the provided schema."
            ),
        },
        {"role": "user", "content": note},
    ]

    response = chat(
        messages,
        response_format=IssueDraft.model_json_schema()
    )

    issue_draft = IssueDraft.model_validate_json(response)

    if title is not None:
        return IssueDraft(title=title, body=issue_draft.body)

    return issue_draft