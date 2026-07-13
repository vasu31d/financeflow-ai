import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import {
  mockBudgets, mockTrend, mockCategorySlices, mockMonthlyComparison,
  mockCashFlow, mockBudgetVsActual, mockInvoices, mockReceipts,
} from './mockData'
import type {
  Budget, TrendPoint, CategorySlice, MonthlyComparisonPoint,
  CashFlowPoint, BudgetVsActualPoint, ExpenseCategory,
} from '@/types'
import { mapDashboard, type BackendAnalyticsDashboard } from './dashboardService'

export async function getBudgets(): Promise<Budget[]> {
  if (USE_MOCK) return delay(mockBudgets, MOCK_DELAY_MS)
  // Real backend: GET /analytics/budget-usage (BudgetUsage[] — the backend has
  // no separate budget CRUD, budgets are derived from category spend limits).
  const { data } = await apiClient.get<
    { category: string; limit: number; spent: number; remaining: number; usage_percent: number }[]
  >('/analytics/budget-usage')
  return data.map((b, i) => ({
    id: `budget_${i}_${b.category}`,
    category: b.category as ExpenseCategory,
    limit: b.limit,
    spent: b.spent,
    period: 'monthly',
  }))
}

export interface AnalyticsResponse {
  trend: TrendPoint[]
  categorySlices: CategorySlice[]
  monthlyComparison: MonthlyComparisonPoint[]
  cashFlow: CashFlowPoint[]
  budgetVsActual: BudgetVsActualPoint[]
}

export async function getAnalytics(): Promise<AnalyticsResponse> {
  if (USE_MOCK) {
    return delay(
      {
        trend: mockTrend,
        categorySlices: mockCategorySlices,
        monthlyComparison: mockMonthlyComparison,
        cashFlow: mockCashFlow,
        budgetVsActual: mockBudgetVsActual,
      },
      MOCK_DELAY_MS
    )
  }
  // Real backend: GET /analytics/dashboard (reused — it already contains
  // everything this view needs, so we avoid a second round trip).
  const { data } = await apiClient.get<BackendAnalyticsDashboard>('/analytics/dashboard')
  const mapped = mapDashboard(data)
  return {
    trend: mapped.trend,
    categorySlices: mapped.categorySlices,
    monthlyComparison: mapped.monthlyComparison,
    cashFlow: mapped.cashFlow,
    budgetVsActual: mapped.budgetVsActual,
  }
}

export async function getExpenses() {
  if (USE_MOCK) {
    return delay([...mockInvoices, ...mockReceipts], MOCK_DELAY_MS)
  }
  // The backend has no combined "/expenses" endpoint — invoices and receipts
  // are separate resources. Fetch both and merge, matching the mock shape.
  const [invoicesRes, receiptsRes] = await Promise.all([
    apiClient.get('/invoices'),
    apiClient.get('/receipts'),
  ])
  return [...invoicesRes.data, ...receiptsRes.data]
}
