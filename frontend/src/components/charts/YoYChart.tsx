import { useMemo } from 'react'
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
import type { YoYPoint } from '../../types'

interface YoYChartProps {
  data: YoYPoint[]
  height?: number
}

const YEAR_COLORS: Record<string, string> = {
  '2019': '#f59e0b',
  '2020': '#ef4444',
  '2021': '#06b6d4',
  '2022': '#22c55e',
  '2023': '#8b5cf6',
  '2024': '#6366f1',
  '2025': '#f43f5e',
  '2026': '#10b981',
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
      <p className="text-xs mb-2 font-semibold" style={{ color: 'var(--text-secondary)' }}>
        {label}
      </p>
      {payload
        .filter((p: any) => p.value != null)
        .sort((a: any, b: any) => b.value - a.value)
        .map((p: any) => (
          <div key={p.dataKey} className="flex items-center justify-between gap-4 mb-1">
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full" style={{ background: p.color }} />
              <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
                {p.dataKey}
              </span>
            </div>
            <span className="text-xs font-bold" style={{ color: p.color }}>
              {Math.round(p.value)}
            </span>
          </div>
        ))}
    </div>
  )
}

export default function YoYChart({ data, height = 320 }: YoYChartProps) {
  // Reshape input YoYPoint[] to the format Recharts expects (grouped by month, with year keys)
  const transformedData = useMemo(() => {
    const monthMap: Record<number, Record<string, any>> = {};
    const MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    // Seed 12 months
    for (let m = 1; m <= 12; m++) {
      monthMap[m] = { month: MONTH_NAMES[m - 1] };
    }
    
    data.forEach((pt) => {
      const m = pt.month;
      if (monthMap[m]) {
        monthMap[m][pt.year.toString()] = pt.avg_aqi;
      }
    });
    
    return Object.values(monthMap);
  }, [data]);

  // Derive unique years dynamically from data (excluding 2026)
  const years = useMemo(() => {
    const uniqueYears = Array.from(new Set(data.map(pt => pt.year.toString())));
    return uniqueYears.filter(y => y !== '2026').sort();
  }, [data]);

  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={transformedData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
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
          width={40}
          domain={[0, 'auto']}
        />
        <Tooltip content={<CustomTooltip />} />
        <Legend
          wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
          iconType="circle"
          iconSize={8}
        />
        {years.map((year) => (
          <Line
            key={year}
            type="monotone"
            dataKey={year}
            stroke={YEAR_COLORS[year]}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4, strokeWidth: 2, stroke: '#fff' }}
            connectNulls
            isAnimationActive
            animationDuration={800}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  )
}
