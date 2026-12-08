from pydantic import BaseModel, Field


class IssueDraft(BaseModel):
    title: str = Field(min_length=1)
    body: str


class IssuePreview(BaseModel):
    account: str
    repository: str
    draft: IssueDraft
    assignee: str | None = None
    labels: list[str] = Field(default_factory=list)

class IssueTitle(BaseModel):
    title: str = Field(min_length=1)