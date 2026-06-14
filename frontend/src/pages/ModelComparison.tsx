import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getComparison } from '../api/client';
import { SkeletonChart, SkeletonTable } from '../components/ui/Skeleton';
import Card from '../components/ui/Card';
import ComparisonBarChart from '../components/charts/ComparisonBarChart';
import FeatureImportanceChart from '../components/charts/FeatureImportanceChart';
import { Award, Zap, AlertCircle, RefreshCw } from 'lucide-react';

export default function ModelComparison() {
  const [refreshing, setRefreshing] = useState(false);
  const [fiTab, setFiTab] = useState<'random_forest' | 'xgboost'>('random_forest');

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['comparison'],
    queryFn: () => getComparison(refreshing),
    staleTime: 5 * 60 * 1000,
  });

  const handleRefresh = async () => {
    setRefreshing(true);
    await refetch();
    setRefreshing(false);
  };

  const getFiData = () => {
    if (!data) return [];
    const modelData = data.metrics.find(m => m.model === fiTab);
    if (!modelData?.feature_importance) return [];
    const entries = Object.entries(modelData.feature_importance);
    return entries.map(([feature, importance]) => ({ feature, importance }));
  };

  return (
    <div className="min-h-screen bg-[var(--bg-primary)] pt-20 pb-12 px-4 md:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold text-[var(--text-primary)] mb-2">Model Comparison</h1>
            <p className="text-[var(--text-muted)]">
              Evaluate and compare the performance of all trained machine learning models.
            </p>
          </div>
          <button
            onClick={handleRefresh}
            disabled={isLoading || refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-[var(--bg-card)] border border-[var(--border-color)] rounded-xl hover:bg-[var(--bg-secondary)] text-[var(--text-primary)] transition-colors text-sm font-medium"
          >
            <RefreshCw size={16} className={refreshing ? 'animate-spin' : ''} />
            Recalculate Metrics
          </button>
        </div>

        {/* Summary Cards */}
        {data && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <div className="rounded-2xl p-5 border border-[var(--border-color)] bg-gradient-to-br from-emerald-500/10 to-transparent">
              <div className="flex items-center gap-2 text-emerald-500 mb-2">
                <Award size={18} />
                <span className="font-semibold text-sm">Best Accuracy (MAE)</span>
              </div>
              <div className="text-2xl font-bold text-[var(--text-primary)]">{data.best_model_mae}</div>
              <div className="text-xs text-[var(--text-muted)] mt-1">Lowest error margin</div>
            </div>
            
            <div className="rounded-2xl p-5 border border-[var(--border-color)] bg-gradient-to-br from-blue-500/10 to-transparent">
              <div className="flex items-center gap-2 text-blue-500 mb-2">
                <Zap size={18} />
                <span className="font-semibold text-sm">Best Explained Variance</span>
              </div>
              <div className="text-2xl font-bold text-[var(--text-primary)]">{data.best_model_r2}</div>
              <div className="text-xs text-[var(--text-muted)] mt-1">Highest R² score</div>
            </div>

            <div className="rounded-2xl p-5 border border-[var(--border-color)] bg-gradient-to-br from-rose-500/10 to-transparent">
              <div className="flex items-center gap-2 text-rose-500 mb-2">
                <AlertCircle size={18} />
                <span className="font-semibold text-sm">Worst Performer</span>
              </div>
              <div className="text-2xl font-bold text-[var(--text-primary)]">{data.worst_model_mae}</div>
              <div className="text-xs text-[var(--text-muted)] mt-1">Highest error margin</div>
            </div>
          </div>
        )}

        {/* Metrics Table */}
        <Card title="Evaluation Metrics" subtitle="Performance across test datasets" className="mb-8 p-0 overflow-hidden">
          <div className="overflow-x-auto">
            {isLoading ? <SkeletonTable /> : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-[var(--bg-secondary)] border-b border-[var(--border-color)]">
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">Model</th>
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">MAE ↓</th>
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">RMSE ↓</th>
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">R² ↑</th>
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">MAPE ↓</th>
                    <th className="px-5 py-3 text-left font-medium text-[var(--text-muted)]">Train Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border-color)]">
                  {data?.metrics.map(m => (
                    <tr key={m.model} className="hover:bg-[var(--bg-secondary)]/50 transition-colors">
                      <td className="px-5 py-4 font-semibold text-[var(--text-primary)]">
                        {m.display_name}
                      </td>
                      <td className={`px-5 py-4 font-mono ${data.best_model_mae === m.display_name ? 'text-emerald-400 font-bold' : 'text-[var(--text-secondary)]'}`}>
                        {m.mae?.toFixed(3) || 'N/A'}
                      </td>
                      <td className="px-5 py-4 font-mono text-[var(--text-secondary)]">
                        {m.rmse?.toFixed(3) || 'N/A'}
                      </td>
                      <td className={`px-5 py-4 font-mono ${data.best_model_r2 === m.display_name ? 'text-blue-400 font-bold' : 'text-[var(--text-secondary)]'}`}>
                        {m.r2?.toFixed(3) || 'N/A'}
                      </td>
                      <td className="px-5 py-4 font-mono text-[var(--text-secondary)]">
                        {m.mape ? (m.mape * 100).toFixed(2) + '%' : 'N/A'}
                      </td>
                      <td className="px-5 py-4 font-mono text-[var(--text-muted)]">
                        {m.training_time?.toFixed(2)}s
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </Card>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          <Card title="Mean Absolute Error (↓)" subtitle="Lower is better">
            {isLoading ? <SkeletonChart height={250} /> : data && (
              <ComparisonBarChart
                data={data.chart_data.labels.map((l, i) => ({ model: l, value: data.chart_data.mae[i] || 0 }))}
                metricName="MAE"
              />
            )}
          </Card>
          <Card title="Root Mean Squared Error (↓)" subtitle="Lower is better">
            {isLoading ? <SkeletonChart height={250} /> : data && (
              <ComparisonBarChart
                data={data.chart_data.labels.map((l, i) => ({ model: l, value: data.chart_data.rmse[i] || 0 }))}
                metricName="RMSE"
              />
            )}
          </Card>
          <Card title="R² Score (↑)" subtitle="Higher is better (max 1.0)">
            {isLoading ? <SkeletonChart height={250} /> : data && (
              <ComparisonBarChart
                data={data.chart_data.labels.map((l, i) => ({ model: l, value: data.chart_data.r2[i] || 0 }))}
                metricName="R²"
                higherIsBetter={true}
              />
            )}
          </Card>
        </div>

        {/* Feature Importance */}
        <Card title="Feature Importance" subtitle="Which variables most influence AQI predictions">
          <div className="flex gap-2 mb-6 border-b border-[var(--border-color)] pb-2">
            <button
              onClick={() => setFiTab('random_forest')}
              className={`px-4 py-2 text-sm font-medium transition-colors border-b-2 ${fiTab === 'random_forest' ? 'border-indigo-500 text-indigo-400' : 'border-transparent text-[var(--text-muted)] hover:text-[var(--text-primary)]'}`}
            >
              Random Forest
            </button>
            <button
              onClick={() => setFiTab('xgboost')}
              className={`px-4 py-2 text-sm font-medium transition-colors border-b-2 ${fiTab === 'xgboost' ? 'border-indigo-500 text-indigo-400' : 'border-transparent text-[var(--text-muted)] hover:text-[var(--text-primary)]'}`}
            >
              XGBoost
            </button>
          </div>
          {isLoading ? <SkeletonChart /> : (
            <FeatureImportanceChart data={getFiData()} height={320} />
          )}
        </Card>
      </div>
    </div>
  );
}
