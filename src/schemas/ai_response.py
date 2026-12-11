from pydantic import BaseModel


class AIResponse(BaseModel):
    content: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    model: str | None = None