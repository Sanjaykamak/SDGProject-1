import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api'
import { FloodMap } from '../components/FloodMap'
import { ErrorState, Loading, RiskBadge } from '../components/ui'
import type { FloodZone, LocationItem, Shelter } from '../types'

export function MapPage() {
  const [zones, setZones] = useState<FloodZone[]>([])
  const [locations, setLocations] = useState<LocationItem[]>([])
  const [shelters, setShelters] = useState<Shelter[]>([])
  const [roads, setRoads] = useState<{ from: number[]; to: number[]; risk_level: string; is_flooded: boolean; name: string }[]>([])
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<FloodZone | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = useCallback(() => {
    setLoading(true)
    Promise.all([api.zones(), api.locations(), api.shelters(), api.roads()])
      .then(([z, l, s, r]) => {
        setZones(z)
        setLocations(l)
        setShelters(s)
        setRoads(r)
        setSelected(z[0] ?? null)
        setError('')
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Map failed to load'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
    const handler = () => load()
    window.addEventListener('floodsafe:refresh', handler)
    return () => window.removeEventListener('floodsafe:refresh', handler)
  }, [load])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return locations
    return locations.filter((item) => item.name.toLowerCase().includes(q))
  }, [locations, query])

  if (loading && zones.length === 0) return <Loading label="Loading hyperlocal map…" />
  if (error) return <ErrorState message={error} />

  const center: [number, number] = selected ? [selected.latitude, selected.longitude] : [9.98, 76.3]

  return (
    <div className="grid gap-4 xl:grid-cols-4">
      <aside className="space-y-3 xl:col-span-1">
        <input
          className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          placeholder="Search location…"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <div className="max-h-[520px] space-y-2 overflow-auto">
          {filtered.map((loc) => {
            const zone = zones.find((item) => item.location_id === loc.id)
            return (
              <button
                type="button"
                key={loc.id}
                className="w-full rounded-lg border border-slate-200 bg-white p-3 text-left hover:border-cyan-400"
                onClick={() => zone && setSelected(zone)}
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium">{loc.name}</span>
                  {zone ? <RiskBadge level={zone.risk_level} /> : null}
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  {zone ? `${(zone.flood_probability * 100).toFixed(0)}% probability` : 'No zone'}
                </p>
              </button>
            )
          })}
        </div>
      </aside>
      <div className="space-y-4 xl:col-span-3">
        <FloodMap
          zones={zones}
          shelters={shelters}
          roads={roads}
          selected={center}
          onSelectZone={setSelected}
          center={center}
        />
        {selected ? (
          <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 text-sm shadow-sm sm:grid-cols-4">
            <div>
              <p className="text-xs uppercase text-slate-500">Area</p>
              <p className="font-semibold">{selected.name}</p>
            </div>
            <div>
              <p className="text-xs uppercase text-slate-500">Risk</p>
              <RiskBadge level={selected.risk_level} />
              <p className="mt-1">{(selected.flood_probability * 100).toFixed(0)}%</p>
            </div>
            <div>
              <p className="text-xs uppercase text-slate-500">Environment</p>
              <p>Rain {selected.rainfall_mm} mm</p>
              <p>River {selected.river_level} m</p>
            </div>
            <div>
              <p className="text-xs uppercase text-slate-500">Exposure</p>
              <p>Elevation {selected.elevation_m} m</p>
              <p>Population {selected.population.toLocaleString()}</p>
            </div>
          </div>
        ) : null}
        <div className="flex flex-wrap gap-3 text-xs text-slate-600">
          <span>Legend:</span>
          <span className="text-green-700">LOW</span>
          <span className="text-yellow-700">MODERATE</span>
          <span className="text-orange-700">HIGH</span>
          <span className="text-red-700">EXTREME</span>
          <span className="text-teal-700">Shelter</span>
          <span className="text-red-900">Flooded road</span>
        </div>
      </div>
    </div>
  )
}
