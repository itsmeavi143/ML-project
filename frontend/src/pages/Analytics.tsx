import React, { useState, useCallback, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getAnalytics } from '../api/client';
import { SkeletonChart } from '../components/ui/Skeleton';
import Card from '../components/ui/Card';
import AQITrendChart from '../components/charts/AQITrendChart';
import PollutantChart from '../components/charts/PollutantChart';
import CorrelationHeatmap from '../components/charts/CorrelationHeatmap';
import SeasonalChart from '../components/charts/SeasonalChart';
import YoYChart from '../components/charts/YoYChart';
import { CorrelationCell } from '../types';
import { AlertTriangle, TrendingUp, Wind, GitBranch, Sun, BarChart2 } from 'lucide-react';

const POLLUTANTS = ['PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3'];
const POLLUTANT_MAP: Record<string, string> = {
  'PM2.5': 'pm25',
  'PM10': 'pm10',
  'NO2': 'no2',
  'SO2': 'so2',
  'CO': 'co',
  'O3': 'o3'
};
const POLLUTANT_COLORS: Record<string, string> = {
  'PM2.5': '#ef4444', 'PM10': '#f97316', 'NO2': '#eab308',
  'SO2': '#84cc16', 'CO': '#06b6d4', 'O3': '#8b5cf6',
};
const SEASON_COLORS: Record<string, string> = {
  Winter: '#818cf8', Summer: '#fb923c', Monsoon: '#34d399', 'Post-Monsoon': '#fbbf24',
};

type Section = 'historical' | 'pollutants' | 'correlation' | 'seasonal' | 'yoy';

const SECTIONS: { id: Section; label: string; icon: React.ReactNode }[] = [
  { id: 'historical', label: 'Historical Trend', icon: <TrendingUp size={16} /> },
  { id: 'pollutants', label: 'Pollutant Analysis', icon: <Wind size={16} /> },
  { id: 'correlation', label: 'Correlation', icon: <GitBranch size={16} /> },
  { id: 'seasonal', label: 'Seasonal', icon: <Sun size={16} /> },
  { id: 'yoy', label: 'Year-over-Year', icon: <BarChart2 size={16} /> },
];

function TopCorrelations({ matrix }: { matrix: CorrelationCell[] }) {
  const pairs = matrix
    .filter(c => c.col1 !== c.col2 && c.col1 === 'AQI')
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value))
    .slice(0, 6);
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mt-4">
      {pairs.map(p => (
        <div key={p.col2}
          className="rounded-xl p-3 border border-[var(--border-color)] bg-[var(--bg-card)] flex flex-col gap-1">
          <div className="text-xs text-[var(--text-muted)]">AQI ↔ {p.col2}</div>
          <div className={`text-xl font-bold ${p.value > 0 ? 'text-rose-400' : 'text-blue-400'}`}>
            {p.value > 0 ? '+' : ''}{p.value.toFixed(3)}
          </div>
          <div className="w-full h-1.5 rounded-full bg-gray-700 overflow-hidden">
            <div
              className={`h-full rounded-full ${p.value > 0 ? 'bg-rose-400' : 'bg-blue-400'}`}
              style={{ width: `${Math.abs(p.value) * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

export default function Analytics() {
  const [activeSection, setActiveSection] = useState<Section>('historical');
  const [selectedPollutants, setSelectedPollutants] = useState<string[]>(['PM2.5', 'PM10']);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['analytics'],
    queryFn: getAnalytics,
    staleTime: 10 * 60 * 1000,
  });

  const togglePollutant = (p: string) => {
    setSelectedPollutants(prev =>
      prev.includes(p) ? prev.filter(x => x !== p) : [...prev, p]
    );
  };

  const mergedPollutantData = useMemo(() => {
    if (!data?.pollutant_trends) return [];
    const dateMap = new Map<string, any>();
    
    Object.entries(data.pollutant_trends).forEach(([p, points]) => {
      const pKey = POLLUTANT_MAP[p] || p.toLowerCase();
      points.forEach(pt => {
        if (!dateMap.has(pt.date)) dateMap.set(pt.date, { date: pt.date });
        dateMap.get(pt.date)[pKey] = pt.value;
      });
    });
    return Array.from(dateMap.values()).sort((a, b) => a.date.localeCompare(b.date));
  }, [data?.pollutant_trends]);

  return (
    <div className="min-h-screen bg-[var(--bg-primary)] pt-20 pb-12 px-4 md:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-[var(--text-primary)] mb-2">
            Advanced Analytics
          </h1>
          <p className="text-[var(--text-muted)]">
            Deep-dive into Bangalore AQI patterns — pollutants, correlations, seasons, and year-over-year trends.
          </p>
        </div>

        {/* Section Tabs */}
        <div className="flex flex-wrap gap-2 mb-8">
          {SECTIONS.map(s => (
            <button
              key={s.id}
              onClick={() => setActiveSection(s.id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200
                ${activeSection === s.id
                  ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/25'
                  : 'bg-[var(--bg-card)] text-[var(--text-secondary)] border border-[var(--border-color)] hover:border-indigo-500/50'
                }`}
            >
              {s.icon}
              {s.label}
            </button>
          ))}
        </div>

        {/* Error */}
        {error && (
          <div className="flex items-center gap-3 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 mb-6">
            <AlertTriangle size={20} />
            <span>Failed to load analytics data.</span>
            <button onClick={() => refetch()} className="ml-auto underline text-sm">Retry</button>
          </div>
        )}

        {/* ── Section A: Historical ─────────────────────────────────────────── */}
        {activeSection === 'historical' && (
          <Card title={`AQI Historical Trend (${data?.historical_trend?.[0]?.date?.slice(0,4) ?? '2019'}–${data?.historical_trend?.[data.historical_trend.length - 1]?.date?.slice(0,4) ?? 'Present'})`} subtitle="Monthly average AQI with category reference lines">
            {isLoading ? <SkeletonChart /> : data && (
              <AQITrendChart data={data.historical_trend} height={420} />
            )}
          </Card>
        )}

        {/* ── Section B: Pollutants ─────────────────────────────────────────── */}
        {activeSection === 'pollutants' && (
          <div className="space-y-6">
            {/* Multi-pollutant overlay */}
            <Card title="Pollutant Trend Overlay" subtitle="Select pollutants to compare over time">
              <div className="flex flex-wrap gap-2 mb-6">
                {POLLUTANTS.map(p => (
                  <button
                    key={p}
                    onClick={() => togglePollutant(p)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all
                      ${selectedPollutants.includes(p)
                        ? 'text-white border-transparent'
                        : 'bg-transparent text-[var(--text-muted)] border-[var(--border-color)] hover:border-gray-500'
                      }`}
                    style={selectedPollutants.includes(p)
                      ? { backgroundColor: POLLUTANT_COLORS[p], borderColor: POLLUTANT_COLORS[p] }
                      : {}}
                  >
                    {p}
                  </button>
                ))}
              </div>
              {isLoading ? <SkeletonChart /> : data && (
                <PollutantChart
                  data={mergedPollutantData as any}
                  pollutants={selectedPollutants.map(p => POLLUTANT_MAP[p])}
                  height={380}
                />
              )}
            </Card>

            {/* Individual mini charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {POLLUTANTS.map(p => (
                <Card key={p} title={p} subtitle="Monthly average">
                  {isLoading ? <SkeletonChart height={160} /> : data && (
                    <PollutantChart
                      data={mergedPollutantData as any}
                      pollutants={[POLLUTANT_MAP[p]]}
                      height={160}
                      compact
                    />
                  )}
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* ── Section C: Correlation ────────────────────────────────────────── */}
        {activeSection === 'correlation' && (
          <div className="space-y-6">
            <Card title="Correlation Matrix" subtitle="Pearson correlation between AQI and all pollutants">
              {isLoading ? <SkeletonChart height={360} /> : data && (
                <CorrelationHeatmap matrix={data.correlation_matrix} columns={['AQI', ...POLLUTANTS]} />
              )}
            </Card>
            <Card title="AQI Correlation Strengths" subtitle="How strongly each pollutant correlates with AQI">
              {data && <TopCorrelations matrix={data.correlation_matrix} />}
            </Card>
          </div>
        )}

        {/* ── Section D: Seasonal ───────────────────────────────────────────── */}
        {activeSection === 'seasonal' && (
          <div className="space-y-6">
            {/* Stat cards */}
            {!isLoading && data && (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {data.seasonal_stats.map(s => (
                  <div key={s.season}
                    className="rounded-2xl p-5 border border-[var(--border-color)] bg-[var(--bg-card)]"
                    style={{ borderColor: `${SEASON_COLORS[s.season]}40` }}>
                    <div className="text-sm font-semibold mb-1" style={{ color: SEASON_COLORS[s.season] }}>
                      {s.season}
                    </div>
                    <div className="text-3xl font-bold text-[var(--text-primary)] mb-1">
                      {s.avg_aqi}
                    </div>
                    <div className="text-xs text-[var(--text-muted)]">Avg AQI</div>
                    <div className="mt-3 flex gap-2 text-xs text-[var(--text-muted)]">
                      <span>Max: <span className="text-rose-400 font-medium">{s.max_aqi}</span></span>
                      <span>Min: <span className="text-emerald-400 font-medium">{s.min_aqi}</span></span>
                    </div>
                    <div className="text-xs text-[var(--text-muted)] mt-1">{s.count} days</div>
                  </div>
                ))}
              </div>
            )}
            <Card title="Seasonal AQI Distribution" subtitle="Avg / Max / Min per season">
              {isLoading ? <SkeletonChart /> : data && (
                <SeasonalChart data={data.seasonal_stats} />
              )}
            </Card>
          </div>
        )}

        {/* ── Section E: Year-over-Year ─────────────────────────────────────── */}
        {activeSection === 'yoy' && (
          <Card title="Year-over-Year AQI Comparison" subtitle={`Monthly AQI overlaid for all years in the dataset`}>
            {isLoading ? <SkeletonChart height={420} /> : data && (
              <YoYChart data={data.yoy_data} />
            )}
          </Card>
        )}
      </div>
    </div>
  );
}
