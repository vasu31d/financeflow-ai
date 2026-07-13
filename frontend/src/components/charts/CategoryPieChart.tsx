import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import type { CategorySlice } from '@/types'
import { formatCurrency } from '@/lib/utils'
import { CHART_COLORS, ChartTooltip } from './chartTheme'

export function CategoryPieChart({ data }: { data: CategorySlice[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <PieChart>
        <Pie
          data={data}
          dataKey="amount"
          nameKey="category"
          innerRadius={62}
          outerRadius={92}
          paddingAngle={2}
          stroke="none"
        >
          {data.map((_, i) => (
            <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
          ))}
        </Pie>
        <Tooltip content={<ChartTooltip formatter={(v: number) => formatCurrency(v)} />} />
        <Legend
          layout="vertical"
          verticalAlign="middle"
          align="right"
          wrapperStyle={{ fontSize: 12, color: '#aab2c2', lineHeight: '22px' }}
        />
      </PieChart>
    </ResponsiveContainer>
  )
}
