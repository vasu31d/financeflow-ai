import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import { mockReceipts } from './mockData'
import type { ExpenseCategory, Receipt } from '@/types'

let localReceipts = [...mockReceipts]

// Shape returned by the FastAPI backend's ReceiptResponse schema (schemas/schemas.py).
interface BackendReceipt {
  id: string
  merchant_name: string
  date: string
  amount: number
  category: string
  payment_method: string
  tax_amount: number
  file_path: string
  created_at: string
}

function mapReceipt(r: BackendReceipt): Receipt {
  return {
    id: r.id,
    merchant: r.merchant_name,
    date: r.date,
    amount: r.amount,
    tax: r.tax_amount,
    category: r.category as ExpenseCategory,
    paymentMethod: r.payment_method,
    fileName: r.file_path.split(/[\\/]/).pop() ?? r.file_path,
    processingStatus: 'complete',
    createdAt: r.created_at,
  }
}

export async function getReceipts(): Promise<Receipt[]> {
  if (USE_MOCK) return delay(localReceipts, MOCK_DELAY_MS)
  // Real backend: GET /receipts
  const { data } = await apiClient.get<BackendReceipt[]>('/receipts')
  return data.map(mapReceipt)
}

export async function uploadReceipt(file: File): Promise<Receipt> {
  if (USE_MOCK) {
    const newReceipt: Receipt = {
      id: `rcp_${Date.now()}`,
      merchant: 'Processing…',
      date: new Date().toISOString(),
      amount: 0,
      tax: 0,
      category: 'Miscellaneous',
      paymentMethod: 'Unknown',
      fileName: file.name,
      processingStatus: 'processing',
      createdAt: new Date().toISOString(),
    }
    localReceipts = [newReceipt, ...localReceipts]
    return delay(newReceipt, MOCK_DELAY_MS)
  }
  // Real backend: POST /receipts/upload (multipart/form-data)
  const form = new FormData()
  form.append('file', file)
  const { data } = await apiClient.post<BackendReceipt>('/receipts/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return mapReceipt(data)
}

export async function deleteReceipt(id: string): Promise<void> {
  if (USE_MOCK) {
    localReceipts = localReceipts.filter((r) => r.id !== id)
    return delay(undefined, MOCK_DELAY_MS)
  }
  await apiClient.delete(`/receipts/${id}`)
}
