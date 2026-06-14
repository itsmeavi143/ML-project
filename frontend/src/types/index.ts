// ============================================================
// AQI Platform — All TypeScript Interfaces (Matching Backend)
// ============================================================

// ─── Shared ───────────────────────────────────────────────
export interface AQICategoryInfo {
  category: string;
  color: string;
}

// ─── Dashboard ───────────────────────────────────────────────
export interface DashboardKPIs {
  latest_aqi: number;
  latest_date: string;
  latest_category: string;
  latest_color: string;
  avg_aqi: number;
  max_aqi: number;
  max_aqi_date: string;
  min_aqi: number;
  min_aqi_date: string;
  total_records: number;
  date_range: string;
  yoy_change: number | null;
}

export interface TrendDataPoint {
  date: string;
  aqi: number;
  category: string;
  color: string;
}

export interface MonthlyDataPoint {
  month: string;
  month_num: number;
  avg_aqi: number;
  max_aqi: number;
  min_aqi: number;
}

export interface AnnualDataPoint {
  year: number;
  avg_aqi: number;
  max_aqi: number;
  min_aqi: number;
}

export interface DashboardResponse {
  kpis: DashboardKPIs;
  trend_data: TrendDataPoint[];
  monthly_data: MonthlyDataPoint[];
  annual_data: AnnualDataPoint[];
}

// ─── Forecast ────────────────────────────────────────────────
export interface ForecastRequest {
  model: string;
  horizon: number;
}

export interface ForecastPoint {
  date: string;
  predicted_aqi: number;
  category: string;
  color: string;
  confidence_lower: number;
  confidence_upper: number;
}

export interface ModelAccuracy {
  mae: number | null;
  rmse: number | null;
  r2: number | null;
  mape: number | null;
}

export interface ForecastResponse {
  model: string;
  display_name: string;
  horizon: number;
  predictions: ForecastPoint[];
  confidence_score: number;
  model_accuracy: ModelAccuracy;
}

// ─── Model Comparison ────────────────────────────────────────
export interface FeatureImportanceItem {
  feature: string;
  importance: number;
}

export interface ModelMetricsRow {
  model: string;
  display_name: string;
  mae: number | null;
  rmse: number | null;
  r2: number | null;
  mape: number | null;
  training_time: number | null;
  feature_importance: Record<string, number> | null;
}

export interface ComparisonChartData {
  labels: string[];
  mae: (number | null)[];
  rmse: (number | null)[];
  r2: (number | null)[];
  mape: (number | null)[];
}

export interface ComparisonResponse {
  metrics: ModelMetricsRow[];
  best_model_mae: string | null;
  best_model_r2: string | null;
  worst_model_mae: string | null;
  chart_data: ComparisonChartData;
}

// ─── Analytics ───────────────────────────────────────────────
export interface PollutantTrendPoint {
  date: string;
  value: number;
}

export interface CorrelationCell {
  col1: string;
  col2: string;
  value: number;
}

export interface SeasonStat {
  season: string;
  avg_aqi: number;
  max_aqi: number;
  min_aqi: number;
  count: number;
}

export interface YoYPoint {
  year: number;
  month: number;
  month_name: string;
  avg_aqi: number;
}

export interface AnalyticsResponse {
  historical_trend: TrendDataPoint[];
  pollutant_trends: Record<string, PollutantTrendPoint[]>;
  correlation_matrix: CorrelationCell[];
  seasonal_stats: SeasonStat[];
  yoy_data: YoYPoint[];
  monthly_pollutant_avg: Record<string, number[]>;
}

// ─── Dataset Explorer ────────────────────────────────────────────────────────
export interface ColumnStats {
  mean: number;
  median: number;
  std: number;
  min: number;
  max: number;
  q25: number;
  q75: number;
}

export interface DatasetRow {
  date: string;
  aqi: number;
  pm25: number;
  pm10: number;
  no2: number;
  so2: number;
  co: number;
  o3: number;
}

export interface DatasetResponse {
  total_rows: number;
  page: number;
  page_size: number;
  total_pages: number;
  statistics: Record<string, ColumnStats>;
  rows: DatasetRow[];
}

// ─── Models Info ─────────────────────────────────────────────────────────────
export interface ModelInfo {
  key: string;
  display_name: string;
  description: string;
  available: boolean;
  model_type: string;
  feature_importance: Record<string, number> | null;
}

// ─── AQI Category ────────────────────────────────────────────
export interface AQICategory {
  category: string;
  range: string;
  color: string;
  bgClass: string;
  textClass: string;
  borderClass: string;
  description: string;
}
