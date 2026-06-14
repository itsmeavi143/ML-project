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
import type { FeatureImportanceItem } from '../../types'

interface FeatureImportanceChartProps {
  data: FeatureImportanceItem[]
  height?: number
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  const importance = payload[0]?.value as number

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
      <p className="text-xs" style={{ color: '#6366f1' }}>
        Importance: {(importance * 100).toFixed(2)}%
      </p>
    </div>
  )
}

function getBarColor(importance: number, maxImportance: number): string {
  const ratio = importance / maxImportance
  if (ratio > 0.8) return '#6366f1'
  if (ratio > 0.6) return '#8b5cf6'
  if (ratio > 0.4) return '#a78bfa'
  if (ratio > 0.2) return '#c4b5fd'
  return '#ddd6fe'
}

export default function FeatureImportanceChart({ data, height }: FeatureImportanceChartProps) {
  const sorted = [...data]
    .sort((a, b) => b.importance - a.importance)
    .slice(0, 15)

  const maxImportance = sorted[0]?.importance ?? 1
  const chartHeight = height ?? Math.max(300, sorted.length * 32)

  return (
    <ResponsiveContainer width="100%" height={chartHeight}>
      <BarChart
        data={sorted}
        layout="vertical"
        margin={{ top: 5, right: 80, left: 10, bottom: 5 }}
        barSize={18}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" horizontal={false} />
        <XAxis
          type="number"
          tick={{ fontSize: 10, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          tickFormatter={(v: number) => `${(v * 100).toFixed(1)}%`}
          domain={[0, maxImportance * 1.1]}
        />
        <YAxis
          dataKey="feature"
          type="category"
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          width={120}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="importance" radius={[0, 6, 6, 0]} isAnimationActive animationDuration={700}>
          {sorted.map((entry) => (
            <Cell
              key={entry.feature}
              fill={getBarColor(entry.importance, maxImportance)}
            />
          ))}
          <LabelList
            dataKey="importance"
            position="right"
            formatter={(v: number) => `${(v * 100).toFixed(1)}%`}
            style={{ fontSize: 10, fill: 'var(--chart-text)' }}
          />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
