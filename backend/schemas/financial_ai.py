from typing import List
from pydantic import BaseModel


class FinancialAIResponse(BaseModel):
    dashboard: dict
    financial_health: dict
    insights: List[str]
    