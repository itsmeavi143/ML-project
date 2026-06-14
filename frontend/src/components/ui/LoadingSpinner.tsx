import clsx from 'clsx'

interface LoadingSpinnerProps {
  label?: string
  size?: 'sm' | 'md' | 'lg'
  className?: string
  fullPage?: boolean
}

export default function LoadingSpinner({
  label,
  size = 'md',
  className,
  fullPage = false,
}: LoadingSpinnerProps) {
  const sizeMap = {
    sm: { outer: 'w-6 h-6', inner: 'w-4 h-4', text: 'text-xs' },
    md: { outer: 'w-10 h-10', inner: 'w-6 h-6', text: 'text-sm' },
    lg: { outer: 'w-16 h-16', inner: 'w-10 h-10', text: 'text-base' },
  }

  const s = sizeMap[size]

  const spinner = (
    <div className={clsx('flex flex-col items-center justify-center gap-3', className)}>
      <div className={clsx('relative', s.outer)}>
        {/* Outer ring */}
        <div
          className={clsx(
            'absolute inset-0 rounded-full border-2 border-indigo-500/20'
          )}
        />
        {/* Spinning arc */}
        <div
          className={clsx(
            'absolute inset-0 rounded-full border-2 border-transparent border-t-indigo-500',
            'animate-spin'
          )}
        />
        {/* Inner pulse */}
        <div
          className={clsx(
            'absolute inset-1.5 rounded-full border border-violet-500/30 animate-pulse'
          )}
        />
      </div>
      {label && (
        <p className={clsx(s.text, 'font-medium animate-pulse')} style={{ color: 'var(--text-muted)' }}>
          {label}
        </p>
      )}
    </div>
  )

  if (fullPage) {
    return (
      <div className="fixed inset-0 flex items-center justify-center z-50" style={{ background: 'var(--bg-primary)' }}>
        {spinner}
      </div>
    )
  }

  return spinner
}
