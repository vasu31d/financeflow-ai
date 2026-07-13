import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import type { VendorSpendPoint } from '@/types'
import { formatCompactCurrency, formatCurrency } from '@/lib/utils'
import { ChartTooltip } from './chartTheme'

export function VendorSpendingChart({ data }: { data: VendorSpendPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
        <XAxis type="number" stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(v) => formatCompactCurrency(v)} />
        <YAxis type="category" dataKey="vendor" stroke="#aab2c2" fontSize={12} tickLine={false} axisLine={false} width={130} />
        <Tooltip content={<ChartTooltip formatter={(v: number) => formatCurrency(v)} />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="amount" name="Spend" radius={[0, 6, 6, 0]} barSize={16}>
          {data.map((_, i) => (
            <Cell key={i} fill={i === 0 ? '#2dd4bf' : '#1e2536'} stroke={i === 0 ? 'none' : 'rgba(255,255,255,0.12)'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
