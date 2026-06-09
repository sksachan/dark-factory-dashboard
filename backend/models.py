from typing import Literal, Optional

from pydantic import BaseModel, field_validator


class RunSummary(BaseModel):
    run_id: str
    timestamp: str
    risk_level: str
    release_decision: Optional[str] = None


class RunListResponse(BaseModel):
    runs: list[RunSummary]


class RunDetail(BaseModel):
    run_id: str
    timestamp: str
    risk_level: str
    release_decision: Optional[str] = None
    user_stories_md: Optional[str] = None
    technical_spec_md: Optional[str] = None
    policy_decision: Optional[dict] = None


class IssueRequest(BaseModel):
    title: str
    description: str
    risk: Literal["low", "medium", "high"] = "low"
    out_of_scope: Optional[str] = ""

    @field_validator("title", "description")
    @classmethod
    def must_be_non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must be non-empty")
        return v


class IssueResponse(BaseModel):
    file_path: str
