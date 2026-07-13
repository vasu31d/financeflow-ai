import type {
  Invoice, Receipt, BankStatement, Transaction, Vendor, Budget, User,
  DashboardStats, TrendPoint, CategorySlice, VendorSpendPoint,
  MonthlyComparisonPoint, CashFlowPoint, BudgetVsActualPoint,
  ChatThread, AIInsight, Report, AppNotification, ExpenseCategory,
} from '@/types'

const CATS: ExpenseCategory[] = [
  'Food', 'Travel', 'Shopping', 'Healthcare', 'Entertainment', 'Utilities',
  'Salary', 'Education', 'Investment', 'Insurance', 'Bills', 'Rent', 'Miscellaneous',
]

function pick<T>(arr: T[], seed: number) {
  return arr[seed % arr.length]
}

function iso(daysAgo: number) {
  const d = new Date()
  d.setDate(d.getDate() - daysAgo)
  return d.toISOString()
}

export const mockUser: User = {
  id: 'u_1',
  name: 'Aditi Rao',
  email: 'aditi@flowlabs.io',
  plan: 'pro',
  createdAt: iso(220),
}

const VENDOR_NAMES = [
  'Amazon Web Services', 'Figma Inc.', 'Notion Labs', 'Uber', 'Starbucks',
  'Adobe', 'Slack Technologies', 'GitHub', 'WeWork', 'Delta Airlines',
  'Linear', 'Vercel', 'OpenAI', 'Google Cloud', 'Zoom',
]

export const mockVendors: Vendor[] = VENDOR_NAMES.map((name, i) => {
  const invoiceCount = 3 + (i % 9)
  const avg = 120 + i * 87.5
  return {
    id: `v_${i + 1}`,
    name,
    totalSpend: Math.round(avg * invoiceCount),
    invoiceCount,
    averageInvoice: Math.round(avg),
    lastInvoiceDate: iso(i * 3 + 1),
    avgPaymentDelayDays: i % 5,
    possibleDuplicateOf: i === 12 ? 'v_9' : undefined,
  }
})

const INVOICE_STATUSES: Invoice['status'][] = ['paid', 'pending', 'overdue', 'paid', 'paid', 'pending']

export const mockInvoices: Invoice[] = Array.from({ length: 24 }).map((_, i) => {
  const vendor = pick(mockVendors, i)
  const total = Math.round((150 + i * 63.2) * 100) / 100
  const tax = Math.round(total * 0.08 * 100) / 100
  return {
    id: `inv_${i + 1}`,
    vendorName: vendor.name,
    vendorId: vendor.id,
    invoiceNumber: `INV-${2026000 + i}`,
    invoiceDate: iso(i * 4 + 2),
    dueDate: iso(i * 4 - 20),
    currency: 'USD',
    tax,
    total,
    status: pick(INVOICE_STATUSES, i),
    category: pick(CATS, i + 2),
    items: [
      { id: `li_${i}_1`, description: 'Subscription / service fee', quantity: 1, unitPrice: total - tax, total: total - tax },
    ],
    fileName: `${vendor.name.replace(/\s+/g, '_')}_invoice_${i + 1}.pdf`,
    fileType: 'pdf',
    processingStatus: i === 0 ? 'processing' : 'complete',
    isDuplicateOf: i === 18 ? 'inv_17' : undefined,
    createdAt: iso(i * 4 + 2),
  }
})

const MERCHANTS = ['Blue Bottle Coffee', 'Trader Joe\'s', 'Shell Gas', 'CVS Pharmacy', 'Target', 'Whole Foods', 'Chipotle', 'AMC Theatres']

export const mockReceipts: Receipt[] = Array.from({ length: 16 }).map((_, i) => ({
  id: `rcp_${i + 1}`,
  merchant: pick(MERCHANTS, i),
  date: iso(i * 2 + 1),
  amount: Math.round((8 + i * 4.35) * 100) / 100,
  tax: Math.round((8 + i * 4.35) * 0.07 * 100) / 100,
  category: pick(CATS, i),
  paymentMethod: i % 2 === 0 ? 'Card •• 4821' : 'Card •• 1190',
  fileName: `receipt_${i + 1}.jpg`,
  processingStatus: i === 1 ? 'processing' : 'complete',
  createdAt: iso(i * 2 + 1),
}))

export const mockStatements: BankStatement[] = [
  { id: 'stm_1', fileName: 'chase_june_2026.pdf', fileType: 'pdf', bankName: 'Chase', periodStart: '2026-06-01', periodEnd: '2026-06-30', transactionCount: 42, processingStatus: 'complete', createdAt: iso(10) },
  { id: 'stm_2', fileName: 'hdfc_may_2026.csv', fileType: 'csv', bankName: 'HDFC Bank', periodStart: '2026-05-01', periodEnd: '2026-05-31', transactionCount: 37, processingStatus: 'complete', createdAt: iso(38) },
  { id: 'stm_3', fileName: 'chase_july_2026.pdf', fileType: 'pdf', bankName: 'Chase', periodStart: '2026-07-01', periodEnd: '2026-07-08', transactionCount: 12, processingStatus: 'processing', createdAt: iso(1) },
]

export const mockTransactions: Transaction[] = Array.from({ length: 40 }).map((_, i) => {
  const isCredit = i % 11 === 0
  const amount = isCredit ? 2400 + (i % 3) * 300 : Math.round((6 + i * 5.4) * 100) / 100
  return {
    id: `txn_${i + 1}`,
    statementId: pick(mockStatements, i).id,
    date: iso(i + 1),
    merchant: isCredit ? 'Payroll Deposit' : pick([...MERCHANTS, ...VENDOR_NAMES], i),
    amount,
    direction: isCredit ? 'credit' : 'debit',
    balanceAfter: Math.round((8200 - i * 34.5 + (isCredit ? amount : 0)) * 100) / 100,
    category: isCredit ? 'Salary' : pick(CATS, i),
    notes: undefined,
  }
})

export const mockBudgets: Budget[] = [
  { id: 'b_1', category: 'Food', limit: 600, spent: 512, period: 'monthly' },
  { id: 'b_2', category: 'Travel', limit: 400, spent: 465, period: 'monthly' },
  { id: 'b_3', category: 'Shopping', limit: 500, spent: 310, period: 'monthly' },
  { id: 'b_4', category: 'Utilities', limit: 250, spent: 238, period: 'monthly' },
  { id: 'b_5', category: 'Entertainment', limit: 200, spent: 96, period: 'monthly' },
  { id: 'b_6', category: 'Bills', limit: 350, spent: 350, period: 'monthly' },
]

export const mockDashboardStats: DashboardStats = {
  totalExpenses: 8420.55,
  totalIncome: 14200.0,
  pendingInvoices: 6,
  paidInvoices: 18,
  monthlySavings: 5779.45,
  budgetProgressPct: 68,
  topVendor: 'Amazon Web Services',
  largestExpense: 2340.0,
  deltaVsLastMonthPct: -6.4,
}

export const mockTrend: TrendPoint[] = ['Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'].map((m, i) => ({
  label: m,
  income: 12800 + i * 260,
  expense: 7200 + (i % 3) * 540 + i * 90,
}))

export const mockCategorySlices: CategorySlice[] = CATS.slice(0, 8).map((c, i) => ({
  category: c,
  amount: 180 + i * 240 + (i % 2) * 120,
}))

export const mockVendorSpend: VendorSpendPoint[] = mockVendors
  .slice(0, 7)
  .map((v) => ({ vendor: v.name, amount: v.totalSpend }))
  .sort((a, b) => b.amount - a.amount)

export const mockMonthlyComparison: MonthlyComparisonPoint[] = ['Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'].map((m, i) => ({
  month: m,
  thisYear: 7200 + i * 300,
  lastYear: 6600 + i * 260,
}))

export const mockCashFlow: CashFlowPoint[] = ['Week 1', 'Week 2', 'Week 3', 'Week 4'].map((w, i) => ({
  label: w,
  netFlow: [1240, -320, 890, 2010][i],
}))

export const mockBudgetVsActual: BudgetVsActualPoint[] = mockBudgets.map((b) => ({
  category: b.category,
  budget: b.limit,
  actual: b.spent,
}))

export const mockInsights: AIInsight[] = [
  { id: 'ins_1', title: 'Spending down 6.4% this month', description: 'Your total expenses dropped compared to June, mainly from lower travel costs.', severity: 'positive', category: 'summary', createdAt: iso(1) },
  { id: 'ins_2', title: 'Travel budget exceeded', description: 'You\'ve spent $465 against a $400 travel budget — 16% over.', severity: 'warning', category: 'budget', createdAt: iso(2) },
  { id: 'ins_3', title: 'Possible duplicate subscription', description: 'GitHub and a near-identical charge from "GitHub Inc" both billed on the 4th.', severity: 'critical', category: 'duplicate', createdAt: iso(3) },
  { id: 'ins_4', title: '3 recurring subscriptions detected', description: 'Notion Labs, Vercel, and Zoom charge on a monthly cycle totalling $87/mo.', severity: 'info', category: 'subscription', createdAt: iso(4) },
  { id: 'ins_5', title: 'Unusual spend at Whole Foods', description: 'This transaction is 3.2x your typical grocery spend for a single visit.', severity: 'warning', category: 'anomaly', createdAt: iso(5) },
  { id: 'ins_6', title: 'Cash flow stayed positive all month', description: 'Every week closed with net-positive flow, the first time in 3 months.', severity: 'positive', category: 'cashflow', createdAt: iso(6) },
]

export const mockReports: Report[] = [
  { id: 'rep_1', title: 'June 2026 Financial Summary', periodStart: '2026-06-01', periodEnd: '2026-06-30', generatedAt: iso(9), fileSizeKb: 842, status: 'ready' },
  { id: 'rep_2', title: 'Q2 2026 Vendor Analysis', periodStart: '2026-04-01', periodEnd: '2026-06-30', generatedAt: iso(9), fileSizeKb: 1310, status: 'ready' },
  { id: 'rep_3', title: 'May 2026 Financial Summary', periodStart: '2026-05-01', periodEnd: '2026-05-31', generatedAt: iso(38), fileSizeKb: 795, status: 'ready' },
  { id: 'rep_4', title: 'July 2026 Financial Summary', periodStart: '2026-07-01', periodEnd: '2026-07-31', generatedAt: iso(0), fileSizeKb: 0, status: 'generating' },
]

export const mockNotifications: AppNotification[] = [
  { id: 'n_1', title: 'Invoice overdue', body: 'INV-2026005 from Delta Airlines is 4 days overdue.', read: false, createdAt: iso(0), severity: 'critical' },
  { id: 'n_2', title: 'Statement processed', body: 'chase_june_2026.pdf finished processing — 42 transactions found.', read: false, createdAt: iso(1), severity: 'info' },
  { id: 'n_3', title: 'Budget alert', body: 'Travel budget is now 116% spent for July.', read: true, createdAt: iso(2), severity: 'warning' },
  { id: 'n_4', title: 'Monthly report ready', body: 'Your June 2026 financial summary has been generated.', read: true, createdAt: iso(9), severity: 'positive' },
]

export const mockChatThreads: ChatThread[] = [
  {
    id: 'chat_1',
    title: 'This month\'s spending',
    updatedAt: iso(0),
    messages: [
      { id: 'm1', role: 'user', content: 'How much did I spend this month?', createdAt: iso(0) },
      { id: 'm2', role: 'assistant', content: 'You\'ve spent $8,420.55 in July so far, about 6.4% less than June. Your biggest category is Bills at $1,340, followed by Rent and Food.', createdAt: iso(0), attachments: [{ label: 'Category breakdown', type: 'chart' }] },
      { id: 'm3', role: 'user', content: 'Which vendor costs me the most?', createdAt: iso(0) },
      { id: 'm4', role: 'assistant', content: 'Amazon Web Services is your top vendor this quarter at $1,662 across 8 invoices, followed by WeWork and Delta Airlines.', createdAt: iso(0), attachments: [{ label: 'Vendor spend', type: 'chart' }] },
    ],
  },
]

// Pull-to-fit helper: build a User-friendly duplicate pairing for the invoices page.
export const duplicateInvoicePairs: [string, string][] = [['inv_18', 'inv_19']]
