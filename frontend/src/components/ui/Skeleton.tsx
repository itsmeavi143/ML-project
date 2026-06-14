import React from 'react'
import clsx from 'clsx'

// ─── Base Skeleton ────────────────────────────────────────────
function SkeletonBase({ className, style }: { className?: string; style?: React.CSSProperties }) {
  return (
    <div
      className={clsx('skeleton rounded-xl', className)}
      style={{ minHeight: '1rem', ...style }}
    />
  )
}

// ─── Skeleton Card ────────────────────────────────────────────
export function SkeletonCard({ className }: { className?: string }) {
  return (
    <div
      className={clsx('rounded-2xl border p-5 space-y-3', className)}
      style={{ background: 'var(--bg-card)', borderColor: 'var(--border-color)' }}
    >
      <div className="flex items-start justify-between">
        <SkeletonBase className="w-10 h-10 rounded-xl" />
        <SkeletonBase className="w-16 h-6 rounded-lg" />
      </div>
      <SkeletonBase className="w-24 h-8 rounded-lg" />
      <SkeletonBase className="w-32 h-4 rounded" />
      <SkeletonBase className="w-20 h-3 rounded" />
    </div>
  )
}

// ─── Skeleton Chart ───────────────────────────────────────────
export function SkeletonChart({
  height = 300,
  className,
}: {
  height?: number
  className?: string
}) {
  return (
    <div
      className={clsx('rounded-2xl border p-5', className)}
      style={{ background: 'var(--bg-card)', borderColor: 'var(--border-color)' }}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="space-y-1.5">
          <SkeletonBase className="w-40 h-5 rounded" />
          <SkeletonBase className="w-28 h-3 rounded" />
        </div>
        <SkeletonBase className="w-24 h-8 rounded-xl" />
      </div>
      {/* Chart bars */}
      <div
        className="flex items-end gap-2 px-4"
        style={{ height }}
      >
        {Array.from({ length: 12 }).map((_, i) => (
          <div key={i} className="flex-1 flex flex-col justify-end">
            <SkeletonBase
              className="w-full rounded-t-lg"
              style={{ height: `${20 + Math.random() * 60}%` } as React.CSSProperties}
            />
          </div>
        ))}
      </div>
    </div>
  )
}

// ─── Skeleton Table ───────────────────────────────────────────
export function SkeletonTable({
  rows = 6,
  cols = 5,
  className,
}: {
  rows?: number
  cols?: number
  className?: string
}) {
  return (
    <div
      className={clsx('rounded-2xl border overflow-hidden', className)}
      style={{ background: 'var(--bg-card)', borderColor: 'var(--border-color)' }}
    >
      {/* Table header */}
      <div
        className="px-5 py-3 border-b grid gap-4"
        style={{
          borderColor: 'var(--border-color)',
          gridTemplateColumns: `repeat(${cols}, 1fr)`,
        }}
      >
        {Array.from({ length: cols }).map((_, i) => (
          <SkeletonBase key={i} className="h-4 rounded" />
        ))}
      </div>
      {/* Rows */}
      {Array.from({ length: rows }).map((_, ri) => (
        <div
          key={ri}
          className="px-5 py-3 border-b grid gap-4"
          style={{
            borderColor: 'var(--border-color)',
            gridTemplateColumns: `repeat(${cols}, 1fr)`,
          }}
        >
          {Array.from({ length: cols }).map((_, ci) => (
            <SkeletonBase
              key={ci}
              className="h-4 rounded"
              style={{ width: ci === 0 ? '70%' : '60%' } as React.CSSProperties}
            />
          ))}
        </div>
      ))}
    </div>
  )
}

// ─── Skeleton KPI Grid ────────────────────────────────────────
export function SkeletonKPIGrid({ count = 6 }: { count?: number }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <SkeletonCard key={i} />
      ))}
    </div>
  )
}

export default SkeletonBase
