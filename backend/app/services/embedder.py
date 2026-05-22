"""Embedding service: semantic vectors via Ollama + ChromaDB storage."""
from __future__ import annotations

import logging

import chromadb

from app.core.config import settings
from app.services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class EmbedderService:
    """Manages semantic embeddings for resumes and job descriptions."""

    def __init__(self) -> None:
        self.ollama = OllamaClient()
        self._chroma: chromadb.AsyncHttpClient | None = None

    async def _get_chroma(self) -> chromadb.AsyncHttpClient:
        if self._chroma is None:
            self._chroma = await chromadb.AsyncHttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT,
            )
        return self._chroma

    async def embed_resume(self, resume_id: str, resume_text: str) -> None:
        """Embed resume text and store in ChromaDB.

        Args:
            resume_id: UUID of the resume.
            resume_text: Full text content of the resume.
        """
        try:
            vector = await self.ollama.embed(resume_text[:2000])
            chroma = await self._get_chroma()
            collection = await chroma.get_or_create_collection(
                settings.CHROMA_COLLECTION_RESUMES
            )
            await collection.upsert(
                ids=[resume_id],
                embeddings=[vector],
                documents=[resume_text[:2000]],
                metadatas=[{"resume_id": resume_id}],
            )
        except Exception as exc:
            logger.error("Failed to embed resume %s: %s", resume_id, exc)

    async def embed_job(self, job_id: str, job_text: str) -> None:
        """Embed job description text and store in ChromaDB.

        Args:
            job_id: UUID of the job description.
            job_text: Full text content of the job description.
        """
        try:
            vector = await self.ollama.embed(job_text[:2000])
            chroma = await self._get_chroma()
            collection = await chroma.get_or_create_collection(
                settings.CHROMA_COLLECTION_JOBS
            )
            await collection.upsert(
                ids=[job_id],
                embeddings=[vector],
                documents=[job_text[:2000]],
                metadatas=[{"job_id": job_id}],
            )
        except Exception as exc:
            logger.error("Failed to embed job %s: %s", job_id, exc)

    async def semantic_skill_similarity(
        self,
        resume_skills: list[str],
        job_skills: list[str],
    ) -> float:
        """Compute cosine similarity between resume and job skill sets.

        Args:
            resume_skills: List of skills from the resume.
            job_skills: List of required skills from the JD.

        Returns:
            Similarity score between 0.0 and 1.0.
        """
        if not resume_skills or not job_skills:
            return 0.0

        try:
            resume_vec = await self.ollama.embed(" ".join(resume_skills))
            job_vec = await self.ollama.embed(" ".join(job_skills))
            return self._cosine_similarity(resume_vec, job_vec)
        except Exception as exc:
            logger.error("Semantic similarity failed: %s", exc)
            return 0.0

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        if not a or not b or len(a) != len(b):
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        mag_a = sum(x ** 2 for x in a) ** 0.5
        mag_b = sum(x ** 2 for x in b) ** 0.5
        if mag_a == 0 or mag_b == 0:
            return 0.0
        return dot / (mag_a * mag_b)
