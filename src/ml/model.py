import joblib
from loguru import logger
import pandas as pd
from typing import Any
from pathlib import Path


class ModelService:
    def __init__(self, model_path: str, strict: bool = True):
        self.path = Path(model_path)
        self.strict = strict
        self._model: Any | None = None
        self.categorical_features = [
            "OnlineBackup",
            "Contract",
            "InternetService",
            "TechSupport",
        ]
        self.numeric_features = ["TotalCharges", "MonthlyCharges", "tenure"]
        self._all_features = self.categorical_features + self.numeric_features

    @classmethod
    def from_settings(cls, config):
        return cls(
            model_path=config.model_path, strict=True
        )

    async def load(self):
        if not self.path.exists():
            msg = f"Model {self.path} not found at {self.path}"
            if self.strict:
                logger.error(f"CRITICAL: {msg}")
                raise FileNotFoundError(msg)
            logger.warning(f"{msg}. Using dummy prediction.")
            return

        try:
            self._model = joblib.load(self.path)
            logger.info(f"Model {self.path} loaded successfully.")
        except Exception as e:
            logger.exception("Failed to load model artifact")
            raise RuntimeError(f"Initialization failed: {e}")

    def predict_proba(self, payload: dict) -> float:
        if not self._model and self.strict:
            raise RuntimeError("Model is not loaded")

        try:
            feats = payload.get("features", {})

            feature_dict = {}
            for feature in self._all_features:
                value = (
                    feats.get(feature)
                    or feats.get(feature.lower())
                    or feats.get(feature.capitalize())
                )
                feature_dict[feature] = value

            df = pd.DataFrame([feature_dict], columns=self._all_features)

        except (ValueError, TypeError, KeyError) as e:
            logger.error(f"Data error: {e}")
            raise

        if hasattr(self._model, "predict_proba"):
            proba = self._model.predict_proba(df)
            return float(proba[0][1])

        pred = self._model.predict(df)
        return float(pred[0])

    def predict_proba_batch(self, payloads: list[dict]) -> list[float]:
        if not self._model and self.strict:
            raise RuntimeError("Model is not loaded")
        if not payloads:
            return []

        try:
            data = [p.get("features", {}) for p in payloads]
            df = pd.DataFrame(data)
            df = df.reindex(columns=self._all_features)

        except Exception as e:
            logger.error(f"Data conversion error: {e}")
            raise

        if hasattr(self._model, "predict_proba"):
            proba = self._model.predict_proba(df)
            return proba[:, 1].tolist()

        return self._model.predict(df).tolist()

    @property
    def is_loaded(self) -> bool:
        return self._model is not None
