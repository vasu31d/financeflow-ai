from pydantic import BaseModel
from datetime import date
from typing import List


class DashboardSummary(BaseModel):
    total_income: float
    total_expense: float
    cash_flow: float
    pending_invoices: int
    paid_invoices: int


class MonthlySpending(BaseModel):
    month: int
    amount: float


class CategoryBreakdown(BaseModel):
    category: str
    amount: float
    percentage: float


class VendorSpending(BaseModel):
    vendor: str
    amount: float


class CashFlowSummary(BaseModel):
    income: float
    expense: float
    cash_flow: float


class BudgetUsage(BaseModel):
    category: str
    limit: float
    spent: float
    remaining: float
    usage_percent: float


class RecentTransaction(BaseModel):
    date: date
    description: str
    merchant: str | None = None
    category: str
    debit: float
    credit: float
    balance: float


class AnalyticsDashboardResponse(BaseModel):
    summary: DashboardSummary
    monthly_spending: List[MonthlySpending]
    category_breakdown: List[CategoryBreakdown]
    vendor_spending: List[VendorSpending]
    cash_flow: CashFlowSummary
    budget_usage: List[BudgetUsage]
    recent_transactions: List[RecentTransaction]