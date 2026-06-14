import React, { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { getModels, postForecast } from '../api/client';
import { ForecastRequest, ForecastResponse, ModelInfo } from '../types';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { SkeletonChart, SkeletonCard } from '../components/ui/Skeleton';
import ForecastChart from '../components/charts/ForecastChart';
import { Brain, Calendar, CheckCircle2, ChevronRight, AlertTriangle, Loader2 } from 'lucide-react';

const HORIZONS = [
  { label: '1 Day', value: 1 },
  { label: '7 Days', value: 7 },
  { label: '14 Days', value: 14 },
  { label: '30 Days', value: 30 },
];

export default function Forecast() {
  const [selectedModel, setSelectedModel] = useState<string>('random_forest');
  const [horizon, setHorizon] = useState<number>(7);

  const { data: models, isLoading: modelsLoading } = useQuery({
    queryKey: ['models'],
    queryFn: getModels,
    staleTime: 60 * 60 * 1000, // 1 hour
  });

  const forecastMutation = useMutation({
    mutationFn: (req: ForecastRequest) => postForecast(req),
  });

  const handleGenerate = () => {
    forecastMutation.mutate({ model: selectedModel, horizon });
  };

  const isGenerating = forecastMutation.isPending;
  const result = forecastMutation.data;
  const error = forecastMutation.error;

  return (
    <div className="min-h-screen bg-[var(--bg-primary)] pt-20 pb-12 px-4 md:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <Brain size={28} className="text-indigo-400" />
            <h1 className="text-3xl font-bold text-[var(--text-primary)]">Future AQI Forecast</h1>
          </div>
          <p className="text-[var(--text-muted)] max-w-2xl">
            Select a machine learning model to predict future Air Quality Index values in Bangalore.
            Models are trained on historical data from the past 5 years (updated daily).
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Controls sidebar */}
          <div className="lg:col-span-1 space-y-6">
            <Card title="Configuration" subtitle="Set your forecast parameters">
              {/* Model selection */}
              <div className="mb-6">
                <label className="text-sm font-semibold text-[var(--text-primary)] mb-3 block">
                  1. Select Model
                </label>
                {modelsLoading ? (
                  <div className="space-y-3">
                    <SkeletonCard className="h-16" />
                    <SkeletonCard className="h-16" />
                  </div>
                ) : (
                  <div className="flex flex-col gap-3">
                    {models?.map((m: ModelInfo) => (
                      <button
                        key={m.key}
                        disabled={!m.available}
                        onClick={() => setSelectedModel(m.key)}
                        className={`flex flex-col text-left p-3 rounded-xl border transition-all
                          ${selectedModel === m.key
                            ? 'bg-indigo-500/10 border-indigo-500 ring-1 ring-indigo-500'
                            : m.available
                              ? 'bg-[var(--bg-secondary)] border-[var(--border-color)] hover:border-gray-500'
                              : 'bg-[var(--bg-secondary)] opacity-50 cursor-not-allowed border-[var(--border-color)]'
                          }`}
                      >
                        <div className="flex justify-between items-center mb-1">
                          <span className={`font-semibold text-sm ${selectedModel === m.key ? 'text-indigo-400' : 'text-[var(--text-primary)]'}`}>
                            {m.display_name}
                          </span>
                          {!m.available && <span className="text-[10px] bg-rose-500/20 text-rose-400 px-2 py-0.5 rounded-full">Unavailable</span>}
                        </div>
                        <span className="text-xs text-[var(--text-muted)] line-clamp-1">{m.description}</span>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Horizon selection */}
              <div className="mb-8">
                <label className="text-sm font-semibold text-[var(--text-primary)] mb-3 block">
                  2. Forecast Horizon
                </label>
                <div className="flex flex-wrap gap-2">
                  {HORIZONS.map(h => (
                    <button
                      key={h.value}
                      onClick={() => setHorizon(h.value)}
                      className={`px-4 py-2 rounded-xl text-sm font-medium transition-all
                        ${horizon === h.value
                          ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/30'
                          : 'bg-[var(--bg-secondary)] text-[var(--text-secondary)] border border-[var(--border-color)] hover:border-indigo-400/50'
                        }`}
                    >
                      {h.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Generate Button */}
              <button
                onClick={handleGenerate}
                disabled={isGenerating || !selectedModel}
                className="w-full flex items-center justify-center gap-2 py-3.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 text-white font-bold shadow-xl shadow-indigo-500/20 hover:shadow-indigo-500/40 hover:scale-[1.02] transition-all active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none"
              >
                {isGenerating ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    Generate Forecast <ChevronRight size={18} />
                  </>
                )}
              </button>
            </Card>

            {/* If we have a result, show model metrics */}
            {result?.model_accuracy && (
              <Card title="Model Performance" subtitle="Metrics evaluated on test set">
                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 bg-[var(--bg-secondary)] rounded-xl border border-[var(--border-color)]">
                    <div className="text-xs text-[var(--text-muted)] mb-1">RMSE</div>
                    <div className="text-lg font-semibold text-[var(--text-primary)]">{result.model_accuracy.rmse?.toFixed(2)}</div>
                  </div>
                  <div className="p-3 bg-[var(--bg-secondary)] rounded-xl border border-[var(--border-color)]">
                    <div className="text-xs text-[var(--text-muted)] mb-1">R² Score</div>
                    <div className="text-lg font-semibold text-[var(--text-primary)]">{result.model_accuracy.r2?.toFixed(3)}</div>
                  </div>
                </div>
              </Card>
            )}
          </div>

          {/* Results main area */}
          <div className="lg:col-span-2 space-y-6">
            {isGenerating ? (
              <Card>
                <div className="flex flex-col items-center justify-center py-20 text-indigo-400">
                  <Loader2 size={40} className="animate-spin mb-4" />
                  <h3 className="text-xl font-semibold mb-2 text-[var(--text-primary)]">Running ML Inference</h3>
                  <p className="text-[var(--text-muted)] text-sm">Generating predictions using {models?.find((m:any) => m.key === selectedModel)?.display_name}...</p>
                </div>
              </Card>
            ) : error ? (
              <Card>
                <div className="flex flex-col items-center justify-center py-16 text-rose-400 text-center">
                  <AlertTriangle size={48} className="mb-4 opacity-80" />
                  <h3 className="text-xl font-bold mb-2">Inference Failed</h3>
                  <p className="text-[var(--text-secondary)] text-sm max-w-md">{error.message}</p>
                </div>
              </Card>
            ) : result ? (
              <>
                {/* Result header card */}
                <div className="relative overflow-hidden rounded-2xl p-6 md:p-8 bg-gradient-to-br from-[var(--bg-card)] to-[var(--bg-secondary)] border border-[var(--border-color)]">
                  <div className="absolute top-0 right-0 p-6 opacity-10 pointer-events-none">
                    <Calendar size={120} />
                  </div>
                  <div className="relative z-10 flex flex-col md:flex-row gap-6 justify-between items-start md:items-center">
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <CheckCircle2 size={16} className="text-emerald-500" />
                        <span className="text-sm font-semibold text-emerald-500 uppercase tracking-wider">Forecast Ready</span>
                      </div>
                      <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-1">
                        {result.display_name}
                      </h2>
                      <p className="text-[var(--text-muted)] text-sm">
                        Predicted {result.horizon} day(s) into the future
                      </p>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="text-right">
                        <p className="text-xs text-[var(--text-muted)] mb-1">Next Day AQI</p>
                        <div className="text-3xl font-black" style={{ color: result.predictions[0].color }}>
                          {Math.round(result.predictions[0].predicted_aqi)}
                        </div>
                      </div>
                      <Badge category={result.predictions[0].category} size="lg" />
                    </div>
                  </div>
                </div>

                {/* Chart card */}
                <Card title="Predicted Trend" subtitle="Includes 95% confidence intervals">
                  <ForecastChart data={result.predictions} />
                </Card>

                {/* Table card */}
                <Card className="p-0 overflow-hidden">
                  <div className="px-5 py-4 border-b border-[var(--border-color)]">
                    <h3 className="font-semibold text-[var(--text-primary)]">Detailed Predictions</h3>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="bg-[var(--bg-secondary)] text-[var(--text-muted)] border-b border-[var(--border-color)]">
                          <th className="px-5 py-3 text-left font-medium">Date</th>
                          <th className="px-5 py-3 text-left font-medium">Predicted AQI</th>
                          <th className="px-5 py-3 text-left font-medium">Category</th>
                          <th className="px-5 py-3 text-left font-medium">Confidence Range</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[var(--border-color)]">
                        {result.predictions.map((p, i) => (
                          <tr key={i} className="hover:bg-[var(--bg-secondary)]/50 transition-colors">
                            <td className="px-5 py-3 font-mono text-[var(--text-secondary)]">{p.date}</td>
                            <td className="px-5 py-3 font-bold" style={{ color: p.color }}>
                              {Math.round(p.predicted_aqi)}
                            </td>
                            <td className="px-5 py-3">
                              <Badge category={p.category} size="sm" />
                            </td>
                            <td className="px-5 py-3 text-[var(--text-muted)] text-xs">
                              {Math.round(p.confidence_lower)} – {Math.round(p.confidence_upper)}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>
              </>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-center p-12 border-2 border-dashed border-[var(--border-color)] rounded-2xl bg-[var(--bg-card)]/50">
                <Brain size={64} className="text-[var(--text-muted)] opacity-50 mb-6" />
                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-2">No Forecast Generated</h3>
                <p className="text-[var(--text-muted)] max-w-sm">
                  Select a model and horizon from the configuration panel on the left, then click Generate to see ML predictions.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
