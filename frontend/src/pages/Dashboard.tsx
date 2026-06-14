import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  Activity,
  TrendingUp,
  TrendingDown,
  BarChart2,
  Calendar,
  Database,
  RefreshCw,
  AlertTriangle,
} from 'lucide-react'
import { getDashboard } from '../api/client'
import { formatAQI, getAQICategory } from '../utils/aqi'
import KPICard from '../components/ui/KPICard'
import Badge from '../components/ui/Badge'
import Card from '../components/ui/Card'
import AQITrendChart from '../components/charts/AQITrendChart'
import MonthlyBarChart from '../components/charts/MonthlyBarChart'
import { SkeletonKPIGrid, SkeletonChart } from '../components/ui/Skeleton'
import ErrorBoundary from '../components/ui/ErrorBoundary'
import type { TrendDataPoint } from '../types'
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

type TimeRange = '1Y' | '3Y' | 'All'

function filterTrendData(data: TrendDataPoint[], range: TimeRange): TrendDataPoint[] {
  if (range === 'All') return data
  const now = new Date()
  const years = range === '1Y' ? 1 : 3
  const cutoff = new Date(now.getFullYear() - years, now.getMonth(), now.getDate())
  return data.filter((d) => new Date(d.date) >= cutoff)
}

export default function Dashboard() {
  const [timeRange, setTimeRange] = useState<TimeRange>('3Y')

  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
    staleTime: 5 * 60 * 1000,
  })

  const filteredTrend = data ? filterTrendData(data.trend_data, timeRange) : []
  const latestCat = data ? getAQICategory(data.kpis.latest_aqi) : null

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 page-enter">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold" style={{ color: 'var(--text-primary)' }}>
            <span className="gradient-text">Bangalore AQI</span> Dashboard
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-muted)' }}>
            Real-time air quality overview · {data?.kpis?.date_range ?? 'historical data'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          {data && (
            <Badge category={data.kpis.latest_category} size="lg" />
          )}
          <button
            onClick={() => refetch()}
            disabled={isLoading}
            className="flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-medium transition-all duration-200 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 border border-indigo-500/20 disabled:opacity-50"
          >
            <RefreshCw size={14} className={isLoading ? 'animate-spin' : ''} />
            Refresh
          </button>
        </div>
      </div>

      {/* Error State */}
      {isError && (
        <div
          className="rounded-2xl border p-6 flex items-start gap-4"
          style={{
            background: 'rgba(239,68,68,0.05)',
            borderColor: 'rgba(239,68,68,0.2)',
          }}
        >
          <AlertTriangle size={20} className="text-red-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold text-red-400">Failed to load dashboard data</p>
            <p className="text-sm mt-1" style={{ color: 'var(--text-muted)' }}>
              {(error as Error)?.message ?? 'Unknown error. Make sure the backend is running.'}
            </p>
            <button
              onClick={() => refetch()}
              className="mt-3 px-4 py-1.5 rounded-xl bg-red-500/10 hover:bg-red-500/20 text-red-400 text-sm font-medium transition-colors border border-red-500/20"
            >
              Retry
            </button>
          </div>
        </div>
      )}

      {/* KPI Cards */}
      {isLoading ? (
        <SkeletonKPIGrid count={6} />
      ) : data ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
          <KPICard
            icon={<Activity size={20} />}
            label="Latest AQI"
            value={formatAQI(data.kpis.latest_aqi)}
            subtitle={data.kpis.latest_date}
            accentColor={latestCat?.color}
            delay={0}
          />
          <KPICard
            icon={<TrendingUp size={20} />}
            label="Average AQI"
            value={formatAQI(data.kpis.avg_aqi)}
            subtitle="Historical mean"
            accentColor="#6366f1"
            delay={60}
          />
          <KPICard
            icon={<TrendingUp size={20} />}
            label="Maximum AQI"
            value={formatAQI(data.kpis.max_aqi)}
            subtitle="All-time high"
            accentColor="#ef4444"
            trend="up"
            trendValue="Peak"
            delay={120}
          />
          <KPICard
            icon={<TrendingDown size={20} />}
            label="Minimum AQI"
            value={formatAQI(data.kpis.min_aqi)}
            subtitle="All-time low"
            accentColor="#22c55e"
            trend="down"
            trendValue="Best"
            delay={180}
          />
          <KPICard
            icon={<Database size={20} />}
            label="Total Records"
            value={data.kpis.total_records.toLocaleString('en-IN')}
            subtitle="Daily observations"
            accentColor="#8b5cf6"
            delay={240}
          />
          <KPICard
            icon={<Calendar size={20} />}
            label="Date Range"
            value={data.kpis.date_range}
            subtitle="Full historical period"
            accentColor="#06b6d4"
            delay={300}
          />
        </div>
      ) : null}

      {/* AQI Trend Chart */}
      {isLoading ? (
        <SkeletonChart height={380} />
      ) : data ? (
        <Card
          title="Historical AQI Trend"
          subtitle="Daily air quality index readings over time"
          padding={false}
          hover={false}
        >
          {/* Time range tabs */}
          <div className="flex items-center gap-2 px-5 pb-4 pt-5">
            <span className="text-xs font-medium mr-2" style={{ color: 'var(--text-muted)' }}>
              Range:
            </span>
            {(['1Y', '3Y', 'All'] as TimeRange[]).map((r) => (
              <button
                key={r}
                onClick={() => setTimeRange(r)}
                className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all duration-200 ${
                  timeRange === r
                    ? 'bg-indigo-500 text-white shadow-glow-indigo'
                    : 'bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20'
                }`}
              >
                {r}
              </button>
            ))}
            <span className="ml-auto text-xs" style={{ color: 'var(--text-muted)' }}>
              {filteredTrend.length} data points
            </span>
          </div>
          <div className="px-2 pb-4">
            <ErrorBoundary>
              <AQITrendChart data={filteredTrend} height={340} />
            </ErrorBoundary>
          </div>
        </Card>
      ) : null}

      {/* Monthly + Annual charts */}
      {isLoading ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonChart height={320} />
          <SkeletonChart height={320} />
        </div>
      ) : data ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Monthly Bar Chart */}
          <Card
            title="Monthly Average AQI"
            subtitle="Average AQI by month across all years"
            hover={false}
          >
            <ErrorBoundary>
              <MonthlyBarChart data={data.monthly_data} height={260} />
            </ErrorBoundary>
          </Card>

          {/* Annual chart */}
          <Card
            title="Annual AQI Overview"
            subtitle="Year-by-year average air quality"
            hover={false}
          >
            <ErrorBoundary>
              <AnnualChart data={data.annual_data} />
            </ErrorBoundary>
          </Card>
        </div>
      ) : null}
    </div>
  )
}

// ─── Annual AQI inline chart ──────────────────────────────────
function AnnualChart({ data }: { data: { year: number; avg_aqi: number; max_aqi: number; min_aqi: number }[] }) {
  function CustomTooltip({ active, payload, label }: any) {
    if (!active || !payload?.length) return null
    const avg = payload.find((p: any) => p.dataKey === 'avg_aqi')?.value
    const max = payload.find((p: any) => p.dataKey === 'max_aqi')?.value
    const min = payload.find((p: any) => p.dataKey === 'min_aqi')?.value
    return (
      <div
        className="rounded-xl border p-3 text-sm"
        style={{
          background: 'var(--bg-card)',
          borderColor: 'var(--border-color)',
          boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
        }}
      >
        <p className="font-semibold mb-2" style={{ color: 'var(--text-primary)' }}>{label}</p>
        <div className="space-y-1 text-xs">
          <div className="flex justify-between gap-4">
            <span style={{ color: 'var(--text-muted)' }}>Average:</span>
            <span className="font-bold text-indigo-400">{Math.round(avg)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span style={{ color: 'var(--text-muted)' }}>Max:</span>
            <span className="font-bold text-red-400">{Math.round(max)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span style={{ color: 'var(--text-muted)' }}>Min:</span>
            <span className="font-bold text-green-400">{Math.round(min)}</span>
          </div>
        </div>
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 5 }} barSize={28}>
        <defs>
          <linearGradient id="annualGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#6366f1" stopOpacity={0.9} />
            <stop offset="100%" stopColor="#8b5cf6" stopOpacity={0.6} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" vertical={false} />
        <XAxis dataKey="year" tick={{ fontSize: 11, fill: 'var(--chart-text)' }} tickLine={false} axisLine={false} />
        <YAxis tick={{ fontSize: 11, fill: 'var(--chart-text)' }} tickLine={false} axisLine={false} width={36} />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="avg_aqi" fill="url(#annualGrad)" radius={[6, 6, 0, 0]} isAnimationActive animationDuration={800} />
        <Bar dataKey="max_aqi" fill="#ef444440" radius={[4, 4, 0, 0]} isAnimationActive animationDuration={1000} />
        <Bar dataKey="min_aqi" fill="#22c55e40" radius={[4, 4, 0, 0]} isAnimationActive animationDuration={1200} />
      </BarChart>
    </ResponsiveContainer>
  )
}
