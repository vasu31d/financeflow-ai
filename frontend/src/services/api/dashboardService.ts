import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import {
  mockDashboardStats, mockTrend, mockCategorySlices, mockVendorSpend,
  mockMonthlyComparison, mockCashFlow, mockBudgetVsActual,
} from './mockData'
import type {
  DashboardStats, TrendPoint, CategorySlice, VendorSpendPoint,
  MonthlyComparisonPoint, CashFlowPoint, BudgetVsActualPoint, ExpenseCategory,
} from '@/types'

export interface DashboardResponse {
  stats: DashboardStats
  trend: TrendPoint[]
  categorySlices: CategorySlice[]
  vendorSpend: VendorSpendPoint[]
  monthlyComparison: MonthlyComparisonPoint[]
  cashFlow: CashFlowPoint[]
  budgetVsActual: BudgetVsActualPoint[]
}

// Shape of the FastAPI backend's GET /analytics/dashboard response
// (api/analytics.py assembles this from several AnalyticsService methods).
export interface BackendAnalyticsDashboard {
  summary: {
    total_income: number
    total_expense: number
    cash_flow: number
    pending_invoices: number
    paid_invoices: number
  }
  monthly_spending: { month: number; amount: number }[]
  category_breakdown: { category: string; amount: number; percentage: number }[]
  vendor_spending: { vendor: string; amount: number }[]
  cash_flow: { income: number; expense: number; cash_flow: number }
  budget_usage: { category: string; limit: number; spent: number; remaining: number; usage_percent: number }[]
  recent_transactions: { date: string; description: string; merchant: string | null; category: string; debit: number; credit: number; balance: number }[]
}

const MONTH_LABELS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

export function mapDashboard(d: BackendAnalyticsDashboard): DashboardResponse {
  const avgBudgetUsage = d.budget_usage.length
    ? d.budget_usage.reduce((sum, b) => sum + b.usage_percent, 0) / d.budget_usage.length
    : 0
  const topVendor = [...d.vendor_spending].sort((a, b) => b.amount - a.amount)[0]?.vendor ?? '—'
  const largestExpense = d.recent_transactions.reduce((max, t) => Math.max(max, t.debit), 0)

  const stats: DashboardStats = {
    totalExpenses: d.summary.total_expense,
    totalIncome: d.summary.total_income,
    pendingInvoices: d.summary.pending_invoices,
    paidInvoices: d.summary.paid_invoices,
    monthlySavings: d.summary.cash_flow,
    budgetProgressPct: avgBudgetUsage,
    topVendor,
    largestExpense,
    // The backend doesn't currently compute a month-over-month delta.
    deltaVsLastMonthPct: 0,
  }

  // The backend only reports expense totals per month (no income breakdown
  // per month yet), so `income` is left at 0 on each trend point.
  const trend: TrendPoint[] = d.monthly_spending.map((m) => ({
    label: MONTH_LABELS[(m.month - 1 + 12) % 12] ?? String(m.month),
    income: 0,
    expense: m.amount,
  }))

  const categorySlices: CategorySlice[] = d.category_breakdown.map((c) => ({
    category: c.category as ExpenseCategory,
    amount: c.amount,
  }))

  const vendorSpend: VendorSpendPoint[] = d.vendor_spending

  // No year-over-year data is available from the backend yet, so lastYear is 0.
  const monthlyComparison: MonthlyComparisonPoint[] = d.monthly_spending.map((m) => ({
    month: MONTH_LABELS[(m.month - 1 + 12) % 12] ?? String(m.month),
    thisYear: m.amount,
    lastYear: 0,
  }))

  // The backend's /analytics/cashflow is a single aggregate, not a time
  // series, so we surface it as one point.
  const cashFlow: CashFlowPoint[] = [{ label: 'Current', netFlow: d.cash_flow.cash_flow }]

  const budgetVsActual: BudgetVsActualPoint[] = d.budget_usage.map((b) => ({
    category: b.category as ExpenseCategory,
    budget: b.limit,
    actual: b.spent,
  }))

  return { stats, trend, categorySlices, vendorSpend, monthlyComparison, cashFlow, budgetVsActual }
}

export async function getDashboard(): Promise<DashboardResponse> {
  if (USE_MOCK) {
    return delay(
      {
        stats: mockDashboardStats,
        trend: mockTrend,
        categorySlices: mockCategorySlices,
        vendorSpend: mockVendorSpend,
        monthlyComparison: mockMonthlyComparison,
        cashFlow: mockCashFlow,
        budgetVsActual: mockBudgetVsActual,
      },
      MOCK_DELAY_MS
    )
  }
  // Real backend: GET /analytics/dashboard
  const { data } = await apiClient.get<BackendAnalyticsDashboard>('/analytics/dashboard')
  return mapDashboard(data)
}
