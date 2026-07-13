import { useQuery } from '@tanstack/react-query'
import {
  Wallet, TrendingUp, Clock, CheckCircle2, PiggyBank, Target, Building2, ArrowUpRight,
} from 'lucide-react'
import { dashboardService, insightsService } from '@/services/api'
import { PageHeader } from '@/components/shared/PageHeader'
import { StatCard } from '@/components/shared/StatCard'
import { Card, Skeleton } from '@/components/ui/Card'
import { SeverityBadge } from '@/components/ui/Badge'
import { ExpenseTrendChart } from '@/components/charts/ExpenseTrendChart'
import { CategoryPieChart } from '@/components/charts/CategoryPieChart'
import { VendorSpendingChart } from '@/components/charts/VendorSpendingChart'
import { MonthlyComparisonChart } from '@/components/charts/MonthlyComparisonChart'
import { CashFlowChart } from '@/components/charts/CashFlowChart'
import { BudgetVsActualChart } from '@/components/charts/BudgetVsActualChart'
import { formatCurrency } from '@/lib/utils'
import { useAuth } from '@/context/AuthContext'
import type { ReactNode } from 'react'

function ChartCard({ title, subtitle, children }: { title: string; subtitle?: string; children: ReactNode }) {
  return (
    <Card>
      <div className="mb-3">
        <h3 className="font-display font-semibold text-mist-100 text-sm">{title}</h3>
        {subtitle && <p className="text-xs text-mist-400 mt-0.5">{subtitle}</p>}
      </div>
      {children}
    </Card>
  )
}

export function DashboardPage() {
  const { user } = useAuth()
  const { data, isLoading } = useQuery({ queryKey: ['dashboard'], queryFn: dashboardService.getDashboard })
  const { data: insights = [] } = useQuery({ queryKey: ['insights'], queryFn: insightsService.getInsights })

  if (isLoading || !data) {
    return (
      <div>
        <PageHeader title="Dashboard" description="Loading your latest numbers…" />
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          {Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-28 rounded-[var(--radius-card)]" />)}
        </div>
      </div>
    )
  }

  const { stats, trend, categorySlices, vendorSpend, monthlyComparison, cashFlow, budgetVsActual } = data
  const topVendorAmount = vendorSpend[0]?.amount ?? 0

  return (
    <div>
      <PageHeader
        title={`Welcome back, ${user?.name?.split(' ')[0] || 'there'}`}
        description="Here's how your finances are flowing this month."
      />

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard label="Total Expenses" value={stats.totalExpenses} format={formatCurrency} icon={<Wallet size={16} />} iconClass="bg-ember-500/12 text-ember-400" deltaPct={stats.deltaVsLastMonthPct} deltaIsGoodWhenPositive={false} />
        <StatCard label="Total Income" value={stats.totalIncome} format={formatCurrency} icon={<TrendingUp size={16} />} iconClass="bg-flow-500/12 text-flow-300" />
        <StatCard label="Pending Invoices" value={stats.pendingInvoices} icon={<Clock size={16} />} iconClass="bg-amber-400/12 text-amber-400" />
        <StatCard label="Paid Invoices" value={stats.paidInvoices} icon={<CheckCircle2 size={16} />} iconClass="bg-flow-500/12 text-flow-300" />
        <StatCard label="Monthly Savings" value={stats.monthlySavings} format={formatCurrency} icon={<PiggyBank size={16} />} iconClass="bg-signal-500/12 text-signal-300" />
        <StatCard label="Budget Progress" value={stats.budgetProgressPct} suffix="%" icon={<Target size={16} />} iconClass="bg-signal-500/12 text-signal-300" />
        <StatCard label="Top Vendor Spend" value={topVendorAmount} format={formatCurrency} icon={<Building2 size={16} />} iconClass="bg-white/[0.06] text-mist-300" />
        <StatCard label="Largest Expense" value={stats.largestExpense} format={formatCurrency} icon={<ArrowUpRight size={16} />} iconClass="bg-ember-500/12 text-ember-400" />
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 grid gap-4">
          <ChartCard title="Expense trend" subtitle="Income vs expense, last 6 months">
            <ExpenseTrendChart data={trend} />
          </ChartCard>
          <div className="grid sm:grid-cols-2 gap-4">
            <ChartCard title="Spending by category">
              <CategoryPieChart data={categorySlices} />
            </ChartCard>
            <ChartCard title="Budget vs actual">
              <BudgetVsActualChart data={budgetVsActual} />
            </ChartCard>
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <ChartCard title="Monthly comparison" subtitle="This year vs last year">
              <MonthlyComparisonChart data={monthlyComparison} />
            </ChartCard>
            <ChartCard title="Cash flow" subtitle="Net flow by week">
              <CashFlowChart data={cashFlow} />
            </ChartCard>
          </div>
          <ChartCard title="Top vendor spending">
            <VendorSpendingChart data={vendorSpend} />
          </ChartCard>
        </div>

        <div className="grid gap-4 content-start">
          <Card>
            <h3 className="font-display font-semibold text-mist-100 text-sm mb-1">AI insights</h3>
            <p className="text-xs text-mist-400 mb-4">Generated from your recent activity</p>
            <div className="space-y-3">
              {insights.slice(0, 5).map((insight) => (
                <div key={insight.id} className="pb-3 border-b border-white/[0.06] last:border-0 last:pb-0">
                  <div className="flex items-start justify-between gap-2 mb-1">
                    <span className="text-sm font-medium text-mist-100">{insight.title}</span>
                    <SeverityBadge severity={insight.severity} />
                  </div>
                  <p className="text-xs text-mist-400">{insight.description}</p>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}
