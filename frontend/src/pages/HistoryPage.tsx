import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api'
import { ErrorState, Loading, RiskBadge } from '../components/ui'
import type { HistoryData, LocationItem } from '../types'

export function HistoryPage() {
  const [locations, setLocations] = useState<LocationItem[]>([])
  const [locationId, setLocationId] = useState<number>(0)
  const [data, setData] = useState<HistoryData | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.locations().then(setLocations).catch(() => undefined)
  }, [])

  useEffect(() => {
    setLoading(true)
    api
      .history(locationId || undefined)
      .then((payload) => {
        setData(payload)
        setError('')
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'History failed'))
      .finally(() => setLoading(false))
  }, [locationId])

  if (loading && !data) return <Loading label="Loading historical analysis…" />
  if (error) return <ErrorState message={error} />
  if (!data) return null

  return (
    <div className="space-y-5">
      <label className="text-sm">
        Filter by location
        <select
          className="ml-2 rounded-md border border-slate-300 px-3 py-2"
          value={locationId}
          onChange={(event) => setLocationId(Number(event.target.value))}
        >
          <option value={0}>All areas</option>
          {locations.map((loc) => (
            <option key={loc.id} value={loc.id}>
              {loc.name}
            </option>
          ))}
        </select>
      </label>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Historical rainfall</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <LineChart data={data.rainfall_trend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="rainfall_mm" stroke="#0e7490" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">River levels</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <LineChart data={data.river_trend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="river_level" stroke="#1d4ed8" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Flood frequency</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <BarChart data={data.flood_frequency}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="location" tick={{ fontSize: 10 }} interval={0} angle={-30} textAnchor="end" height={80} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="events" fill="#b45309" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Severity mix</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <BarChart data={data.severity_counts}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="severity" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#be123c" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <section className="overflow-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3">Location</th>
              <th className="px-4 py-3">Severity</th>
              <th className="px-4 py-3">Rainfall</th>
              <th className="px-4 py-3">River</th>
              <th className="px-4 py-3">People affected</th>
              <th className="px-4 py-3">Description</th>
            </tr>
          </thead>
          <tbody>
            {data.events.map((event) => (
              <tr key={event.id} className="border-t border-slate-100">
                <td className="px-4 py-2">{event.event_date}</td>
                <td className="px-4 py-2">{event.location}</td>
                <td className="px-4 py-2">
                  <RiskBadge level={event.severity} />
                </td>
                <td className="px-4 py-2">{event.rainfall_mm} mm</td>
                <td className="px-4 py-2">{event.river_level} m</td>
                <td className="px-4 py-2">{event.affected_population.toLocaleString()}</td>
                <td className="px-4 py-2 text-slate-600">{event.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}
