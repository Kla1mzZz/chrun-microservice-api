from fastapi import APIRouter, Request
from typing import Any

from src.core.metrics import model_loaded, redis_connected


router = APIRouter(tags=["Health"])


@router.get("/health")
async def health(request: Request) -> dict[str, Any]:
    cache = request.app.state.cache
    model = request.app.state.model
    redis_ok = await cache.ping()
    
    # Update Prometheus metrics
    model_loaded.set(1 if model.is_loaded else 0)
    redis_connected.set(1 if redis_ok else 0)
    
    return {
        "status": "ok",
        "redis": "ok" if redis_ok else "down",
        "model_loaded": model.is_loaded,
    }
