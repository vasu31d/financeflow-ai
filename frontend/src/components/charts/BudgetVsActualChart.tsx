import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import type { BudgetVsActualPoint } from '@/types'
import { formatCurrency, formatCompactCurrency } from '@/lib/utils'
import { ChartTooltip } from './chartTheme'

export function BudgetVsActualChart({ data }: { data: BudgetVsActualPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" vertical={false} />
        <XAxis dataKey="category" stroke="#8a93a6" fontSize={11} tickLine={false} axisLine={false} interval={0} angle={-20} textAnchor="end" height={50} />
        <YAxis stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(v) => formatCompactCurrency(v)} />
        <Tooltip content={<ChartTooltip formatter={(v: number) => formatCurrency(v)} />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Legend wrapperStyle={{ fontSize: 12, color: '#8a93a6' }} />
        <Bar dataKey="budget" name="Budget" fill="#1e2536" radius={[4, 4, 0, 0]} barSize={16} />
        <Bar dataKey="actual" name="Actual" fill="#a78bfa" radius={[4, 4, 0, 0]} barSize={16} />
      </BarChart>
    </ResponsiveContainer>
  )
}
