export type RiskLevel = 'LOW' | 'MODERATE' | 'HIGH' | 'EXTREME'

export type Factor = {
  feature: string
  label: string
  impact: number
  direction: string
  display_value: string
}

export type LocationItem = {
  id: number
  name: string
  district: string
  latitude: number
  longitude: number
  elevation_m: number
  population: number
  area_km2: number
  land_use: string
  drainage_score: number
  distance_to_river_m: number
  slope: number
  historical_flood_frequency: number
  latest_reading: {
    rainfall_mm: number
    forecast_rainfall_mm: number
    river_level: number
    soil_saturation: number
    timestamp: string
  } | null
}

export type FloodZone = {
  id: number
  location_id: number
  name: string
  latitude: number
  longitude: number
  radius_m: number
  elevation_m: number
  rainfall_mm: number
  river_level: number
  drainage_score: number
  population: number
  flood_probability: number
  risk_level: RiskLevel
  polygon: number[][]
}

export type Shelter = {
  id: number
  name: string
  latitude: number
  longitude: number
  capacity: number
  occupancy: number
  remaining: number
  available: string
  safety_status: string
  shelter_type: string
  contact: string
  distance_km?: number
  local_risk?: string
}

export type PredictResult = {
  location_id: number | null
  location_name: string | null
  probability: number
  risk_level: RiskLevel
  confidence: number
  explanation: string
  contributing_factors: Factor[]
  recommended_action: string
  potential_impact: string
  input_features: Record<string, string | number>
}

export type RouteInfo = {
  label: string
  coordinates: number[][]
  distance_km: number
  travel_minutes: number
  risk_level: RiskLevel
  recommendation: string
  flooded_edges: number
}

export type EvacuationResult = {
  origin: { latitude: number; longitude: number; people_count?: number }
  recommended_shelter: Shelter | null
  priority: string
  message: string
  chosen_route: RouteInfo | null
  routes: RouteInfo[]
  alternatives: Shelter[]
}

export type AlertItem = {
  id: number
  location_id: number | null
  location: string | null
  alert_type: string
  title: string
  message: string
  probability: number
  recommended_action: string
  created_at: string
  is_active: boolean
}

export type DashboardData = {
  stats: {
    monitored_areas: number
    high_risk: number
    extreme_risk: number
    active_alerts: number
    available_shelters: number
    people_potentially_affected: number
    average_flood_probability: number
  }
  risk_distribution: { level: string; count: number }[]
  recent_alerts: AlertItem[]
  recommendations: {
    location: string
    risk_level: string
    probability: number
    action: string
  }[]
  zones: {
    id: number
    name: string
    probability: number
    risk_level: string
    population: number
    rainfall_mm: number
    river_level: number
  }[]
}

export type HistoryData = {
  rainfall_trend: { date: string; rainfall_mm: number }[]
  river_trend: { date: string; river_level: number }[]
  flood_frequency: { location: string; events: number }[]
  severity_counts: { severity: string; count: number }[]
  events: {
    id: number
    location: string
    event_date: string
    rainfall_mm: number
    river_level: number
    severity: string
    affected_population: number
    duration_hours: number
    description: string
  }[]
}

export const RISK_COLORS: Record<string, string> = {
  LOW: '#16a34a',
  MODERATE: '#ca8a04',
  HIGH: '#ea580c',
  EXTREME: '#dc2626',
}
