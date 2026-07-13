// ============================================================================
// FinanceFlow AI — shared type contracts.
// These mirror the DB tables / API design in the project spec so the backend
// teammate can implement matching Pydantic schemas without renegotiating shapes.
// ============================================================================

export type ID = string

export type ExpenseCategory =
  | 'Food'
  | 'Travel'
  | 'Shopping'
  | 'Healthcare'
  | 'Entertainment'
  | 'Utilities'
  | 'Salary'
  | 'Education'
  | 'Investment'
  | 'Insurance'
  | 'Bills'
  | 'Rent'
  | 'Miscellaneous'

export const EXPENSE_CATEGORIES: ExpenseCategory[] = [
  'Food', 'Travel', 'Shopping', 'Healthcare', 'Entertainment', 'Utilities',
  'Salary', 'Education', 'Investment', 'Insurance', 'Bills', 'Rent', 'Miscellaneous',
]

export type PaymentStatus = 'paid' | 'pending' | 'overdue' | 'draft'
export type ProcessingStatus = 'queued' | 'processing' | 'complete' | 'failed'

// ---- Auth -------------------------------------------------------------

export interface User {
  id: ID
  name: string
  email: string
  avatarUrl?: string
  plan: 'free' | 'pro' | 'team'
  createdAt: string
}

export interface AuthTokens {
  accessToken: string
  refreshToken?: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface RegisterPayload {
  name: string
  email: string
  password: string
}

// ---- Invoices -----------------------------------------------------------

export interface InvoiceLineItem {
  id: ID
  description: string
  quantity: number
  unitPrice: number
  total: number
}

export interface Invoice {
  id: ID
  vendorName: string
  vendorId?: ID
  invoiceNumber: string
  invoiceDate: string
  dueDate: string
  currency: string
  tax: number
  total: number
  status: PaymentStatus
  category: ExpenseCategory
  items: InvoiceLineItem[]
  fileName: string
  fileType: 'pdf' | 'png' | 'jpeg'
  processingStatus: ProcessingStatus
  isDuplicateOf?: ID
  createdAt: string
}

// ---- Receipts -----------------------------------------------------------

export interface Receipt {
  id: ID
  merchant: string
  date: string
  amount: number
  tax: number
  category: ExpenseCategory
  paymentMethod: string
  fileName: string
  processingStatus: ProcessingStatus
  createdAt: string
}

// ---- Bank statements / transactions --------------------------------------

export interface Transaction {
  id: ID
  statementId: ID
  date: string
  merchant: string
  amount: number
  direction: 'debit' | 'credit'
  balanceAfter: number
  category: ExpenseCategory
  notes?: string
}

export interface BankStatement {
  id: ID
  fileName: string
  fileType: 'pdf' | 'csv' | 'xlsx'
  bankName: string
  periodStart: string
  periodEnd: string
  transactionCount: number
  processingStatus: ProcessingStatus
  createdAt: string
}

// ---- Vendors --------------------------------------------------------------

export interface Vendor {
  id: ID
  name: string
  totalSpend: number
  invoiceCount: number
  averageInvoice: number
  lastInvoiceDate: string
  avgPaymentDelayDays: number
  possibleDuplicateOf?: ID
}

// ---- Budgets ----------------------------------------------------------

export interface Budget {
  id: ID
  category: ExpenseCategory
  limit: number
  spent: number
  period: 'monthly' | 'weekly'
}

// ---- Dashboard / analytics ------------------------------------------------

export interface DashboardStats {
  totalExpenses: number
  totalIncome: number
  pendingInvoices: number
  paidInvoices: number
  monthlySavings: number
  budgetProgressPct: number
  topVendor: string
  largestExpense: number
  deltaVsLastMonthPct: number
}

export interface TrendPoint {
  label: string
  income: number
  expense: number
}

export interface CategorySlice {
  category: ExpenseCategory
  amount: number
}

export interface VendorSpendPoint {
  vendor: string
  amount: number
}

export interface MonthlyComparisonPoint {
  month: string
  thisYear: number
  lastYear: number
}

export interface CashFlowPoint {
  label: string
  netFlow: number
}

export interface BudgetVsActualPoint {
  category: ExpenseCategory
  budget: number
  actual: number
}

// ---- AI assistant -----------------------------------------------------

export interface ChatMessage {
  id: ID
  role: 'user' | 'assistant'
  content: string
  createdAt: string
  attachments?: { label: string; type: 'chart' | 'table' | 'report' }[]
}

export interface ChatThread {
  id: ID
  title: string
  updatedAt: string
  messages: ChatMessage[]
}

// ---- AI insights --------------------------------------------------------

export type InsightSeverity = 'info' | 'positive' | 'warning' | 'critical'

export interface AIInsight {
  id: ID
  title: string
  description: string
  severity: InsightSeverity
  category: 'summary' | 'budget' | 'subscription' | 'anomaly' | 'duplicate' | 'cashflow'
  createdAt: string
}

// ---- Reports ------------------------------------------------------------

export interface Report {
  id: ID
  title: string
  periodStart: string
  periodEnd: string
  generatedAt: string
  fileSizeKb: number
  status: 'ready' | 'generating' | 'failed'
}

// ---- Notifications --------------------------------------------------------

export interface AppNotification {
  id: ID
  title: string
  body: string
  read: boolean
  createdAt: string
  severity: InsightSeverity
}

// ---- Generic API envelope ---------------------------------------------

export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
}

export interface ApiError {
  message: string
  code?: string
  fieldErrors?: Record<string, string>
}
