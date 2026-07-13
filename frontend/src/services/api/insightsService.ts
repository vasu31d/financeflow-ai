import { apiClient, delay } from './client'
import { USE_MOCK } from './config'
import { mockInsights, mockNotifications } from './mockData'
import type { AIInsight, AppNotification } from '@/types'

export async function getInsights(): Promise<AIInsight[]> {
  if (USE_MOCK) return delay(mockInsights, 300)
  // Real backend: GET /financial-ai/summary -> { dashboard, financial_health, insights: string[] }
  // The backend returns plain insight strings, not structured objects, so we
  // wrap each one with placeholder metadata the UI needs to render a card.
  const { data } = await apiClient.get<{ insights: string[] }>('/financial-ai/summary')
  return data.insights.map((text, i) => ({
    id: `insight_${i}`,
    title: 'Insight',
    description: text,
    severity: 'info',
    category: 'summary',
    createdAt: new Date().toISOString(),
  }))
}

export async function getNotifications(): Promise<AppNotification[]> {
  // NOTE: the backend does not implement a notifications endpoint yet.
  // Keeping this mocked (rather than calling a route that doesn't exist)
  // so the notification bell in the topbar still has something to show.
  return delay(mockNotifications, 200)
}
