import { getCategoryByName } from '../../utils/aqi'
import clsx from 'clsx'

interface BadgeProps {
  category: string
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

export default function Badge({ category, size = 'md', className }: BadgeProps) {
  const cat = getCategoryByName(category)

  const sizeClasses = {
    sm: 'px-2 py-0.5 text-[10px]',
    md: 'px-2.5 py-0.5 text-xs',
    lg: 'px-3 py-1 text-sm',
  }

  return (
    <span
      className={clsx(
        'inline-flex items-center gap-1 rounded-full font-semibold border',
        cat.bgClass,
        cat.textClass,
        cat.borderClass,
        sizeClasses[size],
        className
      )}
    >
      <span
        className="w-1.5 h-1.5 rounded-full flex-shrink-0"
        style={{ background: cat.color }}
      />
      {category}
    </span>
  )
}
