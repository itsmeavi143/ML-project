import {
  ComposedChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  ReferenceDot,
  Brush,
} from 'recharts'
import { getAQICategory } from '../../utils/aqi'
import type { TrendDataPoint } from '../../types'

interface AQITrendChartProps {
  data: TrendDataPoint[]
  height?: number
}

const AQI_REF_LINES = [
  { y: 50,  label: 'Good',         color: '#22c55e' },
  { y: 100, label: 'Satisfactory', color: '#84cc16' },
  { y: 200, label: 'Moderate',     color: '#f59e0b' },
  { y: 300, label: 'Poor',         color: '#f97316' },
  { y: 400, label: 'Very Poor',    color: '#ef4444' },
]

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  const aqi = payload[0]?.value as number
  const cat = getAQICategory(aqi)

  return (
    <div
      className="rounded-xl border p-3 text-sm min-w-[160px]"
      style={{
        background: 'var(--bg-card)',
        borderColor: cat.color + '50',
        boxShadow: `0 4px 24px rgba(0,0,0,0.4)`,
      }}
    >
      <p className="text-xs mb-1" style={{ color: 'var(--text-muted)' }}>
        {label}
      </p>
      <div className="flex items-center gap-2">
        <span className="w-2.5 h-2.5 rounded-full" style={{ background: cat.color }} />
        <span className="font-bold text-lg" style={{ color: cat.color }}>
          AQI {Math.round(aqi)}
        </span>
      </div>
      <p className="text-xs mt-1 font-medium" style={{ color: cat.color }}>
        {cat.category}
      </p>
    </div>
  )
}

// SVG label rendered beside the peak dot
function PeakLabel({ viewBox, value }: any) {
  const { cx, cy } = viewBox ?? {}
  if (cx == null || cy == null) return null
  return (
    <g>
      <rect x={cx + 8} y={cy - 18} width={64} height={20} rx={4} fill="#ef4444" fillOpacity={0.15} />
      <text
        x={cx + 40}
        y={cy - 4}
        textAnchor="middle"
        fontSize={10}
        fill="#ef4444"
        fontWeight={700}
      >
        Peak {value}
      </text>
    </g>
  )
}

export default function AQITrendChart({ data, height = 340 }: AQITrendChartProps) {
  if (!data || data.length === 0) return null

  const chartData = data.map((d) => ({ ...d, aqi: Math.round(d.aqi) }))

  // Find the all-time peak point
  const peakPoint = chartData.reduce(
    (best, d) => (d.aqi > best.aqi ? d : best),
    chartData[0]
  )

  // Y-axis ceiling: 15% headroom above true max, snapped to nearest 50
  const yMax = Math.ceil(peakPoint.aqi * 1.15 / 50) * 50

  return (
    <ResponsiveContainer width="100%" height={height}>
      <ComposedChart data={chartData} margin={{ top: 20, right: 24, left: 0, bottom: 40 }}>
        <defs>
          <linearGradient id="aqiGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%"  stopColor="#6366f1" stopOpacity={0.4} />
            <stop offset="95%" stopColor="#6366f1" stopOpacity={0.02} />
          </linearGradient>
        </defs>

        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />

        <XAxis
          dataKey="date"
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          interval="preserveStartEnd"
          tickFormatter={(v: string) => {
            const d = new Date(v)
            return `${d.toLocaleString('default', { month: 'short' })} '${d.getFullYear().toString().slice(2)}`
          }}
        />
        <YAxis
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          domain={[0, yMax]}
          width={40}
        />

        <Tooltip content={<CustomTooltip />} />

        {/* AQI category threshold reference lines */}
        {AQI_REF_LINES.filter((ref) => ref.y <= yMax).map((ref) => (
          <ReferenceLine
            key={ref.y}
            y={ref.y}
            stroke={ref.color}
            strokeDasharray="4 4"
            strokeWidth={1}
            strokeOpacity={0.6}
            label={{
              value: ref.label,
              position: 'insideTopRight',
              fontSize: 10,
              fill: ref.color,
            }}
          />
        ))}

        {/* Main AQI area */}
        <Area
          type="monotone"
          dataKey="aqi"
          stroke="#6366f1"
          strokeWidth={1.5}
          fill="url(#aqiGradient)"
          dot={false}
          activeDot={{ r: 5, fill: '#6366f1', stroke: '#fff', strokeWidth: 2 }}
          isAnimationActive
          animationDuration={1000}
        />

        {/* All-time peak annotation */}
        {peakPoint?.date && (
          <ReferenceDot
            x={peakPoint.date}
            y={peakPoint.aqi}
            r={5}
            fill="#ef4444"
            stroke="#fff"
            strokeWidth={2}
            label={<PeakLabel value={peakPoint.aqi} />}
          />
        )}

        {/* Zoom brush */}
        <Brush
          dataKey="date"
          height={24}
          stroke="var(--border-color)"
          fill="var(--bg-secondary)"
          travellerWidth={6}
          tickFormatter={(v: string) => {
            const d = new Date(v)
            return `${d.toLocaleString('default', { month: 'short' })} '${d.getFullYear().toString().slice(2)}`
          }}
        />
      </ComposedChart>
    </ResponsiveContainer>
  )
}
