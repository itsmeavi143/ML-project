# Bangalore AQI Forecasting & Model Comparison Platform

A professional ML forecasting platform for Bangalore air quality, built with FastAPI + React + TypeScript.

---

## Quick Start

### Step 1 — Install Backend Dependencies (first time only)
Double-click `setup_backend.bat` OR run in PowerShell:
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2 — Start the Backend
```
Double-click: start_backend.bat
```
Or: `cd backend && .\venv\Scripts\activate && uvicorn main:app --reload`

> **First run:** Models will be trained (~5–15 min). Subsequent runs load from disk instantly.

### Step 3 — Install & Start the Frontend
```
Double-click: start_frontend.bat
```
Or: `cd frontend && npm install && npm run dev`

### Step 4 — Open the App
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

## Pages

| Page | Route | Description |
|------|-------|-------------|
| Dashboard | `/` | KPIs, trend charts, monthly/annual summaries |
| Forecast | `/forecast` | Generate 1/7/30-day AQI forecasts |
| Model Comparison | `/comparison` | Compare 5 ML models by MAE/RMSE/R²/MAPE |
| Analytics | `/analytics` | Deep-dive: pollutants, correlation, seasonal, YoY |
| Dataset Explorer | `/dataset` | Browse, search, filter the raw dataset |
| About | `/about` | Project info, model descriptions, methodology |

---

## ML Models

| Model | Type | Notes |
|-------|------|-------|
| Linear Regression | Baseline | Scikit-learn, scaled features |
| Random Forest | Ensemble | RandomizedSearchCV tuning |
| XGBoost | Gradient Boosting | Early stopping on validation set |
| SVR | Support Vector | RBF kernel, scaled features |
| LSTM / MLP | Deep Learning | TF LSTM or sklearn MLPRegressor fallback |
| Ensemble | Combined | 45% XGB + 35% RF + 20% LR |

---

## Architecture

```
ML/
├── backend/          FastAPI + SQLAlchemy + scikit-learn + XGBoost
│   ├── services/     ML pipeline (data, features, train, eval, forecast)
│   ├── api/routes/   REST endpoints
│   └── models/       Saved model artifacts (.pkl, .h5)
├── frontend/         React + TypeScript + Tailwind + Recharts
│   └── src/
│       ├── pages/    6 app pages
│       ├── components/ Reusable UI + chart components
│       └── api/      Axios API client
└── Bangalore_Daily_AQI_2019_2024.csv
```

---

## Dataset

- **Source:** Open-Meteo Historical Air Quality API (Latitude: 12.9716, Longitude: 77.5946)
- **Period:** Capped at the last 5 years maximum (historically starts from August 4, 2022 based on API availability)
- **Rows:** 1,400+ daily observations (updated daily)
- **Features:** Date, AQI, PM2.5, PM10, NO2, SO2, CO, O3

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard` | KPIs + chart data |
| GET | `/api/analytics` | Full analytics data |
| GET | `/api/dataset` | Paginated dataset |
| GET | `/api/comparison` | Model metrics table |
| GET | `/api/models` | Model info + feature importance |
| POST | `/api/forecast` | Generate forecast |
| GET | `/api/health` | Health check |
| GET | `/api/train` | Force re-train models |
| GET | `/docs` | Swagger UI |
