from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field

class CopilotAsk(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=3, max_length=1200)
    medicine: str | None = Field(default=None, max_length=160)
    region: str | None = Field(default=None, max_length=120)

class CopilotSource(BaseModel):
    id: str
    kind: str
    title: str
    excerpt: str
    source_url: str | None = None
    organization: str | None = None
    publication_date: date | None = None
    assessed_at: datetime | None = None
    similarity: float | None = None

class CopilotResponse(BaseModel):
    answer: str | None
    available: bool
    reason: str | None = None
    citations: list[str] = Field(default_factory=list)
    sources: list[CopilotSource] = Field(default_factory=list)
    conversation_context: dict[str, str | None] = Field(default_factory=dict)
