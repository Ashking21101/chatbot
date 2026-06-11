from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .models import ChatRequest, ChatResponse
from .chat import chat

app = FastAPI(title="AI Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_ROLE_MAP = {
    "user": HumanMessage,
    "assistant": AIMessage,
    "system": SystemMessage,
}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    messages = []
    for msg in request.messages:
        cls = _ROLE_MAP.get(msg.role)
        if cls is None:
            raise HTTPException(status_code=400, detail=f"Unknown role: {msg.role}")
        messages.append(cls(content=msg.content))

    response = chat(messages)
    return ChatResponse(response=response)
