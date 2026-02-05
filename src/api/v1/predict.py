import json
import hashlib
import time

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from src.schemas.predict import PredictRequest, PredictResponse
from src.core.config import config
from src.core.metrics import (
    churn_predictions_total,
    churn_prediction_duration_seconds,
    churn_probability,
    cache_hits_total,
    cache_misses_total,
)


router = APIRouter(prefix="/predict")


@router.post("/", response_model=PredictResponse)
async def predict(req: PredictRequest, request: Request) -> PredictResponse:
    cache = request.app.state.cache
    model = request.app.state.model

    normalized = req.model_dump()

    payload_str = json.dumps(normalized, sort_keys=True)

    request_id = hashlib.md5(payload_str.encode()).hexdigest()
    cache_key = f"pred:{request_id}"
    cached = await cache.get_json(cache_key)
    if cached is not None:
        cache_hits_total.labels(cache_type="prediction").inc()
        resp = PredictResponse(**cached)
        churn_predictions_total.labels(churn_status="churn" if resp.churn else "no_churn").inc()
        churn_probability.observe(resp.churn_probability)
        return resp

    cache_misses_total.labels(cache_type="prediction").inc()

    if not model.is_loaded:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    start_time = time.time()
    proba = await run_in_threadpool(model.predict_proba, normalized)
    duration = time.time() - start_time

    churn_prediction_duration_seconds.observe(duration)

    resp = PredictResponse(
        request_id=request_id,
        churn_probability=proba,
        churn=proba >= config.threshold,
    )

    churn_predictions_total.labels(churn_status="churn" if resp.churn else "no_churn").inc()
    churn_probability.observe(proba)

    await cache.set_json(
        cache_key, resp.model_dump(mode="json"), ttl=config.redis_ttl_seconds
    )
    return resp


@router.post("/batch", response_model=list[PredictResponse])
async def batch_predict(req: list[PredictRequest], request: Request) -> list[PredictResponse]:
    from src.core.metrics import batch_predictions_total
    
    cache = request.app.state.cache
    model = request.app.state.model

    if not model.is_loaded:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    batch_size = len(req)
    batch_predictions_total.labels(batch_size=str(batch_size)).inc()

    results = [None] * len(req)
    to_predict_indices = []
    payloads_to_predict = []
    cache_meta = []
    cache_hits = 0
    cache_misses = 0

    for i, item in enumerate(req):
        normalized = item.model_dump()
        payload_str = json.dumps(normalized, sort_keys=True)
        request_id = hashlib.md5(payload_str.encode()).hexdigest()
        cache_key = f"pred:{request_id}"

        cached = await cache.get_json(cache_key)
        if cached:
            cache_hits += 1
            results[i] = PredictResponse(**cached)
            churn_predictions_total.labels(
                churn_status="churn" if results[i].churn else "no_churn"
            ).inc()
            churn_probability.observe(results[i].churn_probability)
        else:
            cache_misses += 1
            to_predict_indices.append(i)
            payloads_to_predict.append(normalized)
            cache_meta.append((cache_key, request_id))

    cache_hits_total.labels(cache_type="prediction").inc(cache_hits)
    cache_misses_total.labels(cache_type="prediction").inc(cache_misses)

    if payloads_to_predict:
        start_time = time.time()
        probas = model.predict_proba_batch(payloads_to_predict)
        duration = time.time() - start_time

        churn_prediction_duration_seconds.observe(duration / len(payloads_to_predict))

        for i, proba in enumerate(probas):
            cache_key, request_id = cache_meta[i]
            orig_idx = to_predict_indices[i]

            resp = PredictResponse(
                request_id=request_id,
                churn_probability=proba,
                churn=bool(proba >= config.threshold),
            )
            results[orig_idx] = resp
            
            churn_predictions_total.labels(
                churn_status="churn" if resp.churn else "no_churn"
            ).inc()
            churn_probability.observe(proba)
            
            await cache.set_json(
                cache_key, resp.model_dump(mode="json"), ttl=config.redis_ttl_seconds
            )

    return results