import React from 'react'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import clsx from 'clsx'

interface KPICardProps {
  icon: React.ReactNode
  label: string
  value: string | number
  subtitle?: string
  trend?: 'up' | 'down' | 'neutral'
  trendValue?: string
  accentColor?: string
  className?: string
  delay?: number
}

export default function KPICard({
  icon,
  label,
  value,
  subtitle,
  trend,
  trendValue,
  accentColor = '#6366f1',
  className,
  delay = 0,
}: KPICardProps) {
  const TrendIcon =
    trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus

  const trendColor =
    trend === 'up'
      ? 'text-emerald-400'
      : trend === 'down'
      ? 'text-red-400'
      : 'text-gray-400'

  return (
    <div
      className={clsx(
        'relative overflow-hidden rounded-2xl border p-5 transition-all duration-300',
        'hover:-translate-y-1 hover:scale-[1.02]',
        'animate-slide-up',
        className
      )}
      style={{
        background: 'var(--bg-card)',
        borderColor: 'var(--border-color)',
        boxShadow: 'var(--shadow-card)',
        animationDelay: `${delay}ms`,
        animationFillMode: 'both',
      }}
    >
      {/* Background accent glow */}
      <div
        className="absolute top-0 right-0 w-24 h-24 rounded-full blur-3xl opacity-10 pointer-events-none"
        style={{ background: accentColor, transform: 'translate(30%, -30%)' }}
      />

      {/* Top row: icon + trend */}
      <div className="flex items-start justify-between mb-3">
        <div
          className="flex items-center justify-center w-10 h-10 rounded-xl"
          style={{ background: `${accentColor}20`, color: accentColor }}
        >
          {icon}
        </div>
        {trend && trendValue && (
          <div
            className={clsx(
              'flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium',
              trendColor,
              trend === 'up'
                ? 'bg-emerald-500/10'
                : trend === 'down'
                ? 'bg-red-500/10'
                : 'bg-gray-500/10'
            )}
          >
            <TrendIcon size={12} />
            {trendValue}
          </div>
        )}
      </div>

      {/* Value */}
      <div
        className="text-2xl font-bold mb-1 animate-value"
        style={{ color: 'var(--text-primary)' }}
      >
        {value}
      </div>

      {/* Label */}
      <div className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
        {label}
      </div>

      {/* Subtitle */}
      {subtitle && (
        <div className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
          {subtitle}
        </div>
      )}
    </div>
  )
}
