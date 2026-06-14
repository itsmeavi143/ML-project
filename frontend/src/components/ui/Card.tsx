import React from 'react'
import clsx from 'clsx'

interface CardProps {
  children: React.ReactNode
  className?: string
  title?: string
  subtitle?: string
  variant?: 'default' | 'glass' | 'gradient'
  hover?: boolean
  padding?: boolean
}

export default function Card({
  children,
  className,
  title,
  subtitle,
  variant = 'default',
  hover = true,
  padding = true,
}: CardProps) {
  return (
    <div
      className={clsx(
        'rounded-2xl border transition-all duration-300',
        hover && 'hover:-translate-y-0.5 hover:scale-[1.005] cursor-default',
        variant === 'glass' && 'glass',
        variant === 'gradient' && 'bg-gradient-to-br from-indigo-500/10 to-violet-500/10',
        variant === 'default' && 'card-base',
        padding && 'p-5',
        className
      )}
      style={
        variant === 'default'
          ? {
              background: 'var(--bg-card)',
              borderColor: 'var(--border-color)',
              boxShadow: 'var(--shadow-card)',
            }
          : undefined
      }
    >
      {(title || subtitle) && (
        <div className={clsx('mb-4', padding ? '' : 'px-5 pt-5')}>
          {title && (
            <h3
              className="text-base font-semibold"
              style={{ color: 'var(--text-primary)' }}
            >
              {title}
            </h3>
          )}
          {subtitle && (
            <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
              {subtitle}
            </p>
          )}
        </div>
      )}
      {children}
    </div>
  )
}
