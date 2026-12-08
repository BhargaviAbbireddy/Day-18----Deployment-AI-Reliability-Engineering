from contextlib import asynccontextmanager
from pathlib import Path
import asyncio
import sys
import os
import secrets

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

import rag

API_KEY = os.getenv("API_KEY", "day18-demo-key-change-me")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

limiter = Limiter(key_func=get_remote_address)


async def verify_api_key(api_key: str = Depends(api_key_header)):
    if not api_key or not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key"
        )
    return api_key


@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(rag.ingest)
    yield


app = FastAPI(
    title="Day 18 RAG API",
    description="FastAPI service for the Hybrid RAG Assistant",
    version="1.0.0",
    lifespan=lifespan
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/ask", response_model=AskResponse)
@limiter.limit("5/minute")
async def ask(
    request: Request,
    body: AskRequest,
    api_key: str = Depends(verify_api_key)
):
    try:
        results = await asyncio.wait_for(
            asyncio.to_thread(
                rag.retrieve, body.question, 3
            ),
            timeout=30
        )

        if not results or results[0]["score"] < 0.25:
            answer = "Not found in the provided documents."
        else:
            context = "\n".join(item["text"] for item in results)
            answer = f"Relevant information:\n{context}"

        sources = [item["id"] for item in results]

        return AskResponse(
            question=body.question,
            answer=answer,
            sources=sources
        )

    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Request timed out. Please try again."
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the question."
        ) from error
