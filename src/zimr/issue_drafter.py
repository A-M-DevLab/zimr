from .ollama import chat
from .schemas import IssueDraft

def draft_issue(note: str) -> IssueDraft:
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
    response = chat(messages, response_format=IssueDraft.model_json_schema()
    )
    issue_draft = IssueDraft.model_validate_json(response)
    return issue_draft
 