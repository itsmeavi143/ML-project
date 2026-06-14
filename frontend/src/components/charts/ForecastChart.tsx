import {
  ComposedChart,
  Area,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Dot,
} from 'recharts'
import { getAQICategory } from '../../utils/aqi'
import type { ForecastPoint } from '../../types'

interface ForecastChartProps {
  data: ForecastPoint[]
  height?: number
}

function CustomDot(props: any) {
  const { cx, cy, payload } = props
  const cat = getAQICategory(payload.predicted_aqi)
  return (
    <circle
      cx={cx}
      cy={cy}
      r={5}
      fill={cat.color}
      stroke="#fff"
      strokeWidth={1.5}
    />
  )
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  const row = payload[0]?.payload as ForecastPoint
  if (!row) return null
  const cat = getAQICategory(row.predicted_aqi)

  return (
    <div
      className="rounded-xl border p-3 text-sm min-w-[180px]"
      style={{
        background: 'var(--bg-card)',
        borderColor: cat.color + '50',
        boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
      }}
    >
      <p className="text-xs mb-2 font-medium" style={{ color: 'var(--text-muted)' }}>
        {label}
      </p>
      <div className="space-y-1.5">
        <div className="flex items-center gap-2">
          <span
            className="w-2 h-2 rounded-full"
            style={{ background: cat.color }}
          />
          <span className="font-bold text-base" style={{ color: cat.color }}>
            AQI {Math.round(row.predicted_aqi)}
          </span>
        </div>
        <div className="text-xs" style={{ color: cat.color }}>
          {cat.category}
        </div>
        <div
          className="text-xs pt-1 border-t"
          style={{ borderColor: 'var(--border-color)', color: 'var(--text-muted)' }}
        >
          CI: {Math.round(row.confidence_lower)} – {Math.round(row.confidence_upper)}
        </div>
      </div>
    </div>
  )
}

export default function ForecastChart({ data, height = 320 }: ForecastChartProps) {
  const chartData = data.map((d) => ({
    ...d,
    predicted_aqi: Math.round(d.predicted_aqi),
    confidence_lower: Math.round(d.confidence_lower),
    confidence_upper: Math.round(d.confidence_upper),
    ci_range: [Math.round(d.confidence_lower), Math.round(d.confidence_upper)],
  }))

  return (
    <ResponsiveContainer width="100%" height={height}>
      <ComposedChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
        <defs>
          <linearGradient id="forecastCIGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#6366f1" stopOpacity={0.15} />
            <stop offset="95%" stopColor="#6366f1" stopOpacity={0.03} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis
          dataKey="date"
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          tickFormatter={(v: string) => {
            const d = new Date(v)
            return `${d.getDate()} ${d.toLocaleString('default', { month: 'short' })}`
          }}
        />
        <YAxis
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          domain={['auto', 'auto']}
          width={40}
        />
        <Tooltip content={<CustomTooltip />} />

        <Area
          type="monotone"
          dataKey="confidence_upper"
          stroke="none"
          fill="var(--bg-secondary)"
          fillOpacity={0.6}
        />
        <Area
          type="monotone"
          dataKey="confidence_lower"
          stroke="none"
          fill="var(--bg-primary)"
          fillOpacity={1}
        />

        {/* CI band outline lines */}
        <Line
          type="monotone"
          stroke="#6366f1"
          strokeWidth={1}
          strokeDasharray="4 3"
          dot={false}
          isAnimationActive
          animationDuration={900}
        />
        <Line
          type="monotone"
          dataKey="confidence_lower"
          stroke="#6366f1"
          strokeWidth={1}
          strokeDasharray="4 3"
          dot={false}
          isAnimationActive={false}
        />

        {/* Main forecast line */}
        <Line
          type="monotone"
          dataKey="predicted_aqi"
          stroke="#6366f1"
          strokeWidth={2.5}
          dot={<CustomDot />}
          activeDot={{ r: 7, stroke: '#fff', strokeWidth: 2 }}
          isAnimationActive
          animationDuration={1000}
        />
      </ComposedChart>
    </ResponsiveContainer>
  )
}
