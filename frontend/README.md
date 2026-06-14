# Bangalore AQI Forecasting Platform — Frontend

A production-quality React + TypeScript + Tailwind CSS frontend for the AQI platform.

## Stack
- **React 18** + **TypeScript**
- **Vite 5** (dev server on port 5173, proxies `/api` → `localhost:8000`)
- **Tailwind CSS 3** with custom AQI palette
- **TanStack React Query v5** for data fetching
- **Recharts** for all charts
- **React Router v6** for routing
- **lucide-react** icons

## Getting Started

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — make sure the backend is running on port 8000.

## Pages

| Route | Page |
|-------|------|
| `/` | Dashboard — KPIs, trend chart, monthly/annual charts |
| `/forecast` | Forecast — model selection, horizon, results chart+table |
| `/comparison` | Model Comparison — metrics table, bar charts, feature importance |
| `/analytics` | Analytics — 5 sections: trend, pollutants, correlation, seasonal, YoY |
| `/dataset` | Dataset Explorer — column stats, searchable/filterable/sortable table |
| `/about` | About — project info, models, pipeline, feature engineering |

## Theme
- Dark mode by default (stored in `localStorage`)
- Toggle with the Sun/Moon button in the navbar
- CSS variables drive theming (`--bg-primary`, `--text-primary`, etc.)

## Key Design Decisions
- AQI color coding is consistent everywhere: Good=green, Satisfactory=lime, Moderate=amber, Poor=orange, Very Poor=red, Severe=violet
- All charts are `width="100%"` responsive via `ResponsiveContainer`
- Skeleton loaders match the exact shape of loaded content
- React Query `staleTime: 5min` reduces unnecessary re-fetches
- Glassmorphism navbar fixed at top with `z-50`
