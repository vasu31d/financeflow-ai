import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import { mockVendors } from './mockData'
import type { Vendor } from '@/types'

export async function getVendors(): Promise<Vendor[]> {
  if (USE_MOCK) return delay(mockVendors, MOCK_DELAY_MS)
  // The backend has no dedicated /vendors resource with spend history —
  // we derive a best-effort vendor list from GET /analytics/vendor-spending.
  // Fields the backend doesn't track yet (invoiceCount, averageInvoice,
  // lastInvoiceDate, avgPaymentDelayDays) are filled with safe defaults.
  const { data } = await apiClient.get<{ vendor: string; amount: number }[]>('/analytics/vendor-spending')
  const vendors: Vendor[] = data.map((v) => ({
    id: v.vendor,
    name: v.vendor,
    totalSpend: v.amount,
    invoiceCount: 0,
    averageInvoice: v.amount,
    lastInvoiceDate: '',
    avgPaymentDelayDays: 0,
  }))
  return vendors
}
