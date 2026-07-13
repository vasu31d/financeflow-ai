import { delay } from './client'
import { mockChatThreads } from './mockData'
import type { ChatMessage, ChatThread } from '@/types'

// NOTE: the FastAPI backend does not implement a conversational AI-assistant
// endpoint (no /chat routes exist — it only exposes /financial-ai/summary,
// a one-shot summary+insights call). Rather than fail every message with a
// 404, this service intentionally stays simulated until a real chat endpoint
// is added on the backend. See README for details.
export async function getChatThreads(): Promise<ChatThread[]> {
  return delay(mockChatThreads, 250)
}

const CANNED_RESPONSES: Record<string, string> = {
  duplicate: 'I found 1 likely duplicate: INV-2026018 and INV-2026019, both from the same vendor for $1,364.20, three days apart. Want me to flag the newer one for review?',
  unpaid: 'You have 6 unpaid invoices totalling $3,912.40. The oldest is 12 days overdue from Delta Airlines.',
  reduce: 'Your Travel and Bills categories are the fastest-growing. Cancelling one of two overlapping cloud storage subscriptions (Notion + a duplicate Vercel seat) could save about $34/month.',
  report: 'Generating your monthly report now — it will include a summary, category breakdown, vendor analysis, and recommendations. You can find it under Reports once it\'s ready.',
  tax: 'Based on this year\'s invoices and receipts, your deductible business expenses total $6,240 across Software, Travel, and Utilities.',
}

export async function sendChatMessage(_threadId: string, content: string): Promise<ChatMessage> {
  {
    const lower = content.toLowerCase()
    let reply = 'Here\'s what I found based on your recent invoices, receipts, and transactions. Let me know if you\'d like this broken down by category or vendor.'
    for (const key in CANNED_RESPONSES) {
      if (lower.includes(key)) {
        reply = CANNED_RESPONSES[key]
        break
      }
    }
    if (lower.includes('spend') || lower.includes('spent')) {
      reply = 'You\'ve spent $8,420.55 this month so far, about 6.4% less than last month. Bills, Rent, and Food make up over half of it.'
    }
    const message: ChatMessage = {
      id: `m_${Date.now()}`,
      role: 'assistant',
      content: reply,
      createdAt: new Date().toISOString(),
      attachments: lower.includes('spend') || lower.includes('vendor') ? [{ label: 'Relevant chart', type: 'chart' }] : undefined,
    }
    return delay(message, 900)
  }
}
