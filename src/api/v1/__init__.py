from fastapi import APIRouter
from src.api.v1.predict import router as predict_router

router = APIRouter(prefix="/v1", tags=["v1"])

router.include_router(predict_router)
