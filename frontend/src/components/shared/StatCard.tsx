import { useEffect, useState, type ReactNode } from 'react'
import { motion } from 'framer-motion'
import { cn, formatPercent } from '@/lib/utils'
import { Card } from '@/components/ui/Card'

function useCountUp(target: number, durationMs = 900) {
  const [value, setValue] = useState(0)
  useEffect(() => {
    let raf: number
    const start = performance.now()
    const tick = (now: number) => {
      const progress = Math.min(1, (now - start) / durationMs)
      const eased = 1 - Math.pow(1 - progress, 3)
      setValue(target * eased)
      if (progress < 1) raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [target, durationMs])
  return value
}

export function StatCard({
  label,
  value,
  format,
  icon,
  iconClass,
  deltaPct,
  deltaIsGoodWhenPositive = true,
  suffix,
}: {
  label: string
  value: number
  format?: (v: number) => string
  icon: ReactNode
  iconClass?: string
  deltaPct?: number
  deltaIsGoodWhenPositive?: boolean
  suffix?: string
}) {
  const animated = useCountUp(value)
  const display = format ? format(animated) : Math.round(animated).toLocaleString()
  const isGood = deltaPct !== undefined ? (deltaIsGoodWhenPositive ? deltaPct >= 0 : deltaPct < 0) : true

  return (
    <Card className="hover:bg-white/[0.055] transition-colors">
      <div className="flex items-start justify-between mb-3">
        <span className="text-xs font-medium text-mist-400 uppercase tracking-wide">{label}</span>
        <div className={cn('h-9 w-9 rounded-lg flex items-center justify-center', iconClass)}>{icon}</div>
      </div>
      <div className="font-figures text-2xl font-semibold text-mist-100">
        {display}
        {suffix}
      </div>
      {deltaPct !== undefined && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className={cn('mt-2 text-xs font-medium', isGood ? 'text-flow-400' : 'text-ember-400')}
        >
          {formatPercent(deltaPct)} vs last month
        </motion.div>
      )}
    </Card>
  )
}
