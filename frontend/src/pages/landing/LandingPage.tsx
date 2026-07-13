import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  FileText, Receipt, Landmark, Sparkles, BarChart3, FileBarChart,
  ArrowRight, ShieldCheck, Zap, LayoutGrid,
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'

const FEATURES = [
  { icon: FileText, title: 'Invoice processing', desc: 'Upload PDFs, PNGs, or JPEGs — OCR extracts vendor, dates, tax, and line items automatically.', color: 'text-flow-300 bg-flow-500/10' },
  { icon: Receipt, title: 'Receipt capture', desc: 'Snap a receipt and let AI pull merchant, amount, and category in seconds.', color: 'text-flow-300 bg-flow-500/10' },
  { icon: Landmark, title: 'Bank statement parsing', desc: 'Import PDF, CSV, or Excel statements and get every transaction categorized.', color: 'text-flow-300 bg-flow-500/10' },
  { icon: BarChart3, title: 'Live analytics', desc: 'Expense trends, vendor spend, budget vs actual, and cash flow — always current.', color: 'text-signal-300 bg-signal-500/10' },
  { icon: Sparkles, title: 'AI financial assistant', desc: 'Ask "which vendor costs me the most?" or "find duplicate invoices" in plain language.', color: 'text-signal-300 bg-signal-500/10' },
  { icon: FileBarChart, title: 'One-click reports', desc: 'Generate polished, downloadable monthly reports with recommendations built in.', color: 'text-signal-300 bg-signal-500/10' },
]

const STEPS = [
  { icon: LayoutGrid, title: 'Upload anything', desc: 'Invoices, receipts, or full bank statements — any format.' },
  { icon: Zap, title: 'AI does the reading', desc: 'OCR + Sarvam AI extract, validate, and categorize automatically.' },
  { icon: ShieldCheck, title: 'You get clarity', desc: 'Dashboards, insights, and reports — no spreadsheets required.' },
]

export function LandingPage() {
  return (
    <div className="min-h-screen bg-ambient text-mist-100">
      {/* Nav */}
      <header className="sticky top-0 z-40 border-b border-white/[0.06] bg-void-900/70 backdrop-blur-xl">
        <div className="max-w-6xl mx-auto flex items-center justify-between px-6 h-16">
          <div className="flex items-center gap-2.5">
            <svg width="26" height="26" viewBox="0 0 32 32" fill="none">
              <rect width="32" height="32" rx="8" fill="#0F1420" />
              <path d="M5 20 Q10 10 16 16 T27 11" stroke="#2DD4BF" strokeWidth="2.4" strokeLinecap="round" fill="none" />
            </svg>
            <span className="font-display font-semibold text-[15px]">FinanceFlow AI</span>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/login"><Button variant="ghost" size="sm">Log in</Button></Link>
            <Link to="/register"><Button size="sm">Get started</Button></Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 pt-20 pb-16 text-center">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="inline-flex items-center gap-2 rounded-full glass px-3.5 py-1.5 text-xs font-medium text-mist-300 mb-6"
        >
          <Sparkles size={13} className="text-signal-400" />
          Powered by Sarvam AI
        </motion.div>
        <motion.h1
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55, delay: 0.05 }}
          className="font-display text-4xl sm:text-6xl font-semibold tracking-tight leading-[1.05]"
        >
          Your intelligent procurement
          <br />
          <span className="bg-gradient-to-r from-flow-300 to-signal-400 bg-clip-text text-transparent">
            & personal finance assistant
          </span>
        </motion.h1>
        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55, delay: 0.12 }}
          className="mt-6 text-mist-400 max-w-xl mx-auto text-base sm:text-lg"
        >
          Stop reading invoices by hand. FinanceFlow reads, categorizes, and explains your
          money — for freelancers, founders, and finance teams alike.
        </motion.p>
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55, delay: 0.18 }}
          className="mt-8 flex items-center justify-center gap-3"
        >
          <Link to="/register">
            <Button size="lg">
              Start free <ArrowRight size={16} />
            </Button>
          </Link>
          <Link to="/login">
            <Button variant="secondary" size="lg">See demo dashboard</Button>
          </Link>
        </motion.div>

        {/* Flow line — signature visual motif */}
        <motion.svg
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.3 }}
          viewBox="0 0 1000 160"
          className="w-full max-w-4xl mx-auto mt-14 h-32 sm:h-40"
          fill="none"
        >
          <defs>
            <linearGradient id="heroFlow" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#2dd4bf" stopOpacity="0" />
              <stop offset="15%" stopColor="#2dd4bf" />
              <stop offset="55%" stopColor="#5eead4" />
              <stop offset="85%" stopColor="#a78bfa" />
              <stop offset="100%" stopColor="#a78bfa" stopOpacity="0" />
            </linearGradient>
          </defs>
          <motion.path
            d="M0 110 C 120 70, 200 140, 320 90 S 500 40, 620 80 S 800 130, 1000 50"
            stroke="url(#heroFlow)"
            strokeWidth="2.5"
            strokeLinecap="round"
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 1.6, ease: 'easeInOut', delay: 0.4 }}
          />
        </motion.svg>
      </section>

      {/* How it works */}
      <section className="max-w-6xl mx-auto px-6 py-14">
        <div className="grid sm:grid-cols-3 gap-4">
          {STEPS.map((s, i) => (
            <motion.div
              key={s.title}
              initial={{ opacity: 0, y: 14 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.08 }}
            >
              <Card className="h-full">
                <div className="h-10 w-10 rounded-lg bg-white/[0.06] flex items-center justify-center text-flow-300 mb-4">
                  <s.icon size={18} />
                </div>
                <div className="text-xs font-medium text-mist-400 mb-1">Step {i + 1}</div>
                <h3 className="font-display font-semibold mb-1.5">{s.title}</h3>
                <p className="text-sm text-mist-400">{s.desc}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 py-14">
        <div className="text-center mb-10">
          <h2 className="font-display text-2xl sm:text-3xl font-semibold">Everything your books need, automated</h2>
          <p className="text-mist-400 mt-2 max-w-xl mx-auto">Ten modules, one flowing product — from raw upload to boardroom-ready report.</p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {FEATURES.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 14 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: (i % 3) * 0.06 }}
            >
              <Card className="h-full hover:bg-white/[0.055] transition-colors">
                <div className={`h-10 w-10 rounded-lg flex items-center justify-center mb-4 ${f.color}`}>
                  <f.icon size={18} />
                </div>
                <h3 className="font-display font-semibold mb-1.5">{f.title}</h3>
                <p className="text-sm text-mist-400">{f.desc}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-4xl mx-auto px-6 py-20 text-center">
        <Card className="glass-strong py-14 px-8">
          <h2 className="font-display text-2xl sm:text-3xl font-semibold mb-3">Ready to stop doing books by hand?</h2>
          <p className="text-mist-400 mb-7 max-w-md mx-auto">Create a free account and upload your first invoice in under a minute.</p>
          <Link to="/register">
            <Button size="lg">Get started free <ArrowRight size={16} /></Button>
          </Link>
        </Card>
      </section>

      <footer className="border-t border-white/[0.06] py-8">
        <div className="max-w-6xl mx-auto px-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-sm text-mist-400">
          <span>© 2026 FinanceFlow AI. Hackathon MVP build.</span>
          <span>Frontend scaffold — backend integration pending.</span>
        </div>
      </footer>
    </div>
  )
}
