from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    role: str = "assistant"
    content: str


# OpenAI-compatible format (for OpenClaw / generic clients)
class OAIMessage(BaseModel):
    role: str
    content: str


class OAIChatRequest(BaseModel):
    model: Optional[str] = None
    messages: list[OAIMessage]
    stream: Optional[bool] = False


class OAIChoice(BaseModel):
    index: int = 0
    message: OAIMessage
    finish_reason: str = "stop"


class OAIChatResponse(BaseModel):
    id: str = "biohyp-1"
    object: str = "chat.completion"
    choices: list[OAIChoice]
