import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Cell,
} from 'recharts'
import type { SeasonStat } from '../../types'

interface SeasonalChartProps {
  data: SeasonStat[]
  height?: number
}

const SEASON_COLORS: Record<string, string> = {
  Winter: '#60a5fa',
  Summer: '#fb923c',
  Monsoon: '#34d399',
  'Post-Monsoon': '#a78bfa',
  'Post Monsoon': '#a78bfa',
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  return (
    <div
      className="rounded-xl border p-3 text-sm min-w-[140px]"
      style={{
        background: 'var(--bg-card)',
        borderColor: 'var(--border-color)',
        boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
      }}
    >
      <p className="font-semibold mb-2" style={{ color: 'var(--text-primary)' }}>
        {label}
      </p>
      {payload.map((p: any) => (
        <div key={p.name} className="flex items-center justify-between gap-4 mb-1">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full" style={{ background: p.fill }} />
            <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
              {p.name}
            </span>
          </div>
          <span className="text-xs font-semibold" style={{ color: 'var(--text-primary)' }}>
            {Math.round(p.value)}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function SeasonalChart({ data, height = 280 }: SeasonalChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart
        data={data}
        margin={{ top: 10, right: 20, left: 0, bottom: 5 }}
        barCategoryGap="25%"
        barGap={3}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis
          dataKey="season"
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
        />
        <YAxis
          tick={{ fontSize: 11, fill: 'var(--chart-text)' }}
          tickLine={false}
          axisLine={false}
          width={36}
          domain={[0, 'auto']}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Legend wrapperStyle={{ fontSize: 11, paddingTop: 8 }} />

        <Bar dataKey="avg_aqi" name="Avg AQI" radius={[4, 4, 0, 0]} isAnimationActive animationDuration={700}>
          {data.map((entry) => (
            <Cell key={entry.season} fill={SEASON_COLORS[entry.season] ?? '#6366f1'} fillOpacity={0.8} />
          ))}
        </Bar>
        <Bar dataKey="max_aqi" name="Max AQI" radius={[4, 4, 0, 0]} fill="#ef4444" fillOpacity={0.6} isAnimationActive animationDuration={900} />
        <Bar dataKey="min_aqi" name="Min AQI" radius={[4, 4, 0, 0]} fill="#22c55e" fillOpacity={0.6} isAnimationActive animationDuration={1100} />
      </BarChart>
    </ResponsiveContainer>
  )
}
