import type { AQICategory } from '../types'

// ─── AQI Categories Constant ──────────────────────────────────
export const AQI_CATEGORIES: AQICategory[] = [
  {
    category: 'Good',
    range: '0–50',
    color: '#22c55e',
    bgClass: 'bg-green-500/20',
    textClass: 'text-green-400',
    borderClass: 'border-green-500/30',
    description: 'Air quality is satisfactory and poses little or no risk.',
  },
  {
    category: 'Satisfactory',
    range: '51–100',
    color: '#84cc16',
    bgClass: 'bg-lime-500/20',
    textClass: 'text-lime-400',
    borderClass: 'border-lime-500/30',
    description: 'Air quality is acceptable; minor concerns for sensitive groups.',
  },
  {
    category: 'Moderate',
    range: '101–200',
    color: '#f59e0b',
    bgClass: 'bg-amber-500/20',
    textClass: 'text-amber-400',
    borderClass: 'border-amber-500/30',
    description: 'Sensitive individuals may experience breathing discomfort.',
  },
  {
    category: 'Poor',
    range: '201–300',
    color: '#f97316',
    bgClass: 'bg-orange-500/20',
    textClass: 'text-orange-400',
    borderClass: 'border-orange-500/30',
    description: 'May cause breathing discomfort to most people on prolonged exposure.',
  },
  {
    category: 'Very Poor',
    range: '301–400',
    color: '#ef4444',
    bgClass: 'bg-red-500/20',
    textClass: 'text-red-400',
    borderClass: 'border-red-500/30',
    description: 'May cause respiratory illness on prolonged exposure.',
  },
  {
    category: 'Severe',
    range: '401+',
    color: '#7c3aed',
    bgClass: 'bg-violet-600/20',
    textClass: 'text-violet-400',
    borderClass: 'border-violet-500/30',
    description: 'Affects healthy people and seriously impacts those with existing diseases.',
  },
]

// ─── Get AQI Category ─────────────────────────────────────────
export function getAQICategory(aqi: number): AQICategory {
  if (aqi <= 50) return AQI_CATEGORIES[0]
  if (aqi <= 100) return AQI_CATEGORIES[1]
  if (aqi <= 200) return AQI_CATEGORIES[2]
  if (aqi <= 300) return AQI_CATEGORIES[3]
  if (aqi <= 400) return AQI_CATEGORIES[4]
  return AQI_CATEGORIES[5]
}

// ─── Get Category by Name ─────────────────────────────────────
export function getCategoryByName(categoryName: string): AQICategory {
  const normalized = categoryName?.trim().toLowerCase()
  const found = AQI_CATEGORIES.find(
    (c) => c.category.toLowerCase() === normalized
  )
  return found ?? AQI_CATEGORIES[2]
}

// ─── Format AQI ───────────────────────────────────────────────
export function formatAQI(n: number): string {
  return Math.round(n).toLocaleString('en-IN')
}

// ─── Get AQI Description ──────────────────────────────────────
export function getAQIDescription(category: string): string {
  const cat = getCategoryByName(category)
  return cat.description
}

// ─── AQI Color for Charts ─────────────────────────────────────
export function getAQIColor(aqi: number): string {
  const cat = getAQICategory(aqi)
  return cat.color
}

// ─── AQI Category Thresholds (for reference lines) ───────────
export const AQI_THRESHOLDS = [
  { value: 50, label: 'Good', color: '#22c55e' },
  { value: 100, label: 'Satisfactory', color: '#84cc16' },
  { value: 200, label: 'Moderate', color: '#f59e0b' },
  { value: 300, label: 'Poor', color: '#f97316' },
  { value: 400, label: 'Very Poor', color: '#ef4444' },
]
