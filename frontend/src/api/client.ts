import axios from 'axios'
import type {
  DashboardResponse,
  AnalyticsResponse,
  DatasetResponse,
  ComparisonResponse,
  ModelInfo,
  ForecastRequest,
  ForecastResponse,
} from '../types'

// ─── Axios Instance ───────────────────────────────────────────
const apiClient = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const message =
        error.response.data?.detail ||
        error.response.data?.message ||
        `Server error: ${error.response.status}`
      return Promise.reject(new Error(message))
    } else if (error.request) {
      return Promise.reject(
        new Error('Network error: Unable to reach the server. Make sure the backend is running on port 8000.')
      )
    } else {
      return Promise.reject(new Error(error.message || 'Unknown error occurred'))
    }
  }
)

// ─── API Functions ────────────────────────────────────────────

export async function getDashboard(): Promise<DashboardResponse> {
  const { data } = await apiClient.get<DashboardResponse>('/dashboard')
  return data
}

export async function getAnalytics(): Promise<AnalyticsResponse> {
  const { data } = await apiClient.get<AnalyticsResponse>('/analytics')
  return data
}

export interface DatasetParams {
  page?: number
  page_size?: number
  search?: string
  year?: number
  aqi_min?: number
  aqi_max?: number
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
}

export async function getDataset(params?: DatasetParams): Promise<DatasetResponse> {
  const { data } = await apiClient.get<DatasetResponse>('/dataset', {
    params: {
      ...params,
      sort_order: params?.sort_dir,  // map sort_dir -> sort_order for backend
      sort_dir: undefined,
    }
  })
  return data
}

export async function getComparison(refresh = false): Promise<ComparisonResponse> {
  const { data } = await apiClient.get<ComparisonResponse>('/comparison', {
    params: refresh ? { refresh: true } : undefined,
  })
  return data
}

export async function getModels(): Promise<ModelInfo[]> {
  const { data } = await apiClient.get<ModelInfo[]>('/models')
  return data
}

export async function postForecast(req: ForecastRequest): Promise<ForecastResponse> {
  const { data } = await apiClient.post<ForecastResponse>('/forecast', req)
  return data
}

export default apiClient
