"""FastAPI server — exposes /chat and OpenAI-compatible /v1/chat/completions."""

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.models import (
    ChatRequest, ChatResponse,
    OAIChatRequest, OAIChatResponse, OAIChoice, OAIMessage,
)
from agent.hypothesis_agent import run_agent

app = FastAPI(
    title="BioHypothesis Validator",
    description="Validate biomedical hypotheses using PubMed + BioNeMo NIM + NVIDIA LLM",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Simple chat endpoint. Send a hypothesis, get a Markdown report."""
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")
    result = run_agent(req.message)
    return ChatResponse(content=result)


@app.post("/v1/chat/completions", response_model=OAIChatResponse)
def oai_chat(req: OAIChatRequest):
    """OpenAI-compatible endpoint — used by OpenClaw and generic clients."""
    # Extract last user message as the hypothesis
    user_msgs = [m for m in req.messages if m.role == "user"]
    if not user_msgs:
        raise HTTPException(status_code=400, detail="no user message found")
    hypothesis = user_msgs[-1].content

    result = run_agent(hypothesis)
    return OAIChatResponse(
        choices=[OAIChoice(message=OAIMessage(role="assistant", content=result))]
    )
