import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import { mockInvoices } from './mockData'
import type { Invoice, InvoiceLineItem, PaymentStatus } from '@/types'

let localInvoices = [...mockInvoices]

// Shape returned by the FastAPI backend's InvoiceResponse schema (schemas/schemas.py).
interface BackendInvoiceItem {
  id: string
  description: string
  quantity: number
  unit_price: number
  total_price: number
}
interface BackendInvoice {
  id: string
  vendor_id?: string | null
  vendor?: { id: string; name: string; category?: string | null } | null
  invoice_number: string
  invoice_date: string
  due_date?: string | null
  currency: string
  tax_amount: number
  grand_total: number
  payment_status: string
  file_path: string
  items: BackendInvoiceItem[]
  created_at: string
  updated_at: string
}

function fileNameFromPath(path: string) {
  return path.split(/[\\/]/).pop() ?? path
}

function fileTypeFromName(name: string): Invoice['fileType'] {
  const ext = name.split('.').pop()?.toLowerCase()
  if (ext === 'png') return 'png'
  if (ext === 'jpg' || ext === 'jpeg') return 'jpeg'
  return 'pdf'
}

function mapPaymentStatus(status: string): PaymentStatus {
  if (status === 'paid' || status === 'overdue' || status === 'draft') return status
  return 'pending' // covers backend default "unpaid"
}

function mapInvoice(inv: BackendInvoice): Invoice {
  const fileName = fileNameFromPath(inv.file_path)
  const items: InvoiceLineItem[] = inv.items.map((it) => ({
    id: it.id,
    description: it.description,
    quantity: it.quantity,
    unitPrice: it.unit_price,
    total: it.total_price,
  }))
  return {
    id: inv.id,
    vendorName: inv.vendor?.name ?? 'Unknown vendor',
    vendorId: inv.vendor_id ?? undefined,
    invoiceNumber: inv.invoice_number,
    invoiceDate: inv.invoice_date,
    dueDate: inv.due_date ?? inv.invoice_date,
    currency: inv.currency,
    tax: inv.tax_amount,
    total: inv.grand_total,
    status: mapPaymentStatus(inv.payment_status),
    // The backend doesn't classify invoices into expense categories (only
    // receipts/transactions get AI categorization), so this is a placeholder.
    category: 'Miscellaneous',
    items,
    fileName,
    fileType: fileTypeFromName(fileName),
    processingStatus: 'complete',
    createdAt: inv.created_at,
  }
}

export async function getInvoices(): Promise<Invoice[]> {
  if (USE_MOCK) return delay(localInvoices, MOCK_DELAY_MS)
  // Real backend: GET /invoices
  const { data } = await apiClient.get<BackendInvoice[]>('/invoices')
  return data.map(mapInvoice)
}

export async function uploadInvoice(file: File): Promise<Invoice> {
  if (USE_MOCK) {
    const newInvoice: Invoice = {
      id: `inv_${Date.now()}`,
      vendorName: 'Processing…',
      invoiceNumber: `INV-${Math.floor(Math.random() * 900000 + 100000)}`,
      invoiceDate: new Date().toISOString(),
      dueDate: new Date().toISOString(),
      currency: 'USD',
      tax: 0,
      total: 0,
      status: 'pending',
      category: 'Miscellaneous',
      items: [],
      fileName: file.name,
      fileType: file.name.endsWith('.pdf') ? 'pdf' : file.name.endsWith('.png') ? 'png' : 'jpeg',
      processingStatus: 'processing',
      createdAt: new Date().toISOString(),
    }
    localInvoices = [newInvoice, ...localInvoices]
    return delay(newInvoice, MOCK_DELAY_MS)
  }
  // Real backend: POST /invoices/upload (multipart/form-data). The backend
  // runs OCR + AI extraction synchronously and returns the finished invoice.
  const form = new FormData()
  form.append('file', file)
  const { data } = await apiClient.post<BackendInvoice>('/invoices/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return mapInvoice(data)
}

export async function deleteInvoice(id: string): Promise<void> {
  if (USE_MOCK) {
    localInvoices = localInvoices.filter((i) => i.id !== id)
    return delay(undefined, MOCK_DELAY_MS)
  }
  await apiClient.delete(`/invoices/${id}`)
}
