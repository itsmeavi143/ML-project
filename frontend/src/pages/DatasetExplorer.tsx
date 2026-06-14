import React, { useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getDataset } from '../api/client';
import { SkeletonTable } from '../components/ui/Skeleton';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { getAQICategory } from '../utils/aqi';
import { DatasetRow, ColumnStats } from '../types';
import {
  Search, Filter, ChevronUp, ChevronDown, ChevronLeft, ChevronRight,
  AlertTriangle, Database, X, CalendarDays, SlidersHorizontal,
} from 'lucide-react';

// Years present in the dataset (starting from 2022 based on API availability)
const CURRENT_YEAR = new Date().getFullYear();
const AVAILABLE_YEARS: number[] = Array.from(
  { length: CURRENT_YEAR - 2022 + 1 },
  (_, i) => 2022 + i
);

type SortKey = 'date' | 'aqi' | 'pm25' | 'pm10' | 'no2' | 'so2' | 'co' | 'o3';

const COLUMNS: { key: SortKey; label: string; unit?: string }[] = [
  { key: 'date', label: 'Date' },
  { key: 'aqi', label: 'AQI' },
  { key: 'pm25', label: 'PM2.5', unit: 'μg/m³' },
  { key: 'pm10', label: 'PM10', unit: 'μg/m³' },
  { key: 'no2', label: 'NO2', unit: 'μg/m³' },
  { key: 'so2', label: 'SO2', unit: 'μg/m³' },
  { key: 'co', label: 'CO', unit: 'mg/m³' },
  { key: 'o3', label: 'O3', unit: 'μg/m³' },
];

const STAT_COLS = ['AQI', 'PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3'];

function StatCard({ col, stats }: { col: string; stats: ColumnStats }) {
  const range = stats.max - stats.min;
  const meanPct = range > 0 ? ((stats.mean - stats.min) / range) * 100 : 50;
  return (
    <div className="rounded-2xl p-4 bg-[var(--bg-card)] border border-[var(--border-color)] hover:border-indigo-500/40 transition-all">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm font-bold text-[var(--text-primary)]">{col}</span>
        <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400">
          σ {stats.std.toFixed(2)}
        </span>
      </div>
      <div className="text-2xl font-bold text-[var(--text-primary)] mb-1">{stats.mean.toFixed(1)}</div>
      <div className="text-xs text-[var(--text-muted)] mb-3">Mean</div>
      {/* Range bar */}
      <div className="relative h-1.5 bg-gray-700 rounded-full mb-2">
        <div
          className="absolute h-3 w-0.5 bg-indigo-400 rounded-full top-1/2 -translate-y-1/2"
          style={{ left: `${meanPct}%` }}
        />
        <div className="absolute inset-0 rounded-full bg-gradient-to-r from-emerald-500/30 to-rose-500/30" />
      </div>
      <div className="flex justify-between text-xs text-[var(--text-muted)]">
        <span className="text-emerald-400">{stats.min.toFixed(1)}</span>
        <span>Median: {stats.median.toFixed(1)}</span>
        <span className="text-rose-400">{stats.max.toFixed(1)}</span>
      </div>
    </div>
  );
}

function SortIcon({ col, sortBy, sortOrder }: { col: SortKey; sortBy: SortKey; sortOrder: 'asc' | 'desc' }) {
  if (sortBy !== col) return <ChevronUp size={12} className="opacity-30" />;
  return sortOrder === 'asc' ? <ChevronUp size={12} className="text-indigo-400" /> : <ChevronDown size={12} className="text-indigo-400" />;
}

export default function DatasetExplorer() {
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState<SortKey>('date');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');
  // Committed filter state (triggers query)
  const [appliedYear, setAppliedYear] = useState<number | null>(null);
  const [appliedAqiMin, setAppliedAqiMin] = useState<string>('');
  const [appliedAqiMax, setAppliedAqiMax] = useState<string>('');
  // Draft state (what user is typing)
  const [draftYear, setDraftYear] = useState<string>('');
  const [draftAqiMin, setDraftAqiMin] = useState<string>('');
  const [draftAqiMax, setDraftAqiMax] = useState<string>('');

  const PAGE_SIZE = 50;

  const hasActiveFilters = appliedYear !== null || appliedAqiMin !== '' || appliedAqiMax !== '';

  const { data, isLoading, error } = useQuery({
    queryKey: ['dataset', page, sortBy, sortOrder, appliedYear, appliedAqiMin, appliedAqiMax],
    queryFn: () => getDataset({
      page,
      page_size: PAGE_SIZE,
      sort_by: sortBy,
      sort_dir: sortOrder,
      year: appliedYear ?? undefined,
      aqi_min: appliedAqiMin ? parseFloat(appliedAqiMin) : undefined,
      aqi_max: appliedAqiMax ? parseFloat(appliedAqiMax) : undefined,
    }),
    staleTime: 5 * 60 * 1000,
  });

  const handleSort = (col: SortKey) => {
    if (sortBy === col) {
      setSortOrder(o => o === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(col);
      setSortOrder('asc');
    }
    setPage(1);
  };

  const applyFilters = useCallback(() => {
    setAppliedYear(draftYear ? parseInt(draftYear) : null);
    setAppliedAqiMin(draftAqiMin);
    setAppliedAqiMax(draftAqiMax);
    setPage(1);
  }, [draftYear, draftAqiMin, draftAqiMax]);

  const clearFilters = () => {
    setDraftYear('');
    setDraftAqiMin('');
    setDraftAqiMax('');
    setAppliedYear(null);
    setAppliedAqiMin('');
    setAppliedAqiMax('');
    setPage(1);
  };

  return (
    <div className="min-h-screen bg-[var(--bg-primary)] pt-20 pb-12 px-4 md:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <Database size={28} className="text-indigo-400" />
            <h1 className="text-3xl font-bold text-[var(--text-primary)]">Dataset Explorer</h1>
          </div>
          <p className="text-[var(--text-muted)]">
            Browse, search, and filter the complete Bangalore AQI dataset — updated to today.
          </p>
        </div>

        {/* Statistics */}
        {data && (
          <div className="mb-8">
            <h2 className="text-lg font-semibold text-[var(--text-primary)] mb-4">Column Statistics</h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3">
              {STAT_COLS.map(col => (
                data.statistics[col] && (
                  <StatCard key={col} col={col} stats={data.statistics[col]} />
                )
              ))}
            </div>
          </div>
        )}

        {/* Filters */}
        <Card className="mb-6">
          <div className="flex items-center gap-2 mb-4">
            <SlidersHorizontal size={16} className="text-indigo-400" />
            <span className="text-sm font-semibold text-[var(--text-primary)]">Filter & Search</span>
            {hasActiveFilters && (
              <span className="ml-1 px-2 py-0.5 text-xs rounded-full bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
                Active
              </span>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
            {/* Year Dropdown */}
            <div>
              <label className="text-xs font-medium text-[var(--text-muted)] mb-1.5 flex items-center gap-1.5 block">
                <CalendarDays size={12} /> Year
              </label>
              <select
                value={draftYear}
                onChange={e => setDraftYear(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500/30 transition-colors appearance-none cursor-pointer"
              >
                <option value="">All Years</option>
                {AVAILABLE_YEARS.map(y => (
                  <option key={y} value={y}>{y}</option>
                ))}
              </select>
            </div>

            {/* AQI Min */}
            <div>
              <label className="text-xs font-medium text-[var(--text-muted)] mb-1.5 block">
                AQI Min
              </label>
              <div className="relative">
                <input
                  type="number"
                  min={0}
                  max={500}
                  value={draftAqiMin}
                  onChange={e => setDraftAqiMin(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && applyFilters()}
                  placeholder="0"
                  className="w-full px-3 py-2 rounded-xl bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500/30 transition-colors"
                />
              </div>
            </div>

            {/* AQI Max */}
            <div>
              <label className="text-xs font-medium text-[var(--text-muted)] mb-1.5 block">
                AQI Max
              </label>
              <div className="relative">
                <input
                  type="number"
                  min={0}
                  max={500}
                  value={draftAqiMax}
                  onChange={e => setDraftAqiMax(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && applyFilters()}
                  placeholder="500"
                  className="w-full px-3 py-2 rounded-xl bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500/30 transition-colors"
                />
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex gap-2">
              <button
                onClick={applyFilters}
                className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-sm font-medium transition-all shadow-lg shadow-indigo-500/20 hover:shadow-indigo-500/30"
              >
                <Search size={14} />
                Apply
              </button>
              {hasActiveFilters && (
                <button
                  onClick={clearFilters}
                  className="flex items-center justify-center gap-1.5 px-3 py-2 bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-muted)] hover:text-rose-400 hover:border-rose-500/40 rounded-xl text-sm transition-all"
                  title="Clear all filters"
                >
                  <X size={14} />
                </button>
              )}
            </div>
          </div>

          {/* Active filter chips */}
          {hasActiveFilters && (
            <div className="flex flex-wrap gap-2 mt-4 pt-4 border-t border-[var(--border-color)]">
              <span className="text-xs text-[var(--text-muted)] mr-1 self-center">Filters:</span>
              {appliedYear && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-indigo-500/15 text-indigo-300 border border-indigo-500/25">
                  <CalendarDays size={11} /> Year: {appliedYear}
                  <button onClick={() => { setDraftYear(''); setAppliedYear(null); setPage(1); }} className="ml-0.5 hover:text-rose-400 transition-colors"><X size={10} /></button>
                </span>
              )}
              {appliedAqiMin && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-500/25">
                  AQI ≥ {appliedAqiMin}
                  <button onClick={() => { setDraftAqiMin(''); setAppliedAqiMin(''); setPage(1); }} className="ml-0.5 hover:text-rose-400 transition-colors"><X size={10} /></button>
                </span>
              )}
              {appliedAqiMax && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-rose-500/15 text-rose-300 border border-rose-500/25">
                  AQI ≤ {appliedAqiMax}
                  <button onClick={() => { setDraftAqiMax(''); setAppliedAqiMax(''); setPage(1); }} className="ml-0.5 hover:text-rose-400 transition-colors"><X size={10} /></button>
                </span>
              )}
            </div>
          )}

          {/* Summary row */}
          {data && (
            <div className="flex items-center justify-between mt-4 pt-4 border-t border-[var(--border-color)]">
              <span className="text-sm text-[var(--text-muted)]">
                Showing <span className="text-[var(--text-primary)] font-medium">{((page - 1) * PAGE_SIZE) + 1}–{Math.min(page * PAGE_SIZE, data.total_rows)}</span> of <span className="text-[var(--text-primary)] font-medium">{data.total_rows.toLocaleString()}</span> rows
                {hasActiveFilters && <span className="text-indigo-400 ml-2">(filtered)</span>}
              </span>
              <Filter size={14} className="text-[var(--text-muted)]" />
            </div>
          )}
        </Card>

        {/* Error */}
        {error && (
          <div className="flex items-center gap-3 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 mb-6">
            <AlertTriangle size={20} />
            <span>Failed to load dataset.</span>
          </div>
        )}

        {/* Table */}
        <div className="rounded-2xl border border-[var(--border-color)] overflow-hidden bg-[var(--bg-card)]">
          <div className="overflow-x-auto">
            {isLoading ? (
              <SkeletonTable rows={15} cols={8} />
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-[var(--border-color)] bg-[var(--bg-secondary)]">
                    {COLUMNS.map(col => (
                      <th
                        key={col.key}
                        onClick={() => handleSort(col.key)}
                        className="px-4 py-3 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider cursor-pointer hover:text-[var(--text-primary)] select-none whitespace-nowrap"
                      >
                        <div className="flex items-center gap-1.5">
                          {col.label}
                          {col.unit && <span className="font-normal opacity-60">({col.unit})</span>}
                          <SortIcon col={col.key} sortBy={sortBy} sortOrder={sortOrder} />
                        </div>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border-color)]">
                  {data?.rows.map((row: DatasetRow, i: number) => {
                    const cat = getAQICategory(row.aqi);
                    return (
                      <tr
                        key={row.date}
                        className={`transition-colors hover:bg-[var(--bg-secondary)] ${i % 2 === 0 ? '' : 'bg-white/[0.01]'}`}
                      >
                        <td className="px-4 py-2.5 font-mono text-xs text-[var(--text-secondary)]">{row.date}</td>
                        <td className="px-4 py-2.5">
                          <div className="flex items-center gap-2">
                            <span className="font-bold" style={{ color: cat.color }}>{row.aqi}</span>
                            <Badge category={cat.category} size="sm" />
                          </div>
                        </td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.pm25}</td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.pm10}</td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.no2}</td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.so2}</td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.co}</td>
                        <td className="px-4 py-2.5 text-[var(--text-secondary)]">{row.o3}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>

          {/* Pagination */}
          {data && data.total_pages > 1 && (
            <div className="flex items-center justify-between px-4 py-3 border-t border-[var(--border-color)] bg-[var(--bg-secondary)]">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm disabled:opacity-40 disabled:cursor-not-allowed hover:bg-[var(--bg-card)] text-[var(--text-secondary)] transition-colors"
              >
                <ChevronLeft size={16} /> Previous
              </button>
              <span className="text-sm text-[var(--text-muted)]">
                Page <span className="text-[var(--text-primary)] font-medium">{page}</span> of <span className="text-[var(--text-primary)] font-medium">{data.total_pages}</span>
              </span>
              <button
                onClick={() => setPage(p => Math.min(data.total_pages, p + 1))}
                disabled={page === data.total_pages}
                className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm disabled:opacity-40 disabled:cursor-not-allowed hover:bg-[var(--bg-card)] text-[var(--text-secondary)] transition-colors"
              >
                Next <ChevronRight size={16} />
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
