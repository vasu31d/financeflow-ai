import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, FileText, Receipt, Landmark, BarChart3,
  FileBarChart, Sparkles, Settings, X,
} from 'lucide-react'
import { cn } from '@/lib/utils'

const NAV_ITEMS = [
  { to: '/app/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/app/invoices', label: 'Invoices', icon: FileText },
  { to: '/app/receipts', label: 'Receipts', icon: Receipt },
  { to: '/app/statements', label: 'Bank Statements', icon: Landmark },
  { to: '/app/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/app/reports', label: 'Reports', icon: FileBarChart },
]

const AI_ITEM = { to: '/app/assistant', label: 'AI Assistant', icon: Sparkles }

export function Sidebar({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <div className="flex h-full flex-col bg-void-900/95 border-r border-white/[0.06]">
      <div className="flex items-center justify-between px-5 h-16 shrink-0">
        <a href="/" className="flex items-center gap-2.5">
          <svg width="26" height="26" viewBox="0 0 32 32" fill="none">
            <rect width="32" height="32" rx="8" fill="#0F1420" />
            <path d="M5 20 Q10 10 16 16 T27 11" stroke="#2DD4BF" strokeWidth="2.4" strokeLinecap="round" fill="none" />
          </svg>
          <span className="font-display font-semibold text-mist-100 text-[15px]">FinanceFlow</span>
        </a>
        <button onClick={onNavigate} className="lg:hidden text-mist-400 hover:text-mist-100">
          <X size={20} />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-2 space-y-0.5">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-flow-500/12 text-flow-300 border border-flow-500/20'
                  : 'text-mist-300 hover:text-mist-100 hover:bg-white/[0.05] border border-transparent'
              )
            }
          >
            <item.icon size={17} strokeWidth={2} />
            {item.label}
          </NavLink>
        ))}

        <div className="pt-3 mt-3 border-t border-white/[0.06]">
          <NavLink
            to={AI_ITEM.to}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-signal-500/15 text-signal-300 border border-signal-500/25'
                  : 'text-mist-300 hover:text-signal-300 hover:bg-signal-500/[0.06] border border-transparent'
              )
            }
          >
            <AI_ITEM.icon size={17} strokeWidth={2} />
            {AI_ITEM.label}
          </NavLink>
        </div>
      </nav>

      <div className="p-3 border-t border-white/[0.06]">
        <NavLink
          to="/app/settings"
          onClick={onNavigate}
          className={({ isActive }) =>
            cn(
              'flex items-center gap-3 rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium transition-colors',
              isActive ? 'bg-white/[0.06] text-mist-100' : 'text-mist-300 hover:text-mist-100 hover:bg-white/[0.05]'
            )
          }
        >
          <Settings size={17} strokeWidth={2} />
          Settings
        </NavLink>
      </div>
    </div>
  )
}
