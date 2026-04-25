from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime, timezone

from app.settings import settings
from app.ollama_client import ollama_client
from app.models import ChatRequest, ChatResponse, HealthResponse, ModelCreateRequest
from app.logging import logger, log_error
from app.gpu import gpu_manager  # new singleton (no legacy wrappers)

# Import database components
from app.database import log_conversation, redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan manager for async resources."""
    logger.info("backend_startup - initializing services")
    try:
        # Inject Redis client into GPU manager
        gpu_manager.set_redis_client(redis_client)

        # Test Ollama connection
        await ollama_client.list_models()
        logger.info("ollama_connection_success")
    except Exception as e:
        await log_error("startup_failed", exc=e)
    yield
    await ollama_client.close()
    logger.info("backend_shutdown - resources cleaned up")


app = FastAPI(
    title="AI Services Backend",
    description="Production-ready agentic backend with dynamic system prompts and Ollama integration",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> HealthResponse:
    """Health check with proper separate Redis check (not via GPU)."""
    try:
        mongo_ok = True  # TODO: add real Mongo ping later if needed
        # Direct Redis health check
        redis_ok = redis_client.ping() if redis_client else False
        gpu_status = await gpu_manager.get_gpu_status()

        return HealthResponse(
            status="healthy" if redis_ok else "degraded",
            mongo_logging=mongo_ok,
            redis_connected=redis_ok,
        )
    except Exception as e:
        await log_error("health_check_failed", exc=e)
        return HealthResponse(
            status="degraded", mongo_logging=False, redis_connected=False
        )


@app.get("/models")
async def list_models():
    """List all Ollama models."""
    try:
        return await ollama_client.list_models()
    except Exception as e:
        await log_error("list_models_failed", exc=e)
        raise HTTPException(status_code=500, detail="Failed to list models")


@app.post("/models/create")
async def create_model(request: ModelCreateRequest):
    """Create a persistent custom model (Modelfile-style)."""
    try:
        result = await ollama_client.create_model(request.name, request.modelfile)
        logger.info(f"model_created - name={request.name}")
        return result
    except Exception as e:
        await log_error(
            "model_creation_failed", exc=e, context={"model_name": request.name}
        )
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint with dynamic system prompt + options + conversation logging."""
    session_id = (
        request.session_id
        or f"session_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    )

    # GPU scheduler check using the new manager
    if not await gpu_manager.acquire_gpu_with_queue():
        logger.warning("gpu_busy - request rejected")
        return ChatResponse(
            response="GPU is currently busy. Please try again later.",
            session_id=session_id,
            timestamp=datetime.now(timezone.utc),
        )

    try:
        logger.info(
            f"chat_request_start - model={request.model or settings.ollama_default_model}, has_system={bool(request.system)}"
        )

        response_data = await ollama_client.generate(
            model=request.model or settings.ollama_default_model,
            prompt=request.message,
            system=request.system,
            options=request.options,
        )

        final_response = response_data.get("response", "")

        # ✅ Actually log the conversation to MongoDB
        await log_conversation(
            session_id=session_id,
            user_message=request.message,
            assistant_response=final_response,
            model=request.model or settings.ollama_default_model,
        )

        logger.info(f"chat_request_success - response_length={len(final_response)}")
        return ChatResponse(
            response=final_response,
            session_id=session_id,
            timestamp=datetime.now(timezone.utc),
        )

    except Exception as e:
        await log_error(
            "chat_request_failed", exc=e, context={"session_id": session_id}
        )
        raise HTTPException(status_code=500, detail="Internal server error")
    finally:
        await gpu_manager.release_gpu()


@app.post("/v1/chat/completions")
async def openai_compatible():
    return JSONResponse(
        status_code=501,
        content={"error": "OpenAI-compatible endpoint coming in Phase 4"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.app_host, port=settings.app_port)
