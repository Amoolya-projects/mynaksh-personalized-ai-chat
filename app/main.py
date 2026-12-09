
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.database import init_db
from app.chat_service import process_chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="MyNaksh Personalized AI Chat",
    description="AI chat API with session history and long-term memory.",
    version="1.0.0",
    lifespan=lifespan
)


class ChatRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    user_id: str
    session_id: str
    response: str
    context_used: list[str]


@app.get("/")
def root():
    return {
        "message": "MyNaksh Personalized AI Chat API is running."
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = process_chat(
            user_id=request.user_id,
            session_id=request.session_id,
            message=request.message
        )
        return result
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

