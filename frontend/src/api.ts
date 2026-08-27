import type {
  AlertItem,
  DashboardData,
  EvacuationResult,
  FloodZone,
  HistoryData,
  LocationItem,
  PredictResult,
  Shelter,
} from './types'

async function parseError(response: Response): Promise<string> {
  try {
    const body = await response.json()
    const detail = body.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      return detail.map((item: { msg?: string }) => item.msg || JSON.stringify(item)).join('; ')
    }
    return JSON.stringify(body)
  } catch {
    return response.statusText
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init)
  if (!response.ok) {
    throw new Error(await parseError(response))
  }
  return response.json() as Promise<T>
}

export const api = {
  health: () => request<{ status: string }>('/api/health'),
  dashboard: () => request<DashboardData>('/api/dashboard'),
  locations: () => request<LocationItem[]>('/api/locations'),
  zones: () => request<FloodZone[]>('/api/flood/zones'),
  zone: (id: number) => request<FloodZone & { explanation: string; recommended_action: string; contributing_factors: unknown[] }>(`/api/flood/zones/${id}`),
  predict: (payload: Record<string, unknown>) =>
    request<PredictResult>('/api/flood/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  shelters: () => request<Shelter[]>('/api/shelters'),
  nearbyShelters: (latitude: number, longitude: number) =>
    request<Shelter[]>(`/api/shelters/nearby?latitude=${latitude}&longitude=${longitude}`),
  evacuate: (payload: Record<string, unknown>) =>
    request<EvacuationResult>('/api/evacuation/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  roads: () =>
    request<
      {
        id: number
        name: string
        from: number[]
        to: number[]
        length_km: number
        is_flooded: boolean
        risk_level: string
        accessible: boolean
      }[]
    >('/api/roads'),
  alerts: (activeOnly = true) => request<AlertItem[]>(`/api/alerts?active_only=${activeOnly}`),
  ackAlert: (id: number) => request(`/api/alerts/${id}/ack`, { method: 'POST' }),
  createAlert: (payload: Record<string, unknown>) =>
    request('/api/alerts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  history: (locationId?: number) =>
    request<HistoryData>(locationId ? `/api/flood/history?location_id=${locationId}` : '/api/flood/history'),
  scenarios: () => request<{ id: string; label: string }[]>('/api/demo/scenarios'),
  applyScenario: (id: string) =>
    request<{ status: string; label: string; message: string }>(`/api/demo/scenario/${id}`, { method: 'POST' }),
  uploadCsv: async (file: File) => {
    const data = new FormData()
    data.append('file', file)
    return request<Record<string, unknown>>('/api/data/upload', { method: 'POST', body: data })
  },
  dataStats: () => request<{ datasets: Record<string, unknown>[] }>('/api/data/statistics'),
  builtinData: () => request<Record<string, unknown>>('/api/data/builtin'),
}
