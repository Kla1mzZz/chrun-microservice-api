from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.config import config
from src.core.metrics import PrometheusMiddleware, get_metrics_response, model_loaded, redis_connected
from src.storage.redis_client import RedisCache
from src.ml.model import ModelService
from src.api.health import router as health_router
from src.api import router as api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    cache = RedisCache.from_settings(config)
    model = ModelService.from_settings(config)
    await cache.connect()
    await model.load()
    app.state.cache = cache
    app.state.model = model
    
    # Update Prometheus metrics
    model_loaded.set(1 if model.is_loaded else 0)
    redis_connected.set(1 if await cache.ping() else 0)
    
    yield
    await cache.close()


app = FastAPI(title="Churn ML Microservice", version="0.1.0", lifespan=lifespan)

# Add Prometheus middleware
app.add_middleware(PrometheusMiddleware)

# Add metrics endpoint
app.add_api_route("/metrics", get_metrics_response, methods=["GET"])

app.include_router(health_router)
app.include_router(api_router)
