from typing import Any

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    """
    Example:
    {
        "features": {
            "OnlineBackup": "No",
            "Contract": "Month-to-month",
            "InternetService": "Fiber optic",
            "TechSupport": "No",
            "TotalCharges": 1234.56,
            "MonthlyCharges": 70.5,
            "tenure": 12
        }
    }
    """

    features: dict[str, Any] = Field(
        default_factory=dict,
        description="Feature dictionary: categorical (OnlineBackup, Contract, InternetService, TechSupport) and numerical (TotalCharges, MonthlyCharges, tenure)",
    )


class PredictResponse(BaseModel):
    request_id: str
    churn_probability: float
    churn: bool
