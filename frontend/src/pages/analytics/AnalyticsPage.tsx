import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { analyticsService, vendorService } from '@/services/api'
import { PageHeader } from '@/components/shared/PageHeader'
import { Tabs } from '@/components/ui/Tabs'
import { Card, Skeleton, Progress } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { ExpenseTrendChart } from '@/components/charts/ExpenseTrendChart'
import { CategoryPieChart } from '@/components/charts/CategoryPieChart'
import { MonthlyComparisonChart } from '@/components/charts/MonthlyComparisonChart'
import { CashFlowChart } from '@/components/charts/CashFlowChart'
import { BudgetVsActualChart } from '@/components/charts/BudgetVsActualChart'
import { formatCurrency, formatDate } from '@/lib/utils'
import { AlertTriangle } from 'lucide-react'

type Tab = 'overview' | 'vendors' | 'budgets'

export function AnalyticsPage() {
  const [tab, setTab] = useState<Tab>('overview')
  const { data: analytics, isLoading } = useQuery({ queryKey: ['analytics'], queryFn: analyticsService.getAnalytics })
  const { data: vendors = [], isLoading: vendorsLoading } = useQuery({ queryKey: ['vendors'], queryFn: vendorService.getVendors })
  const { data: budgets = [], isLoading: budgetsLoading } = useQuery({ queryKey: ['budgets'], queryFn: analyticsService.getBudgets })

  return (
    <div>
      <PageHeader
        title="Analytics"
        description="Trends, vendor intelligence, and budget health in one place."
        actions={
          <Tabs
            tabs={[
              { value: 'overview', label: 'Overview' },
              { value: 'vendors', label: 'Vendors' },
              { value: 'budgets', label: 'Budgets' },
            ]}
            active={tab}
            onChange={setTab}
          />
        }
      />

      {tab === 'overview' && (
        isLoading || !analytics ? (
          <div className="grid gap-4">{Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-64 rounded-[var(--radius-card)]" />)}</div>
        ) : (
          <div className="grid gap-4">
            <Card>
              <h3 className="font-display font-semibold text-mist-100 text-sm mb-3">Expense trend</h3>
              <ExpenseTrendChart data={analytics.trend} />
            </Card>
            <div className="grid lg:grid-cols-2 gap-4">
              <Card>
                <h3 className="font-display font-semibold text-mist-100 text-sm mb-3">Spending by category</h3>
                <CategoryPieChart data={analytics.categorySlices} />
              </Card>
              <Card>
                <h3 className="font-display font-semibold text-mist-100 text-sm mb-3">Monthly comparison</h3>
                <MonthlyComparisonChart data={analytics.monthlyComparison} />
              </Card>
            </div>
            <div className="grid lg:grid-cols-2 gap-4">
              <Card>
                <h3 className="font-display font-semibold text-mist-100 text-sm mb-3">Cash flow</h3>
                <CashFlowChart data={analytics.cashFlow} />
              </Card>
              <Card>
                <h3 className="font-display font-semibold text-mist-100 text-sm mb-3">Budget vs actual</h3>
                <BudgetVsActualChart data={analytics.budgetVsActual} />
              </Card>
            </div>
          </div>
        )
      )}

      {tab === 'vendors' && (
        vendorsLoading ? (
          <div className="space-y-2">{Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-14 rounded-xl" />)}</div>
        ) : (
          <Card className="p-0 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-xs text-mist-400 uppercase tracking-wide border-b border-white/[0.06]">
                    <th className="px-4 py-3 font-medium">Vendor</th>
                    <th className="px-4 py-3 font-medium text-right">Total spend</th>
                    <th className="px-4 py-3 font-medium text-right">Invoices</th>
                    <th className="px-4 py-3 font-medium text-right">Avg invoice</th>
                    <th className="px-4 py-3 font-medium">Last invoice</th>
                    <th className="px-4 py-3 font-medium text-right">Avg delay</th>
                  </tr>
                </thead>
                <tbody>
                  {vendors.map((v) => (
                    <tr key={v.id} className="border-b border-white/[0.04] last:border-0 hover:bg-white/[0.03]">
                      <td className="px-4 py-3 font-medium text-mist-100">
                        <div className="flex items-center gap-2">
                          {v.name}
                          {v.possibleDuplicateOf && (
                            <Badge className="bg-ember-500/15 text-ember-400 border border-ember-500/25">
                              <AlertTriangle size={10} /> Possible duplicate
                            </Badge>
                          )}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right font-figures text-mist-100">{formatCurrency(v.totalSpend)}</td>
                      <td className="px-4 py-3 text-right font-figures text-mist-400">{v.invoiceCount}</td>
                      <td className="px-4 py-3 text-right font-figures text-mist-400">{formatCurrency(v.averageInvoice)}</td>
                      <td className="px-4 py-3 text-mist-400">{formatDate(v.lastInvoiceDate)}</td>
                      <td className="px-4 py-3 text-right font-figures text-mist-400">{v.avgPaymentDelayDays}d</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )
      )}

      {tab === 'budgets' && (
        budgetsLoading ? (
          <div className="grid sm:grid-cols-2 gap-4">{Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-24 rounded-[var(--radius-card)]" />)}</div>
        ) : (
          <div className="grid sm:grid-cols-2 gap-4">
            {budgets.map((b) => {
              const pct = (b.spent / b.limit) * 100
              const isOver = pct > 100
              return (
                <Card key={b.id}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-mist-100">{b.category}</span>
                    <span className={`text-xs font-medium ${isOver ? 'text-ember-400' : 'text-mist-400'}`}>{Math.round(pct)}%</span>
                  </div>
                  <Progress value={pct} colorClass={isOver ? 'bg-ember-500' : pct > 85 ? 'bg-amber-400' : 'bg-flow-400'} />
                  <div className="flex items-center justify-between mt-2.5 text-sm">
                    <span className="font-figures text-mist-100">{formatCurrency(b.spent)}</span>
                    <span className="font-figures text-mist-400">of {formatCurrency(b.limit)}</span>
                  </div>
                </Card>
              )
            })}
          </div>
        )
      )}
    </div>
  )
}
