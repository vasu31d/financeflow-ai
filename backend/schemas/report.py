from datetime import date
from typing import Any

from pydantic import BaseModel


class ReportResponse(BaseModel):
    generated_at: date

    dashboard: dict

    monthly_spending: list

    category_breakdown: list

    vendor_spending: list

    financial_health: dict