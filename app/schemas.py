from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    top_k: int | None = Field(default=None, ge=1, le=12)


class Citation(BaseModel):
    document: str
    chunk_id: str
    excerpt: str
    distance: float | None = None


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    provider: str
    model: str


class FeedbackRequest(BaseModel):
    question: str
    answer: str
    rating: int = Field(ge=1, le=5)
    comment: str = ""
