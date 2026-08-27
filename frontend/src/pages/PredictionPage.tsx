import { useEffect, useState } from 'react'
import { api } from '../api'
import { FactorBars } from '../components/FactorBars'
import { ErrorState, Loading, RiskBadge } from '../components/ui'
import type { LocationItem, PredictResult } from '../types'

const LAND_USES = ['wetland', 'agricultural', 'residential', 'mixed', 'commercial', 'industrial']

const emptyForm = {
  location_id: 0,
  rainfall_mm: 120,
  forecast_rainfall_mm: 45,
  river_level: 4.5,
  elevation_m: 6,
  drainage_score: 5,
  historical_flood_frequency: 3,
  soil_saturation: 0.55,
  population_density: 8000,
  distance_to_river: 700,
  slope: 2,
  land_use: 'residential',
}

export function PredictionPage() {
  const [locations, setLocations] = useState<LocationItem[]>([])
  const [form, setForm] = useState(emptyForm)
  const [result, setResult] = useState<PredictResult | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.locations().then((items) => {
      setLocations(items)
      if (items[0]) applyLocation(items[0])
    }).catch((err: unknown) => setError(err instanceof Error ? err.message : 'Could not load locations'))
  }, [])

  function applyLocation(loc: LocationItem) {
    const latest = loc.latest_reading
    setForm({
      location_id: loc.id,
      rainfall_mm: latest?.rainfall_mm ?? 80,
      forecast_rainfall_mm: latest?.forecast_rainfall_mm ?? 40,
      river_level: latest?.river_level ?? 3.5,
      elevation_m: loc.elevation_m,
      drainage_score: loc.drainage_score,
      historical_flood_frequency: loc.historical_flood_frequency,
      soil_saturation: latest?.soil_saturation ?? 0.5,
      population_density: Math.round(loc.population / Math.max(loc.area_km2, 0.1)),
      distance_to_river: loc.distance_to_river_m,
      slope: loc.slope,
      land_use: loc.land_use,
    })
  }

  function setNumber(key: keyof typeof emptyForm, value: string) {
    setForm((prev) => ({ ...prev, [key]: Number(value) }))
  }

  async function analyze() {
    setLoading(true)
    setError('')
    try {
      const selected = locations.find((item) => item.id === form.location_id)
      const payload = { ...form, location_name: selected?.name }
      setResult(await api.predict(payload))
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Prediction failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid gap-5 xl:grid-cols-5">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm xl:col-span-2">
        <h2 className="mb-4 font-semibold">Environmental inputs</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          <label className="col-span-2 text-sm">
            Location
            <select
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.location_id}
              onChange={(event) => {
                const loc = locations.find((item) => item.id === Number(event.target.value))
                if (loc) applyLocation(loc)
              }}
            >
              {locations.map((loc) => (
                <option key={loc.id} value={loc.id}>
                  {loc.name}
                </option>
              ))}
            </select>
          </label>
          {(
            [
              ['rainfall_mm', 'Rainfall (mm)'],
              ['forecast_rainfall_mm', 'Forecast rainfall (mm)'],
              ['river_level', 'River level (m)'],
              ['elevation_m', 'Elevation (m)'],
              ['drainage_score', 'Drainage score (1-10)'],
              ['historical_flood_frequency', 'Historical flood frequency'],
              ['soil_saturation', 'Soil saturation (0-1)'],
              ['population_density', 'Population density'],
              ['distance_to_river', 'Distance to river (m)'],
              ['slope', 'Slope (degrees)'],
            ] as const
          ).map(([key, label]) => (
            <label key={key} className="text-sm">
              {label}
              <input
                type="number"
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
                value={form[key]}
                onChange={(event) => setNumber(key, event.target.value)}
              />
            </label>
          ))}
          <label className="text-sm">
            Land use
            <select
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.land_use}
              onChange={(event) => setForm((prev) => ({ ...prev, land_use: event.target.value }))}
            >
              {LAND_USES.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
        </div>
        <button
          type="button"
          onClick={analyze}
          disabled={loading}
          className="mt-4 w-full rounded-lg bg-[#0e7490] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#0f766e] disabled:opacity-60"
        >
          {loading ? 'Analyzing…' : 'Analyze Flood Risk'}
        </button>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm xl:col-span-3">
        <h2 className="mb-4 font-semibold">AI prediction</h2>
        {error ? <ErrorState message={error} /> : null}
        {loading ? <Loading label="Running Random Forest model…" /> : null}
        {!result && !loading ? (
          <p className="text-sm text-slate-500">Select a location and click Analyze Flood Risk.</p>
        ) : null}
        {result ? (
          <div className="space-y-4">
            <div className="flex flex-wrap items-end justify-between gap-3 rounded-lg bg-slate-50 p-4">
              <div>
                <p className="text-xs uppercase text-slate-500">Flood probability</p>
                <p className="text-4xl font-semibold">{(result.probability * 100).toFixed(0)}%</p>
                <p className="text-xs text-slate-500">Model confidence {Math.round(result.confidence * 100)}%</p>
              </div>
              <RiskBadge level={result.risk_level} />
            </div>
            <p className="text-sm leading-relaxed text-slate-700">{result.explanation}</p>
            <div>
              <h3 className="mb-2 text-sm font-semibold">Contributing factors</h3>
              <FactorBars factors={result.contributing_factors} />
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg border border-slate-100 p-3">
                <p className="text-xs uppercase text-slate-500">Potential impact</p>
                <p className="mt-1 text-sm">{result.potential_impact}</p>
              </div>
              <div className="rounded-lg border border-slate-100 p-3">
                <p className="text-xs uppercase text-slate-500">Recommended action</p>
                <p className="mt-1 text-sm">{result.recommended_action}</p>
              </div>
            </div>
          </div>
        ) : null}
      </section>
    </div>
  )
}
