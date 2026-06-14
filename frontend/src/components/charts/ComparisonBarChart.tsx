import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  LabelList,
} from 'recharts'

interface ComparisonBarChartProps {
  data: { model: string; value: number }[]
  metricName: string
  unit?: string
  higherIsBetter?: boolean
  height?: number
}

function CustomTooltip({ active, payload, label, unit }: any) {
  if (!active || !payload?.length) return null
  return (
    <div
      className="rounded-xl border p-3 text-sm"
      style={{
        background: 'var(--bg-card)',
        borderColor: 'var(--border-color)',
        boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
      }}
    >
      <p className="font-semibold mb-1" style={{ color: 'var(--text-primary)' }}>
        {label}
      </p>
      <p style={{ color: '#6366f1' }}>
        {payload[0]?.value?.toFixed(4)} {unit || ''}
      </p>
    </div>
  )
}

export default function ComparisonBarChart({
  data,
  metricName,
  unit = '',
  higherIsBetter = false,
  height = 220,
}: ComparisonBarChartProps) {
  if (!data.length) return null

  const values = data.map((d) => d.value)
  const best = higherIsBetter ? Math.max(...values) : Math.min(...values)
  const worst = higherIsBetter ? Math.min(...values) : Math.max(...values)

  const getColor = (val: number) => {
    if (val === best) return '#22c55e'
    if (val === worst) return '#ef4444'
    return '#6366f1'
  }

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 16, right: 16, left: 0, bottom: 5 }} barSize={22}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis
          dataKey="model"
          tick={{ fontSize: 10, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          interval={0}
          angle={-15}
          textAnchor="end"
          height={40}
        />
        <YAxis
          tick={{ fontSize: 10, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          width={44}
          tickFormatter={(v: number) => v.toFixed(2)}
        />
        <Tooltip content={(props) => <CustomTooltip {...props} unit={unit} />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="value" radius={[6, 6, 0, 0]} isAnimationActive animationDuration={700}>
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={getColor(entry.value)} fillOpacity={0.85} />
          ))}
          <LabelList
            dataKey="value"
            position="top"
            formatter={(v: number) => v.toFixed(3)}
            style={{ fontSize: 10, fill: 'var(--chart-text)' }}
          />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
