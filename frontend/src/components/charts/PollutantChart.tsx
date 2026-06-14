import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts'
import type { PollutantTrendPoint } from '../../types'

interface PollutantChartProps {
  data: PollutantTrendPoint[]
  pollutants?: string[]
  height?: number
  compact?: boolean
}

const POLLUTANT_CONFIG: Record<string, { label: string; color: string; unit: string }> = {
  pm25: { label: 'PM2.5', color: '#ef4444', unit: 'µg/m³' },
  pm10: { label: 'PM10', color: '#f97316', unit: 'µg/m³' },
  no2: { label: 'NO₂', color: '#f59e0b', unit: 'µg/m³' },
  so2: { label: 'SO₂', color: '#84cc16', unit: 'µg/m³' },
  co: { label: 'CO', color: '#06b6d4', unit: 'mg/m³' },
  o3: { label: 'O₃', color: '#8b5cf6', unit: 'µg/m³' },
}

function CustomTooltip({ active, payload, label }: any) {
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
      <p className="text-xs mb-2 font-medium" style={{ color: 'var(--text-muted)' }}>
        {label}
      </p>
      {payload.map((p: any) => {
        const cfg = POLLUTANT_CONFIG[p.dataKey]
        return (
          <div key={p.dataKey} className="flex items-center gap-2 mb-1">
            <span className="w-2 h-2 rounded-full" style={{ background: p.color }} />
            <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              {cfg?.label ?? p.dataKey}:
            </span>
            <span className="text-xs font-semibold" style={{ color: p.color }}>
              {p.value != null ? `${Number(p.value).toFixed(2)} ${cfg?.unit ?? ''}` : 'N/A'}
            </span>
          </div>
        )
      })}
    </div>
  )
}

export default function PollutantChart({
  data,
  pollutants = ['pm25', 'pm10', 'no2', 'so2', 'co', 'o3'],
  height = 300,
  compact = false,
}: PollutantChartProps) {
  const activePollutants = pollutants.filter((p) => p in POLLUTANT_CONFIG)

  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis
          dataKey="date"
          tick={{ fontSize: compact ? 9 : 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          interval="preserveStartEnd"
          tickFormatter={(v: string) => {
            const d = new Date(v)
            return `${d.toLocaleString('default', { month: 'short' })} ${d.getFullYear().toString().slice(2)}`
          }}
        />
        <YAxis
          tick={{ fontSize: compact ? 9 : 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          width={compact ? 28 : 38}
        />
        <Tooltip content={<CustomTooltip />} />
        {!compact && (
          <Legend
            wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
            formatter={(value: string) => POLLUTANT_CONFIG[value]?.label ?? value}
          />
        )}
        {activePollutants.map((key) => (
          <Line
            key={key}
            type="monotone"
            dataKey={key}
            stroke={POLLUTANT_CONFIG[key].color}
            strokeWidth={compact ? 1.5 : 2}
            dot={false}
            activeDot={{ r: 4 }}
            connectNulls
            isAnimationActive
            animationDuration={800}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  )
}
