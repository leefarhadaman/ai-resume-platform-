"""Ollama HTTP API wrapper with retry logic and model routing."""
import json
import logging
from typing import Literal

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = logging.getLogger(__name__)

TaskType = Literal["extract", "reason", "embed", "code"]


class OllamaClient:
    """Async client for the Ollama local LLM API."""

    def __init__(self) -> None:
        self.base_url = settings.OLLAMA_BASE_URL
        self.timeout = settings.OLLAMA_TIMEOUT_SECONDS

    def get_model_for_task(self, task: TaskType) -> str:
        """Route tasks to the appropriate model."""
        routing = {
            "extract": settings.OLLAMA_FAST_MODEL,
            "reason": settings.OLLAMA_PRIMARY_MODEL,
            "embed": settings.OLLAMA_EMBED_MODEL,
            "code": "codellama",
        }
        return routing.get(task, settings.OLLAMA_PRIMARY_MODEL)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def generate(
        self,
        prompt: str,
        task: TaskType = "reason",
        model: str | None = None,
        json_mode: bool = False,
    ) -> str:
        """Generate a completion from Ollama.

        Args:
            prompt: The input prompt.
            task: Task type used for model routing if model is not specified.
            model: Override model name.
            json_mode: If True, instructs the model to return valid JSON.

        Returns:
            Generated text string.
        """
        selected_model = model or self.get_model_for_task(task)
        payload: dict = {
            "model": selected_model,
            "prompt": prompt,
            "stream": False,
        }
        if json_mode:
            payload["format"] = "json"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def embed(self, text: str) -> list[float]:
        """Generate an embedding vector for the given text.

        Args:
            text: Input text to embed.

        Returns:
            List of floats representing the embedding vector.
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={"model": settings.OLLAMA_EMBED_MODEL, "prompt": text},
            )
            response.raise_for_status()
            return response.json().get("embedding", [])

    async def verify_models(self) -> None:
        """Check that required models are available in Ollama on startup."""
        required = [
            settings.OLLAMA_PRIMARY_MODEL,
            settings.OLLAMA_FAST_MODEL,
            settings.OLLAMA_EMBED_MODEL,
        ]
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                available = {m["name"].split(":")[0] for m in response.json().get("models", [])}
                for model in required:
                    if model not in available:
                        logger.warning(
                            "Ollama model '%s' not found. Run: ollama pull %s", model, model
                        )
        except Exception as exc:
            logger.warning("Could not verify Ollama models: %s", exc)
