import { cn } from '@/lib/utils'

export function Tabs<T extends string>({
  tabs,
  active,
  onChange,
}: {
  tabs: { value: T; label: string }[]
  active: T
  onChange: (v: T) => void
}) {
  return (
    <div className="inline-flex items-center gap-1 rounded-[var(--radius-control)] bg-white/[0.04] border border-white/[0.07] p-1">
      {tabs.map((t) => (
        <button
          key={t.value}
          onClick={() => onChange(t.value)}
          className={cn(
            'px-3.5 py-1.5 rounded-[calc(var(--radius-control)-3px)] text-sm font-medium transition-all',
            active === t.value
              ? 'bg-flow-500 text-void-950'
              : 'text-mist-300 hover:text-mist-100'
          )}
        >
          {t.label}
        </button>
      ))}
    </div>
  )
}
