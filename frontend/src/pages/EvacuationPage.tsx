import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import { FloodMap } from '../components/FloodMap'
import { ErrorState, Loading, RiskBadge } from '../components/ui'
import type { EvacuationResult, FloodZone, LocationItem, Shelter } from '../types'

export function EvacuationPage() {
  const [locations, setLocations] = useState<LocationItem[]>([])
  const [zones, setZones] = useState<FloodZone[]>([])
  const [shelters, setShelters] = useState<Shelter[]>([])
  const [roads, setRoads] = useState<{ from: number[]; to: number[]; risk_level: string; is_flooded: boolean; name: string }[]>([])
  const [locationId, setLocationId] = useState<number>(0)
  const [people, setPeople] = useState(25)
  const [result, setResult] = useState<EvacuationResult | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const load = useCallback(() => {
    Promise.all([api.locations(), api.zones(), api.shelters(), api.roads()])
      .then(([l, z, s, r]) => {
        setLocations(l)
        setZones(z)
        setShelters(s)
        setRoads(r)
        if (l[0] && !locationId) setLocationId(l[0].id)
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Failed to load evacuation data'))
  }, [locationId])

  useEffect(() => {
    load()
    const handler = () => load()
    window.addEventListener('floodsafe:refresh', handler)
    return () => window.removeEventListener('floodsafe:refresh', handler)
  }, [load])

  async function recommend() {
    setLoading(true)
    setError('')
    try {
      setResult(await api.evacuate({ location_id: locationId, people_count: people }))
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Evacuation planning failed')
    } finally {
      setLoading(false)
    }
  }

  const origin = locations.find((item) => item.id === locationId)
  const center: [number, number] = origin ? [origin.latitude, origin.longitude] : [9.98, 76.3]

  return (
    <div className="space-y-4">
      <section className="flex flex-wrap items-end gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <label className="text-sm">
          Origin area
          <select
            className="mt-1 block rounded-md border border-slate-300 px-3 py-2"
            value={locationId}
            onChange={(event) => setLocationId(Number(event.target.value))}
          >
            {locations.map((loc) => (
              <option key={loc.id} value={loc.id}>
                {loc.name}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          People to move
          <input
            type="number"
            min={1}
            className="mt-1 block w-32 rounded-md border border-slate-300 px-3 py-2"
            value={people}
            onChange={(event) => setPeople(Number(event.target.value))}
          />
        </label>
        <button
          type="button"
          onClick={recommend}
          className="rounded-lg bg-[#0e7490] px-4 py-2 text-sm font-semibold text-white"
        >
          Recommend evacuation
        </button>
      </section>

      {error ? <ErrorState message={error} /> : null}
      {loading ? <Loading label="Scoring shelters and safer routes…" /> : null}

      <FloodMap
        zones={zones}
        shelters={result?.recommended_shelter ? [result.recommended_shelter, ...result.alternatives] : shelters}
        roads={roads}
        routes={result?.routes || []}
        selected={center}
        center={center}
      />

      {result ? (
        <div className="grid gap-4 xl:grid-cols-3">
          <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h2 className="font-semibold">Recommended shelter</h2>
            {result.recommended_shelter ? (
              <div className="mt-3 space-y-1 text-sm">
                <p className="text-lg font-semibold">{result.recommended_shelter.name}</p>
                <p>
                  Capacity {result.recommended_shelter.capacity} · Occupancy {result.recommended_shelter.occupancy}
                </p>
                <p>Available: {result.recommended_shelter.available}</p>
                <p>Distance: {result.recommended_shelter.distance_km?.toFixed(2)} km</p>
                <p>Priority: {result.priority}</p>
                <p className="pt-2 text-slate-600">{result.message}</p>
              </div>
            ) : (
              <p className="mt-2 text-sm text-slate-500">No shelter available.</p>
            )}
          </section>
          <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm xl:col-span-2">
            <h2 className="mb-3 font-semibold">Route comparison</h2>
            <div className="overflow-auto">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="px-3 py-2">Route</th>
                    <th className="px-3 py-2">Distance</th>
                    <th className="px-3 py-2">Time</th>
                    <th className="px-3 py-2">Flood risk</th>
                    <th className="px-3 py-2">Recommendation</th>
                  </tr>
                </thead>
                <tbody>
                  {result.routes.map((route) => (
                    <tr key={`${route.label}-${route.distance_km}`} className="border-t">
                      <td className="px-3 py-2">{route.label}</td>
                      <td className="px-3 py-2">{route.distance_km.toFixed(2)} km</td>
                      <td className="px-3 py-2">{route.travel_minutes} min</td>
                      <td className="px-3 py-2">
                        <RiskBadge level={route.risk_level} />
                      </td>
                      <td className="px-3 py-2 font-medium">{route.recommendation}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-3 text-xs text-slate-500">
              A slightly longer route is preferred when the shortest path crosses a high-risk or flooded
              road segment.
            </p>
          </section>
        </div>
      ) : null}
    </div>
  )
}
