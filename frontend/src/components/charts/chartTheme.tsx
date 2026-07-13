export const CHART_COLORS = [
  '#2dd4bf', '#a78bfa', '#fb7185', '#fbbf24', '#60a5fa', '#34d399', '#f472b6', '#818cf8',
]

export function ChartTooltip({ active, payload, label, formatter }: any) {
  if (!active || !payload?.length) return null
  return (
    <div className="glass-strong rounded-lg px-3 py-2 text-xs shadow-xl">
      {label && <div className="text-mist-400 mb-1">{label}</div>}
      {payload.map((p: any, i: number) => (
        <div key={i} className="flex items-center gap-2 font-figures text-mist-100">
          <span className="h-2 w-2 rounded-full" style={{ background: p.color || p.fill }} />
          <span className="text-mist-400">{p.name}:</span>
          <span>{formatter ? formatter(p.value) : p.value}</span>
        </div>
      ))}
    </div>
  )
}
