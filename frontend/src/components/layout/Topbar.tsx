import { useEffect, useRef, useState } from 'react'
import { Menu, Bell, Search, LogOut, ChevronDown } from 'lucide-react'
import { useAuth } from '@/context/AuthContext'
import { Avatar } from '@/components/ui/Card'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { insightsService } from '@/services/api'
import { cn } from '@/lib/utils'

export function Topbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)

  const { data: notifications = [] } = useQuery({
    queryKey: ['notifications'],
    queryFn: () => insightsService.getNotifications(),
  })
  const unreadCount = notifications.filter((n) => !n.read).length

  useEffect(() => {
    function onClick(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setMenuOpen(false)
        setNotifOpen(false)
      }
    }
    document.addEventListener('mousedown', onClick)
    return () => document.removeEventListener('mousedown', onClick)
  }, [])

  return (
    <header className="h-16 shrink-0 border-b border-white/[0.06] bg-void-900/80 backdrop-blur-xl flex items-center gap-3 px-4 lg:px-6 sticky top-0 z-30">
      <button onClick={onMenuClick} className="lg:hidden text-mist-300 hover:text-mist-100">
        <Menu size={20} />
      </button>

      <div className="hidden sm:flex items-center gap-2 flex-1 max-w-md rounded-[var(--radius-control)] bg-white/[0.04] border border-white/[0.07] px-3 h-9">
        <Search size={15} className="text-mist-400" />
        <input
          placeholder="Search invoices, vendors, transactions…"
          className="bg-transparent outline-none text-sm text-mist-100 placeholder:text-mist-400 flex-1"
        />
      </div>

      <div className="flex-1 sm:hidden" />

      <div className="flex items-center gap-2 ml-auto" ref={menuRef}>
        <div className="relative">
          <button
            onClick={() => setNotifOpen((v) => !v)}
            className="relative h-9 w-9 rounded-[var(--radius-control)] flex items-center justify-center text-mist-300 hover:text-mist-100 hover:bg-white/[0.06]"
          >
            <Bell size={17} />
            {unreadCount > 0 && (
              <span className="absolute top-1.5 right-1.5 h-1.5 w-1.5 rounded-full bg-ember-400" />
            )}
          </button>
          {notifOpen && (
            <div className="absolute right-0 mt-2 w-80 glass-strong rounded-[var(--radius-card)] p-2 shadow-2xl">
              <div className="px-2 py-1.5 text-xs font-medium text-mist-400 uppercase tracking-wide">Notifications</div>
              <div className="max-h-80 overflow-y-auto space-y-1">
                {notifications.map((n) => (
                  <div key={n.id} className={cn('rounded-lg px-2.5 py-2 text-sm', !n.read && 'bg-white/[0.04]')}>
                    <div className="font-medium text-mist-100">{n.title}</div>
                    <div className="text-xs text-mist-400 mt-0.5">{n.body}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="relative">
          <button onClick={() => setMenuOpen((v) => !v)} className="flex items-center gap-2 pl-1 pr-2 h-9 rounded-[var(--radius-control)] hover:bg-white/[0.06]">
            <Avatar name={user?.name || 'User'} size={28} />
            <span className="hidden md:block text-sm font-medium text-mist-100">{user?.name}</span>
            <ChevronDown size={14} className="text-mist-400 hidden md:block" />
          </button>
          {menuOpen && (
            <div className="absolute right-0 mt-2 w-48 glass-strong rounded-[var(--radius-card)] p-1.5 shadow-2xl">
              <button
                onClick={() => navigate('/app/settings')}
                className="w-full text-left px-3 py-2 rounded-lg text-sm text-mist-200 hover:bg-white/[0.06]"
              >
                Settings
              </button>
              <button
                onClick={() => {
                  logout()
                  navigate('/login')
                }}
                className="w-full flex items-center gap-2 text-left px-3 py-2 rounded-lg text-sm text-ember-400 hover:bg-ember-500/10"
              >
                <LogOut size={14} /> Log out
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  )
}
