import { useState } from 'react'
import type { CorrelationCell } from '../../types'

interface CorrelationHeatmapProps {
  matrix: CorrelationCell[]
  columns: string[]
}

function getHeatColor(value: number): string {
  // Blue for negative, white for neutral, red for positive
  if (value > 0) {
    const intensity = Math.min(value, 1)
    const r = Math.round(239 - (239 - 99) * (1 - intensity))
    const g = Math.round(68 - (68 - 102) * (1 - intensity))
    const b = Math.round(68 - (68 - 241) * (1 - intensity))
    return `rgb(${r},${g},${b})`
  } else {
    const intensity = Math.min(Math.abs(value), 1)
    const r = Math.round(59 - (59 - 99) * (1 - intensity))
    const g = Math.round(130 - (130 - 102) * (1 - intensity))
    const b = Math.round(246 - (246 - 241) * (1 - intensity))
    return `rgb(${r},${g},${b})`
  }
}

export default function CorrelationHeatmap({ matrix, columns }: CorrelationHeatmapProps) {
  const [hovered, setHovered] = useState<{ row: string; col: string; val: number } | null>(null)

  const lookup: Record<string, number> = {}
  matrix.forEach((cell) => {
    lookup[`${cell.col1}||${cell.col2}`] = cell.value
    lookup[`${cell.col2}||${cell.col1}`] = cell.value
  })

  const getCorr = (a: string, b: string): number => {
    if (a === b) return 1
    return lookup[`${a}||${b}`] ?? 0
  }

  const cellSize = Math.min(64, Math.floor(560 / Math.max(columns.length, 1)))

  return (
    <div className="overflow-auto">
      <div className="inline-block min-w-full">
        {/* Column headers */}
        <div className="flex" style={{ marginLeft: 120 }}>
          {columns.map((col) => (
            <div
              key={col}
              className="flex-shrink-0 flex items-end justify-center pb-1"
              style={{ width: cellSize, height: 80 }}
            >
              <span
                className="text-[10px] font-medium origin-bottom-right"
                style={{
                  color: 'var(--text-muted)',
                  writingMode: 'vertical-rl',
                  transform: 'rotate(180deg)',
                  maxHeight: 72,
                  overflow: 'hidden',
                }}
              >
                {col}
              </span>
            </div>
          ))}
        </div>

        {/* Rows */}
        {columns.map((rowCol) => (
          <div key={rowCol} className="flex items-center">
            {/* Row label */}
            <div
              className="flex-shrink-0 flex items-center justify-end pr-2"
              style={{ width: 120 }}
            >
              <span
                className="text-[10px] font-medium truncate"
                style={{ color: 'var(--text-muted)' }}
              >
                {rowCol}
              </span>
            </div>

            {/* Cells */}
            {columns.map((colCol) => {
              const val = getCorr(rowCol, colCol)
              const bg = getHeatColor(val)
              const isHovered = hovered?.row === rowCol && hovered?.col === colCol
              const textColor = Math.abs(val) > 0.5 ? '#fff' : 'rgba(0,0,0,0.7)'

              return (
                <div
                  key={colCol}
                  className="flex-shrink-0 flex items-center justify-center transition-all duration-150 cursor-default"
                  style={{
                    width: cellSize,
                    height: cellSize,
                    background: bg,
                    opacity: isHovered ? 1 : 0.85,
                    transform: isHovered ? 'scale(1.15)' : 'scale(1)',
                    zIndex: isHovered ? 10 : 1,
                    position: 'relative',
                    border: isHovered ? '2px solid rgba(255,255,255,0.5)' : '1px solid rgba(0,0,0,0.1)',
                    borderRadius: 4,
                    margin: 1,
                  }}
                  onMouseEnter={() => setHovered({ row: rowCol, col: colCol, val })}
                  onMouseLeave={() => setHovered(null)}
                  title={`${rowCol} ↔ ${colCol}: ${val.toFixed(3)}`}
                >
                  <span
                    className="text-[9px] font-bold select-none"
                    style={{ color: textColor }}
                  >
                    {val.toFixed(2)}
                  </span>
                </div>
              )
            })}
          </div>
        ))}

        {/* Hover info */}
        {hovered && (
          <div
            className="mt-3 p-2.5 rounded-xl border text-xs"
            style={{
              background: 'var(--bg-secondary)',
              borderColor: 'var(--border-color)',
              color: 'var(--text-secondary)',
            }}
          >
            <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>
              {hovered.row}
            </span>{' '}
            ↔{' '}
            <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>
              {hovered.col}
            </span>
            : correlation ={' '}
            <span
              className="font-bold"
              style={{
                color: hovered.val > 0 ? '#ef4444' : hovered.val < 0 ? '#3b82f6' : 'var(--text-muted)',
              }}
            >
              {hovered.val.toFixed(4)}
            </span>
          </div>
        )}

        {/* Color scale legend */}
        <div className="flex items-center gap-3 mt-4">
          <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
            −1.0
          </span>
          <div
            className="flex-1 h-3 rounded-full"
            style={{
              background: 'linear-gradient(to right, rgb(59,130,246), rgb(255,255,255), rgb(239,68,68))',
              maxWidth: 200,
            }}
          />
          <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
            +1.0
          </span>
          <span className="text-xs ml-2" style={{ color: 'var(--text-muted)' }}>
            (Blue = negative, Red = positive)
          </span>
        </div>
      </div>
    </div>
  )
}
