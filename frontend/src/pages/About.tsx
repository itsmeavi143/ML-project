import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { getModels, getDashboard } from '../api/client';
import {
  Leaf, Database, Cpu, BarChart2, GitBranch, Zap,
  Brain, TrendingUp, FlaskConical, CheckCircle2, Info
} from 'lucide-react';

const MODEL_ICONS: Record<string, React.ReactNode> = {
  linear: <TrendingUp size={22} className="text-blue-400" />,
  random_forest: <GitBranch size={22} className="text-emerald-400" />,
  xgboost: <Zap size={22} className="text-amber-400" />,
  svr: <CheckCircle2 size={22} className="text-pink-400" />,
  lstm: <Brain size={22} className="text-rose-400" />,
  ensemble: <Cpu size={22} className="text-indigo-400" />,
};

const MODEL_TYPE_COLORS: Record<string, string> = {
  linear: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
  tree_ensemble: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
  gradient_boosting: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
  time_series: 'bg-violet-500/10 text-violet-400 border-violet-500/20',
  support_vector: 'bg-pink-500/10 text-pink-400 border-pink-500/20',
  deep_learning: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
  ensemble: 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20',
};

const PIPELINE_STEPS = [
  { step: '01', title: 'Data Ingestion', desc: 'Load the Bangalore AQI CSV (auto-detected). Validate schema, parse dates, ensure no missing values.' },
  { step: '02', title: 'Feature Engineering', desc: 'Generate 22+ features: AQI lags (1/3/7/14/30 days), rolling means (7/14/30 days), rolling std, pollutant lags, and calendar features (month, season, year, day-of-week).' },
  { step: '03', title: 'Train-Test Split', desc: 'Time-based 80/20 split (no shuffling). Training: older 80% of data, Test: most recent 20%. This prevents data leakage for proper time-series evaluation.' },
  { step: '04', title: 'Model Training', desc: 'Train 5 ML models. Random Forest uses RandomizedSearchCV. XGBoost uses early stopping on the validation set. LSTM uses sliding windows of 30 days.' },
  { step: '05', title: 'Evaluation', desc: 'Compute MAE, RMSE, R², MAPE on the held-out test set. Results persisted to SQLite for fast retrieval.' },
  { step: '06', title: 'Forecast Generation', desc: 'Auto-regressive multi-step forecasting. For each future day, compute features from the combination of real + previously predicted values. CI = ±1.96 × residual std.' },
];

const FEATURE_GROUPS = [
  { group: 'AQI Lags', features: ['AQI_lag_1', 'AQI_lag_3', 'AQI_lag_7', 'AQI_lag_14', 'AQI_lag_30'] },
  { group: 'Rolling Mean', features: ['AQI_rolling_mean_7', 'AQI_rolling_mean_14', 'AQI_rolling_mean_30'] },
  { group: 'Rolling Std', features: ['AQI_rolling_std_7', 'AQI_rolling_std_30'] },
  { group: 'Pollutant Lags', features: ['PM2.5_lag_1', 'PM10_lag_1', 'NO2_lag_1', 'SO2_lag_1', 'CO_lag_1', 'O3_lag_1'] },
  { group: 'Calendar', features: ['month', 'quarter', 'day_of_week', 'week_of_year', 'year', 'season'] },
];

export default function About() {
  const { data: models } = useQuery({
    queryKey: ['models'],
    queryFn: getModels,
    staleTime: 30 * 60 * 1000,
  });
  const { data: dashboard } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
    staleTime: 30 * 60 * 1000,
  });

  const totalRows = dashboard?.kpis?.total_records?.toLocaleString() ?? '...';
  const dateRange = dashboard?.kpis?.date_range
    ? dashboard.kpis.date_range.replace(' –', ' –').split('–').map((s: string) => s.trim())
    : null;
  const startYear = dateRange ? new Date(dateRange[0]).getFullYear() : new Date().getFullYear() - 5;
  const endYear   = dateRange ? new Date(dateRange[1]).getFullYear() : new Date().getFullYear();
  const yearSpan  = dateRange ? `${startYear} – ${endYear}` : '5 Years Historical';

  return (
    <div className="min-h-screen bg-[var(--bg-primary)] pt-20 pb-16 px-4 md:px-8">
      <div className="max-w-5xl mx-auto space-y-16">

        {/* ── Hero ────────────────────────────────────────────────────────── */}
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-indigo-600/20 border border-indigo-500/30 mb-6">
            <Leaf size={32} className="text-indigo-400" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold text-[var(--text-primary)] mb-4">
            Bangalore AQI
            <span className="block bg-gradient-to-r from-indigo-400 to-violet-400 bg-clip-text text-transparent">
              Forecasting Platform
            </span>
          </h1>
          <p className="text-lg text-[var(--text-muted)] max-w-2xl mx-auto">
            A professional machine learning platform for forecasting Bangalore's Air Quality Index
            using up to 5 years of daily environmental data and 5 state-of-the-art ML models.
          </p>
          {/* Dataset stats pills */}
          <div className="flex flex-wrap justify-center gap-3 mt-8">
            {[
              { label: `${totalRows} Daily Observations`, color: 'indigo' },
              { label: yearSpan, color: 'violet' },
              { label: '8 Environmental Features', color: 'blue' },
              { label: '5 ML Models', color: 'emerald' },
            ].map(s => (
              <span key={s.label}
                className={`px-4 py-2 rounded-full text-sm font-medium bg-${s.color}-500/10 text-${s.color}-400 border border-${s.color}-500/20`}>
                {s.label}
              </span>
            ))}
          </div>
        </div>

        {/* ── Project Goal ────────────────────────────────────────────────── */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <Info size={22} className="text-indigo-400" />
            <h2 className="text-2xl font-bold text-[var(--text-primary)]">Project Goal</h2>
          </div>
          <div className="rounded-2xl p-6 bg-gradient-to-br from-indigo-500/10 to-violet-500/5 border border-indigo-500/20">
            <p className="text-[var(--text-secondary)] leading-relaxed">
              This platform demonstrates a complete <strong className="text-[var(--text-primary)]">end-to-end ML forecasting pipeline</strong>:
              from raw time-series data ingestion through feature engineering, model training, evaluation, and
              real-time multi-day forecasting with confidence intervals. It serves as both a practical environmental
              intelligence tool and a showcase of modern MLOps-oriented architecture.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
              {[
                { icon: <Database size={18} />, title: 'Data Engineering', desc: 'Automated CSV ingestion, caching, and feature pipeline' },
                { icon: <FlaskConical size={18} />, title: 'ML Research', desc: 'Compare 5 algorithms with rigorous evaluation metrics' },
                { icon: <Zap size={18} />, title: 'Production Ready', desc: 'FastAPI backend, model persistence, REST API' },
              ].map(item => (
                <div key={item.title} className="flex gap-3">
                  <div className="text-indigo-400 mt-0.5 flex-shrink-0">{item.icon}</div>
                  <div>
                    <div className="font-semibold text-[var(--text-primary)] text-sm mb-1">{item.title}</div>
                    <div className="text-xs text-[var(--text-muted)]">{item.desc}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* ── Dataset Info ────────────────────────────────────────────────── */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <Database size={22} className="text-emerald-400" />
            <h2 className="text-2xl font-bold text-[var(--text-primary)]">Dataset</h2>
          </div>
          <div className="rounded-2xl border border-[var(--border-color)] bg-[var(--bg-card)] overflow-hidden">
            <div className="px-6 py-4 border-b border-[var(--border-color)] bg-[var(--bg-secondary)]">
              <div className="font-mono text-sm text-indigo-400">Bangalore_Real_AQI.csv</div>
            </div>
            <div className="p-6 grid grid-cols-2 md:grid-cols-4 gap-6">
              {[
                { label: 'Total Rows', value: totalRows },
                { label: 'Date Range', value: yearSpan },
                { label: 'Frequency', value: 'Daily' },
                { label: 'Missing Values', value: 'None' },
              ].map(s => (
                <div key={s.label}>
                  <div className="text-xs text-[var(--text-muted)] mb-1">{s.label}</div>
                  <div className="text-xl font-bold text-[var(--text-primary)]">{s.value}</div>
                </div>
              ))}
            </div>
            <div className="px-6 pb-6">
              <div className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider mb-3">Columns</div>
              <div className="flex flex-wrap gap-2">
                {['Date', 'AQI', 'PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3'].map(c => (
                  <span key={c} className="px-3 py-1 rounded-lg bg-[var(--bg-secondary)] text-xs font-mono text-[var(--text-secondary)] border border-[var(--border-color)]">
                    {c}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* ── ML Models ───────────────────────────────────────────────────── */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <Cpu size={22} className="text-amber-400" />
            <h2 className="text-2xl font-bold text-[var(--text-primary)]">Machine Learning Models</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(models || []).map(m => (
              <div key={m.key}
                className="rounded-2xl p-5 bg-[var(--bg-card)] border border-[var(--border-color)] hover:border-indigo-500/30 transition-all">
                <div className="flex items-start gap-4">
                  <div className="p-2.5 rounded-xl bg-[var(--bg-secondary)] flex-shrink-0">
                    {MODEL_ICONS[m.key] || <Cpu size={22} />}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap mb-2">
                      <span className="font-bold text-[var(--text-primary)]">{m.display_name}</span>
                      <span className={`text-xs px-2 py-0.5 rounded-full border ${MODEL_TYPE_COLORS[m.model_type] || ''}`}>
                        {m.model_type.replace('_', ' ')}
                      </span>
                      {m.available
                        ? <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">✓ Available</span>
                        : <span className="text-xs px-2 py-0.5 rounded-full bg-gray-500/10 text-gray-400 border border-gray-500/20">Not Loaded</span>}
                    </div>
                    <p className="text-sm text-[var(--text-muted)] leading-relaxed">{m.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* ── ML Pipeline ─────────────────────────────────────────────────── */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <FlaskConical size={22} className="text-violet-400" />
            <h2 className="text-2xl font-bold text-[var(--text-primary)]">Forecasting Methodology</h2>
          </div>
          <div className="space-y-4">
            {PIPELINE_STEPS.map((step, i) => (
              <div key={step.step} className="flex gap-4">
                <div className="flex flex-col items-center">
                  <div className="w-10 h-10 rounded-full bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-xs font-bold text-indigo-400 flex-shrink-0">
                    {step.step}
                  </div>
                  {i < PIPELINE_STEPS.length - 1 && (
                    <div className="w-px flex-1 bg-[var(--border-color)] mt-2" />
                  )}
                </div>
                <div className="pb-6 pt-1 flex-1">
                  <div className="font-semibold text-[var(--text-primary)] mb-1">{step.title}</div>
                  <div className="text-sm text-[var(--text-muted)] leading-relaxed">{step.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* ── Feature Engineering Table ────────────────────────────────────── */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <CheckCircle2 size={22} className="text-emerald-400" />
            <h2 className="text-2xl font-bold text-[var(--text-primary)]">Engineered Features</h2>
          </div>
          <div className="rounded-2xl border border-[var(--border-color)] overflow-hidden bg-[var(--bg-card)]">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-[var(--bg-secondary)] border-b border-[var(--border-color)]">
                  <th className="px-5 py-3 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">Feature Group</th>
                  <th className="px-5 py-3 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">Features</th>
                  <th className="px-5 py-3 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">Count</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border-color)]">
                {FEATURE_GROUPS.map(g => (
                  <tr key={g.group} className="hover:bg-[var(--bg-secondary)] transition-colors">
                    <td className="px-5 py-3 font-medium text-[var(--text-primary)] whitespace-nowrap">{g.group}</td>
                    <td className="px-5 py-3">
                      <div className="flex flex-wrap gap-1.5">
                        {g.features.map(f => (
                          <span key={f} className="px-2 py-0.5 rounded bg-[var(--bg-secondary)] text-xs font-mono text-indigo-400 border border-indigo-500/20">
                            {f}
                          </span>
                        ))}
                      </div>
                    </td>
                    <td className="px-5 py-3 text-[var(--text-muted)] font-medium">{g.features.length}</td>
                  </tr>
                ))}
                <tr className="bg-[var(--bg-secondary)] font-semibold">
                  <td className="px-5 py-3 text-[var(--text-primary)]">Total</td>
                  <td className="px-5 py-3" />
                  <td className="px-5 py-3 text-indigo-400">{FEATURE_GROUPS.reduce((a, g) => a + g.features.length, 0)}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        {/* ── Footer note ─────────────────────────────────────────────────── */}
        <div className="rounded-2xl p-5 bg-amber-500/5 border border-amber-500/20 flex gap-3">
          <Info size={18} className="text-amber-400 flex-shrink-0 mt-0.5" />
          <div className="text-sm text-[var(--text-muted)]">
            <strong className="text-amber-400">Model Persistence:</strong> All trained models are saved to disk
            after the first run. Subsequent startups load models instantly without retraining.
            Use the <span className="font-mono text-xs bg-[var(--bg-secondary)] px-1 py-0.5 rounded">GET /api/train</span> endpoint
            to force a full retrain.
          </div>
        </div>
      </div>
    </div>
  );
}
