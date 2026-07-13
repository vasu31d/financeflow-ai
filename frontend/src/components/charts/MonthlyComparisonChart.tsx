import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import type { MonthlyComparisonPoint } from '@/types'
import { formatCompactCurrency, formatCurrency } from '@/lib/utils'
import { ChartTooltip } from './chartTheme'

export function MonthlyComparisonChart({ data }: { data: MonthlyComparisonPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" vertical={false} />
        <XAxis dataKey="month" stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} />
        <YAxis stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(v) => formatCompactCurrency(v)} />
        <Tooltip content={<ChartTooltip formatter={(v: number) => formatCurrency(v)} />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Legend wrapperStyle={{ fontSize: 12, color: '#8a93a6' }} />
        <Bar dataKey="lastYear" name="Last Year" fill="#1e2536" radius={[4, 4, 0, 0]} barSize={18} />
        <Bar dataKey="thisYear" name="This Year" fill="#2dd4bf" radius={[4, 4, 0, 0]} barSize={18} />
      </BarChart>
    </ResponsiveContainer>
  )
}
