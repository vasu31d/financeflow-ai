import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import { mockStatements, mockTransactions } from './mockData'
import type { BankStatement, ExpenseCategory, Transaction } from '@/types'

let localStatements = [...mockStatements]

// Shapes returned by the FastAPI backend (schemas/schemas.py).
interface BackendStatement {
  id: string
  bank_name: string
  statement_period_start?: string | null
  statement_period_end?: string | null
  file_path: string
  total_transactions: number
  total_debit: number
  total_credit: number
  created_at: string
}
interface BackendTransaction {
  id: string
  bank_statement_id?: string | null
  transaction_date: string
  description: string
  debit: number
  credit: number
  balance: number
  merchant_name?: string | null
  category: string
  created_at: string
}

function fileTypeFromPath(path: string): BankStatement['fileType'] {
  const ext = path.split('.').pop()?.toLowerCase()
  if (ext === 'csv') return 'csv'
  if (ext === 'xlsx') return 'xlsx'
  return 'pdf'
}

function mapStatement(s: BackendStatement): BankStatement {
  return {
    id: s.id,
    fileName: s.file_path.split(/[\\/]/).pop() ?? s.file_path,
    fileType: fileTypeFromPath(s.file_path),
    bankName: s.bank_name,
    periodStart: s.statement_period_start ?? s.created_at,
    periodEnd: s.statement_period_end ?? s.created_at,
    transactionCount: s.total_transactions,
    processingStatus: 'complete',
    createdAt: s.created_at,
  }
}

function mapTransaction(t: BackendTransaction): Transaction {
  const isDebit = t.debit > 0
  return {
    id: t.id,
    statementId: t.bank_statement_id ?? '',
    date: t.transaction_date,
    merchant: t.merchant_name ?? t.description,
    amount: isDebit ? t.debit : t.credit,
    direction: isDebit ? 'debit' : 'credit',
    balanceAfter: t.balance,
    category: t.category as ExpenseCategory,
    notes: t.description,
  }
}

export async function getStatements(): Promise<BankStatement[]> {
  if (USE_MOCK) return delay(localStatements, MOCK_DELAY_MS)
  // Real backend: GET /bank-statements
  const { data } = await apiClient.get<BackendStatement[]>('/bank-statements')
  return data.map(mapStatement)
}

export async function getTransactions(statementId?: string): Promise<Transaction[]> {
  if (USE_MOCK) {
    const all = statementId ? mockTransactions.filter((t) => t.statementId === statementId) : mockTransactions
    return delay(all, MOCK_DELAY_MS)
  }
  // Real backend only exposes transactions scoped to a single statement
  // (GET /bank-statements/{id}/transactions) — there's no "all transactions"
  // endpoint, so without a statementId we return an empty list.
  if (!statementId) return []
  const { data } = await apiClient.get<BackendTransaction[]>(`/bank-statements/${statementId}/transactions`)
  return data.map(mapTransaction)
}

export async function uploadStatement(file: File): Promise<BankStatement> {
  if (USE_MOCK) {
    const ext = file.name.split('.').pop()?.toLowerCase()
    const newStatement: BankStatement = {
      id: `stm_${Date.now()}`,
      fileName: file.name,
      fileType: ext === 'csv' ? 'csv' : ext === 'xlsx' ? 'xlsx' : 'pdf',
      bankName: 'Detecting…',
      periodStart: new Date().toISOString(),
      periodEnd: new Date().toISOString(),
      transactionCount: 0,
      processingStatus: 'processing',
      createdAt: new Date().toISOString(),
    }
    localStatements = [newStatement, ...localStatements]
    return delay(newStatement, MOCK_DELAY_MS)
  }
  // Real backend: POST /bank-statements/upload (multipart/form-data)
  const form = new FormData()
  form.append('file', file)
  const { data } = await apiClient.post<{ message: string; statement: BackendStatement }>(
    '/bank-statements/upload',
    form,
    { headers: { 'Content-Type': 'multipart/form-data' } }
  )
  return mapStatement(data.statement)
}

export async function deleteStatement(id: string): Promise<void> {
  if (USE_MOCK) {
    localStatements = localStatements.filter((s) => s.id !== id)
    return delay(undefined, MOCK_DELAY_MS)
  }
  await apiClient.delete(`/bank-statements/${id}`)
}
