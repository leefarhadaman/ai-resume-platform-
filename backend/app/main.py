"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    # Startup: verify Ollama models are available
    from app.services.ollama_client import OllamaClient
    client = OllamaClient()
    await client.verify_models()
    yield
    # Shutdown: nothing to clean up currently


app = FastAPI(
    title="AI Resume Intelligence API",
    description="Privacy-first AI career assistant — resume parsing, ATS scoring, and optimization.",
    version="1.0.0",
    docs_url="/docs" if settings.APP_DEBUG else None,
    redoc_url="/redoc" if settings.APP_DEBUG else None,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health_check() -> dict:
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "env": settings.APP_ENV,
        "version": "1.0.0",
    }


@app.get("/health/detailed", tags=["health"])
async def detailed_health_check() -> dict:
    """Detailed health check — verifies all downstream services."""
    import httpx
    from app.core.database import engine
    from sqlalchemy import text

    results: dict = {"status": "healthy", "services": {}}

    # Database
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        results["services"]["database"] = "connected"
    except Exception as exc:
        results["services"]["database"] = f"error: {exc}"
        results["status"] = "degraded"

    # Ollama
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            results["services"]["ollama"] = "connected" if resp.status_code == 200 else "error"
    except Exception:
        results["services"]["ollama"] = "unreachable"
        results["status"] = "degraded"

    # Redis
    try:
        import redis.asyncio as aioredis
        r = aioredis.from_url(settings.REDIS_URL)
        await r.ping()
        await r.aclose()
        results["services"]["redis"] = "connected"
    except Exception:
        results["services"]["redis"] = "unreachable"
        results["status"] = "degraded"

    return results


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all exception handler — returns structured error response."""
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred.",
            }
        },
    )
