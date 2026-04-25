import httpx
import json
from typing import AsyncGenerator, Dict, Any, Optional, List

from app.settings import settings
from app.logging import logger, log_error


class OllamaClient:
    """Async Ollama client supporting the full modern API (chat, thinking, tools, vision, embeddings, structured outputs)."""

    def __init__(self):
        self.base_url = settings.ollama_host.rstrip("/")
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(300.0, connect=10.0),
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        )

    async def close(self):
        """Clean up connection pool."""
        await self.client.aclose()

    # ====================== /api/chat (modern endpoint) ======================
    async def chat(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        system: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        think: bool = False,
        json_output: bool = False,
        format: Optional[str] = None,  # "json" for structured outputs
        images: Optional[List[str]] = None,  # base64 strings for vision
    ) -> Dict[str, Any]:
        """Modern /api/chat endpoint - supports thinking, tools, vision, structured outputs."""
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": options or {"temperature": 0.7, "num_ctx": 8192},
        }
        if system:
            payload["system"] = system
        if tools:
            payload["tools"] = tools
        if think:
            payload["think"] = True
        if json_output:
            payload["json"] = True  # Legacy structured output
        if format:
            payload["format"] = format  # Modern structured output
        if images:
            payload["images"] = images

        try:
            logger.info(
                f"ollama_chat_start - model={model}, think={think}, tools={bool(tools)}"
            )
            resp = await self.client.post(f"{self.base_url}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info(
                f"ollama_chat_success - model={model}, response_length={len(data.get('message', {}).get('content', ''))}"
            )
            return data
        except Exception as e:
            await log_error(f"ollama_chat_error - model={model}", exc=e)
            raise

    async def chat_stream(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        system: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        think: bool = False,
        json_output: bool = False,
        format: Optional[str] = None,
        images: Optional[List[str]] = None,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Streaming /api/chat."""
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": options or {"temperature": 0.7, "num_ctx": 8192},
        }
        if system:
            payload["system"] = system
        if tools:
            payload["tools"] = tools
        if think:
            payload["think"] = True
        if json_output:
            payload["json"] = True
        if format:
            payload["format"] = format
        if images:
            payload["images"] = images

        try:
            logger.info(f"ollama_chat_stream_start - model={model}, think={think}")
            async with self.client.stream(
                "POST", f"{self.base_url}/api/chat", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        yield json.loads(line)
        except Exception as e:
            await log_error(f"ollama_chat_stream_error - model={model}", exc=e)
            raise
        finally:
            logger.info(f"ollama_chat_stream_complete - model={model}")

    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Non-streaming generate (legacy)."""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": options or {"temperature": 0.7, "num_ctx": 8192},
        }
        if system:
            payload["system"] = system

        try:
            logger.info(
                f"ollama_generate_start - model={model}, has_system={bool(system)}"
            )
            resp = await self.client.post(f"{self.base_url}/api/generate", json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info(
                f"ollama_generate_success - model={model}, response_length={len(data.get('response', ''))}"
            )
            return data
        except Exception as e:
            await log_error(f"ollama_generate_error - model={model}", exc=e)
            raise

    async def generate_stream(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Streaming generate (legacy)."""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": options or {"temperature": 0.7, "num_ctx": 8192},
        }
        if system:
            payload["system"] = system

        try:
            logger.info(
                f"ollama_generate_stream_start - model={model}, has_system={bool(system)}"
            )
            async with self.client.stream(
                "POST", f"{self.base_url}/api/generate", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        yield json.loads(line)
        except Exception as e:
            await log_error(f"ollama_generate_stream_error - model={model}", exc=e)
            raise
        finally:
            logger.info(f"ollama_generate_stream_complete - model={model}")

    # ====================== Embeddings ======================
    async def embed(self, model: str, input: str) -> Dict[str, Any]:
        """Generate embeddings via /api/embed."""
        payload = {"model": model, "input": input}
        try:
            resp = await self.client.post(f"{self.base_url}/api/embed", json=payload)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error("ollama_embed_error", exc=e)
            raise

    # ====================== Model Management ======================
    async def create_model(
        self,
        model_name: str,
        modelfile: str,
    ) -> Dict[str, Any]:
        """Create a persistent custom model (Modelfile-style)."""
        payload = {"name": model_name, "modelfile": modelfile, "stream": False}
        try:
            logger.info(f"ollama_create_model_start - model_name={model_name}")
            resp = await self.client.post(f"{self.base_url}/api/create", json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info(
                f"ollama_create_model_success - model_name={model_name}, status={data.get('status')}"
            )
            return data
        except Exception as e:
            await log_error(
                f"ollama_create_model_error - model_name={model_name}", exc=e
            )
            raise

    async def create_model_stream(
        self,
        model_name: str,
        modelfile: str,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Streaming model creation."""
        payload = {"name": model_name, "modelfile": modelfile, "stream": True}
        try:
            logger.info(f"ollama_create_model_stream_start - model_name={model_name}")
            async with self.client.stream(
                "POST", f"{self.base_url}/api/create", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        yield json.loads(line)
        except Exception as e:
            await log_error(
                f"ollama_create_model_stream_error - model_name={model_name}", exc=e
            )
            raise
        finally:
            logger.info(
                f"ollama_create_model_stream_complete - model_name={model_name}"
            )

    async def list_models(self) -> Dict[str, Any]:
        """List all available models."""
        try:
            resp = await self.client.get(f"{self.base_url}/api/tags")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error("ollama_list_models_error", exc=e)
            raise

        # ====================== Additional Official Ollama Endpoints ======================

    async def ps(self) -> Dict[str, Any]:
        """List running models (/api/ps)."""
        try:
            resp = await self.client.get(f"{self.base_url}/api/ps")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error("ollama_ps_error", exc=e)
            raise

    async def show(self, model: str) -> Dict[str, Any]:
        """Show model details (/api/show)."""
        try:
            resp = await self.client.post(
                f"{self.base_url}/api/show", json={"name": model}
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error(f"ollama_show_error - model={model}", exc=e)
            raise

    async def copy_model(self, source: str, destination: str) -> Dict[str, Any]:
        """Copy a model (/api/copy)."""
        try:
            resp = await self.client.post(
                f"{self.base_url}/api/copy",
                json={"source": source, "destination": destination},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error(f"ollama_copy_model_error - source={source}", exc=e)
            raise

    async def pull(self, model: str) -> Dict[str, Any]:
        """Pull a model (non-streaming)."""
        payload = {"name": model, "stream": False}
        try:
            logger.info(f"ollama_pull_start - model={model}")
            resp = await self.client.post(f"{self.base_url}/api/pull", json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info(f"ollama_pull_success - model={model}")
            return data
        except Exception as e:
            await log_error(f"ollama_pull_error - model={model}", exc=e)
            raise

    async def pull_stream(self, model: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Pull a model with streaming progress."""
        payload = {"name": model, "stream": True}
        try:
            logger.info(f"ollama_pull_stream_start - model={model}")
            async with self.client.stream(
                "POST", f"{self.base_url}/api/pull", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        yield json.loads(line)
        except Exception as e:
            await log_error(f"ollama_pull_stream_error - model={model}", exc=e)
            raise
        finally:
            logger.info(f"ollama_pull_stream_complete - model={model}")

    async def push(self, model: str) -> Dict[str, Any]:
        """Push a model (non-streaming)."""
        payload = {"name": model, "stream": False}
        try:
            logger.info(f"ollama_push_start - model={model}")
            resp = await self.client.post(f"{self.base_url}/api/push", json=payload)
            resp.raise_for_status()
            data = resp.json()
            logger.info(f"ollama_push_success - model={model}")
            return data
        except Exception as e:
            await log_error(f"ollama_push_error - model={model}", exc=e)
            raise

    async def push_stream(self, model: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Push a model with streaming progress."""
        payload = {"name": model, "stream": True}
        try:
            logger.info(f"ollama_push_stream_start - model={model}")
            async with self.client.stream(
                "POST", f"{self.base_url}/api/push", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        yield json.loads(line)
        except Exception as e:
            await log_error(f"ollama_push_stream_error - model={model}", exc=e)
            raise
        finally:
            logger.info(f"ollama_push_stream_complete - model={model}")

    async def delete_model(self, model: str) -> Dict[str, Any]:
        """Delete a model (/api/delete)."""
        try:
            resp = await self.client.request(
                "DELETE", f"{self.base_url}/api/delete", json={"name": model}
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error(f"ollama_delete_model_error - model={model}", exc=e)
            raise

    async def version(self) -> Dict[str, Any]:
        """Get Ollama version (/api/version)."""
        try:
            resp = await self.client.get(f"{self.base_url}/api/version")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            await log_error("ollama_version_error", exc=e)
            raise


# Singleton (lifecycle managed in FastAPI startup/shutdown)
ollama_client = OllamaClient()
