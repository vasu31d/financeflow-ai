import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Sparkles, Send, BarChart3 } from 'lucide-react'
import { chatService } from '@/services/api'
import { PageHeader } from '@/components/shared/PageHeader'
import { Card } from '@/components/ui/Card'
import { Avatar } from '@/components/ui/Card'
import { useAuth } from '@/context/AuthContext'
import { cn } from '@/lib/utils'
import type { ChatMessage } from '@/types'

const SUGGESTED_PROMPTS = [
  'How much did I spend this month?',
  'Which vendor costs me the most?',
  'Find duplicate invoices.',
  'Show unpaid invoices.',
  'Can I reduce my expenses?',
  'Generate tax summary.',
]

export function AIAssistantPage() {
  const { user } = useAuth()
  const { data: threads } = useQuery({ queryKey: ['chatThreads'], queryFn: chatService.getChatThreads })
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [isThinking, setIsThinking] = useState(false)
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (threads && threads.length > 0) setMessages(threads[0].messages)
  }, [threads])

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, isThinking])

  async function sendMessage(content: string) {
    if (!content.trim()) return
    const userMsg: ChatMessage = { id: `u_${Date.now()}`, role: 'user', content, createdAt: new Date().toISOString() }
    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setIsThinking(true)
    try {
      const reply = await chatService.sendChatMessage('chat_1', content)
      setMessages((prev) => [...prev, reply])
    } finally {
      setIsThinking(false)
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] lg:h-[calc(100vh-7rem)]">
      <PageHeader
        title="AI Assistant"
        description="Ask anything about your finances in plain language."
      />

      <Card className="flex-1 flex flex-col overflow-hidden p-0">
        <div ref={scrollRef} className="flex-1 overflow-y-auto px-5 py-5 space-y-5">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-center px-6">
              <div className="h-12 w-12 rounded-2xl bg-signal-500/12 text-signal-300 flex items-center justify-center mb-4">
                <Sparkles size={20} />
              </div>
              <h3 className="font-display font-semibold text-mist-100 mb-1">Ask me anything about your money</h3>
              <p className="text-sm text-mist-400 max-w-sm">Try one of the prompts below, or type your own question.</p>
            </div>
          )}

          {messages.map((m) => (
            <motion.div
              key={m.id}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={cn('flex items-start gap-3', m.role === 'user' && 'flex-row-reverse')}
            >
              {m.role === 'assistant' ? (
                <div className="h-8 w-8 rounded-full bg-signal-500/15 text-signal-300 flex items-center justify-center shrink-0">
                  <Sparkles size={14} />
                </div>
              ) : (
                <Avatar name={user?.name || 'You'} size={32} />
              )}
              <div className={cn('max-w-[75%] rounded-2xl px-4 py-2.5 text-sm', m.role === 'assistant' ? 'glass text-mist-100' : 'bg-flow-500 text-void-950 font-medium')}>
                {m.content}
                {m.attachments?.map((a, i) => (
                  <div key={i} className="mt-2.5 flex items-center gap-2 rounded-lg bg-white/[0.08] px-3 py-2 text-xs">
                    <BarChart3 size={13} /> {a.label}
                  </div>
                ))}
              </div>
            </motion.div>
          ))}

          {isThinking && (
            <div className="flex items-center gap-3">
              <div className="h-8 w-8 rounded-full bg-signal-500/15 text-signal-300 flex items-center justify-center shrink-0">
                <Sparkles size={14} />
              </div>
              <div className="glass rounded-2xl px-4 py-2.5 flex items-center gap-1">
                {[0, 1, 2].map((i) => (
                  <span key={i} className="h-1.5 w-1.5 rounded-full bg-mist-400 animate-bounce" style={{ animationDelay: `${i * 0.12}s` }} />
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="border-t border-white/[0.06] p-4">
          {messages.length === 0 && (
            <div className="flex flex-wrap gap-2 mb-3">
              {SUGGESTED_PROMPTS.map((p) => (
                <button
                  key={p}
                  onClick={() => sendMessage(p)}
                  className="text-xs rounded-full glass px-3 py-1.5 text-mist-300 hover:text-mist-100 hover:bg-white/[0.08] transition-colors"
                >
                  {p}
                </button>
              ))}
            </div>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault()
              sendMessage(input)
            }}
            className="flex items-center gap-2"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about spending, vendors, invoices…"
              className="flex-1 h-11 rounded-[var(--radius-control)] bg-void-800/80 border border-white/10 px-3.5 text-sm text-mist-100 placeholder:text-mist-400/70 focus:border-signal-400/60 focus:ring-2 focus:ring-signal-400/20 outline-none transition-colors"
            />
            <button
              type="submit"
              disabled={!input.trim() || isThinking}
              className="h-11 w-11 rounded-[var(--radius-control)] bg-signal-500 text-white flex items-center justify-center hover:bg-signal-400 disabled:opacity-50 transition-colors shrink-0"
            >
              <Send size={16} />
            </button>
          </form>
        </div>
      </Card>
    </div>
  )
}
