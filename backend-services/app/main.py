import requests
import json
import uuid
import os
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.models import ChatRequest, ChatResponse, HealthResponse
from app.settings import settings
from app.database import init_database, close_database, get_redis, get_db
from app.logging import log_error, logger
from app.gpu import acquire_gpu_with_queue, release_gpu, get_gpu_status

TESTING = os.getenv("TESTING") == "true"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Backend Services...")
    await init_database()
    yield

    # Shutdown
    logger.info("Shutting down Backend Services...")
    await close_database()


app = FastAPI(
    title="AI Orchestration Cluster - Backend Services",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# === Endpoints ===
@app.get("/")
async def root():
    return {"status": "Backend Services running", "version": "0.2.0"}


@app.get("/health", response_model=HealthResponse)
async def health():
    redis = get_redis()
    db = get_db()
    return HealthResponse(
        status="ok", mongo_logging=db is not None, redis_connected=redis is not None
    )


@app.get("/gpu/status")
async def gpu_status():
    redis = get_redis()
    status = await get_gpu_status(redis)
    return status


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = (
        request.session_id or f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    )
    redis = get_redis()
    db = get_db()
    request_id = str(uuid.uuid4())

    try:
        # GPU Access (gracefully handle no Redis)
        try:
            gpu_granted = await acquire_gpu_with_queue(redis, request_id=request_id)

            if not gpu_granted:
                return ChatResponse(
                    response="GPU is currently busy. Please try again later.",
                    tools_used=[],
                    session_id=session_id,
                )
        except Exception as e:
            logger.error(f"GPU queue error: {e}")
            gpu_granted = True  # Allow access if Redis fails

        # Load history (safe even without Redis)
        history = []
        if redis:
            try:
                hist = await redis.get(f"history:{session_id}")
                if hist:
                    history = json.loads(hist)
            except Exception:
                pass  # Ignore Redis errors in chat

        # Build prompt
        prompt = ""
        for msg in history[-6:]:
            prompt += f"{msg['role']}: {msg['content']}\n"
        prompt += f"User: {request.message}\nAssistant: "

        # Call Ollama
        ollama_resp = requests.post(
            f"{settings.ollama_host}/api/generate",
            json={
                "model": request.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.7},
            },
            timeout=120,
        )
        ollama_resp.raise_for_status()
        assistant_response = ollama_resp.json().get("response", "No response.")

        # Save history (safe)
        history.append({"role": "user", "content": request.message})
        history.append({"role": "assistant", "content": assistant_response})
        if redis:
            try:
                await redis.set(
                    f"history:{session_id}", json.dumps(history[-12:]), ex=7200
                )
            except Exception:
                pass

        # Save to MongoDB (safe)
        if db is not None:
            try:
                await db["conversations"].insert_one(
                    {
                        "session_id": session_id,
                        "user_message": request.message,
                        "assistant_response": assistant_response,
                        "model": request.model,
                        "timestamp": datetime.utcnow(),
                    }
                )
            except Exception:
                pass

        return ChatResponse(
            response=assistant_response, tools_used=[], session_id=session_id
        )

    except Exception as e:
        await log_error("Error in /chat endpoint", e, {"session_id": session_id})
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Always try to release GPU
        if redis:
            try:
                await release_gpu(redis, request_id=request_id)
            except Exception:
                pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=5010)
