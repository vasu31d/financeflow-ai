import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts'
import type { CashFlowPoint } from '@/types'
import { formatCurrency } from '@/lib/utils'
import { ChartTooltip } from './chartTheme'

export function CashFlowChart({ data }: { data: CashFlowPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" vertical={false} />
        <XAxis dataKey="label" stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} />
        <YAxis stroke="#8a93a6" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(v) => formatCurrency(v)} />
        <ReferenceLine y={0} stroke="rgba(255,255,255,0.18)" />
        <Tooltip content={<ChartTooltip formatter={(v: number) => formatCurrency(v)} />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="netFlow" name="Net flow" radius={[4, 4, 4, 4]} barSize={28}>
          {data.map((d, i) => (
            <Cell key={i} fill={d.netFlow >= 0 ? '#2dd4bf' : '#fb7185'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
