from pydantic import BaseModel, Field
from typing import List


class FinancialRecommendation(BaseModel):
    message: str = Field(..., description="Recommendation message")


class FinancialHealthResponse(BaseModel):
    score: float = Field(..., ge=0, le=100)
    status: str

    income: float
    expense: float
    savings: float

    savings_rate: float
    budget_score: float

    recommendations: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "score": 87.5,
                "status": "Excellent",
                "income": 150000,
                "expense": 85000,
                "savings": 65000,
                "savings_rate": 43.33,
                "budget_score": 92.0,
                "recommendations": [
                    "Your financial health is excellent."
                ]
            }
        }