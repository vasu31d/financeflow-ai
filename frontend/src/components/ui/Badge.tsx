import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'
import type { PaymentStatus, ProcessingStatus, InsightSeverity } from '@/types'

export function Badge({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[11px] font-medium leading-none',
        className
      )}
    >
      {children}
    </span>
  )
}

const paymentStyles: Record<PaymentStatus, string> = {
  paid: 'bg-flow-500/15 text-flow-300 border border-flow-500/25',
  pending: 'bg-amber-400/15 text-amber-400 border border-amber-400/25',
  overdue: 'bg-ember-500/15 text-ember-400 border border-ember-500/25',
  draft: 'bg-white/[0.06] text-mist-300 border border-white/10',
}

export function PaymentStatusBadge({ status }: { status: PaymentStatus }) {
  return <Badge className={paymentStyles[status]}>{status[0].toUpperCase() + status.slice(1)}</Badge>
}

const processingStyles: Record<ProcessingStatus, string> = {
  queued: 'bg-white/[0.06] text-mist-300 border border-white/10',
  processing: 'bg-signal-500/15 text-signal-300 border border-signal-500/25',
  complete: 'bg-flow-500/15 text-flow-300 border border-flow-500/25',
  failed: 'bg-ember-500/15 text-ember-400 border border-ember-500/25',
}

export function ProcessingStatusBadge({ status }: { status: ProcessingStatus }) {
  const label = { queued: 'Queued', processing: 'Processing', complete: 'Complete', failed: 'Failed' }[status]
  return (
    <Badge className={processingStyles[status]}>
      {status === 'processing' && (
        <span className="h-1.5 w-1.5 rounded-full bg-signal-400 animate-pulse" />
      )}
      {label}
    </Badge>
  )
}

const severityStyles: Record<InsightSeverity, string> = {
  info: 'bg-white/[0.06] text-mist-200 border border-white/10',
  positive: 'bg-flow-500/15 text-flow-300 border border-flow-500/25',
  warning: 'bg-amber-400/15 text-amber-400 border border-amber-400/25',
  critical: 'bg-ember-500/15 text-ember-400 border border-ember-500/25',
}

export function SeverityBadge({ severity }: { severity: InsightSeverity }) {
  return <Badge className={severityStyles[severity]}>{severity[0].toUpperCase() + severity.slice(1)}</Badge>
}
