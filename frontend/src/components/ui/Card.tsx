import type { HTMLAttributes, ReactNode } from 'react'
import { cn } from '@/lib/utils'
import { initials } from '@/lib/utils'

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn('glass rounded-[var(--radius-card)] p-5', className)} {...props} />
}

export function CardStrong({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn('glass-strong rounded-[var(--radius-card)] p-5', className)} {...props} />
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('animate-pulse rounded-md bg-white/[0.06]', className)} />
}

export function Progress({ value, className, colorClass = 'bg-flow-400' }: { value: number; className?: string; colorClass?: string }) {
  const pct = Math.min(100, Math.max(0, value))
  return (
    <div className={cn('h-1.5 w-full rounded-full bg-white/[0.06] overflow-hidden', className)}>
      <div
        className={cn('h-full rounded-full transition-all duration-700 ease-out', colorClass)}
        style={{ width: `${pct}%` }}
      />
    </div>
  )
}

export function Avatar({ name, src, size = 36 }: { name: string; src?: string; size?: number }) {
  if (src) {
    return (
      <img
        src={src}
        alt={name}
        style={{ width: size, height: size }}
        className="rounded-full object-cover border border-white/10"
      />
    )
  }
  return (
    <div
      style={{ width: size, height: size }}
      className="rounded-full bg-gradient-to-br from-flow-500 to-signal-500 flex items-center justify-center text-xs font-semibold text-void-950 shrink-0"
    >
      {initials(name)}
    </div>
  )
}

export function IconCircle({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={cn('h-10 w-10 rounded-xl flex items-center justify-center shrink-0', className)}>
      {children}
    </div>
  )
}
