import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts'
import { getAQICategory } from '../../utils/aqi'
import type { MonthlyDataPoint } from '../../types'

interface MonthlyBarChartProps {
  data: MonthlyDataPoint[]
  height?: number
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  const aqi = payload[0]?.value as number
  const cat = getAQICategory(aqi)

  return (
    <div
      className="rounded-xl border p-3 text-sm min-w-[150px]"
      style={{
        background: 'var(--bg-card)',
        borderColor: 'var(--border-color)',
        boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
      }}
    >
      <p className="text-xs mb-2 font-medium" style={{ color: 'var(--text-secondary)' }}>
        {label}
      </p>
      <div className="space-y-1">
        <div className="flex items-center justify-between gap-4">
          <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>Avg AQI</span>
          <span className="font-bold" style={{ color: cat.color }}>
            {Math.round(aqi)}
          </span>
        </div>
        {payload[1] && (
          <div className="flex items-center justify-between gap-4">
            <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>Max AQI</span>
            <span className="font-semibold text-red-400">{Math.round(payload[1].value)}</span>
          </div>
        )}
        <div className="mt-1 pt-1 border-t" style={{ borderColor: 'var(--border-color)' }}>
          <span className="text-xs font-medium" style={{ color: cat.color }}>
            {cat.category}
          </span>
        </div>
      </div>
    </div>
  )
}

export default function MonthlyBarChart({ data, height = 280 }: MonthlyBarChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 5 }} barSize={16}>
        <defs>
          {data.map((_, i) => (
            <linearGradient key={i} id={`barGrad-${i}`} x1="0" y1="0" x2="0" y2="1">
              <stop
                offset="0%"
                stopColor={getAQICategory(data[i]?.avg_aqi || 0).color}
                stopOpacity={0.9}
              />
              <stop
                offset="100%"
                stopColor={getAQICategory(data[i]?.avg_aqi || 0).color}
                stopOpacity={0.5}
              />
            </linearGradient>
          ))}
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis
          dataKey="month"
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
        />
        <YAxis
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          domain={[0, 'auto']}
          width={36}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="avg_aqi" radius={[6, 6, 0, 0]} isAnimationActive animationDuration={800}>
          {data.map((entry, index) => (
            <Cell
              key={`cell-${index}`}
              fill={`url(#barGrad-${index})`}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
