import { useCallback, useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api'
import { ErrorState, Loading, RiskBadge, StatCard } from '../components/ui'
import type { DashboardData, HistoryData } from '../types'
import { RISK_COLORS } from '../types'

export function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [history, setHistory] = useState<HistoryData | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = useCallback(() => {
    setLoading(true)
    Promise.all([api.dashboard(), api.history()])
      .then(([dash, hist]) => {
        setData(dash)
        setHistory(hist)
        setError('')
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Failed to load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
    const handler = () => load()
    window.addEventListener('floodsafe:refresh', handler)
    return () => window.removeEventListener('floodsafe:refresh', handler)
  }, [load])

  if (loading && !data) return <Loading label="Loading operations dashboard…" />
  if (error) return <ErrorState message={error} />
  if (!data) return null

  const stats = data.stats
  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Monitored areas" value={stats.monitored_areas} tone="cyan" />
        <StatCard label="High risk" value={stats.high_risk} tone="orange" />
        <StatCard label="Extreme risk" value={stats.extreme_risk} tone="red" />
        <StatCard label="Active alerts" value={stats.active_alerts} />
        <StatCard label="Available shelters" value={stats.available_shelters} tone="green" />
        <StatCard
          label="People potentially affected"
          value={stats.people_potentially_affected.toLocaleString()}
        />
        <StatCard
          label="Average flood probability"
          value={`${(stats.average_flood_probability * 100).toFixed(0)}%`}
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-3">
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Flood-risk distribution</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={data.risk_distribution} dataKey="count" nameKey="level" innerRadius={50} outerRadius={80}>
                  {data.risk_distribution.map((item) => (
                    <Cell key={item.level} fill={RISK_COLORS[item.level] || '#64748b'} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm xl:col-span-2">
          <h2 className="mb-3 font-semibold">Rainfall trend (demo region)</h2>
          <div className="h-64">
            <ResponsiveContainer>
              <LineChart data={history?.rainfall_trend || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="rainfall_mm" stroke="#0e7490" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">River-level trend</h2>
          <div className="h-56">
            <ResponsiveContainer>
              <LineChart data={history?.river_trend || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="river_level" stroke="#1d4ed8" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Historical flood events by area</h2>
          <div className="h-56">
            <ResponsiveContainer>
              <BarChart data={history?.flood_frequency || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="location" tick={{ fontSize: 10 }} interval={0} angle={-25} textAnchor="end" height={70} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="events" fill="#b45309" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">Recent alerts</h2>
          <div className="max-h-80 space-y-2 overflow-auto">
            {data.recent_alerts.length === 0 ? (
              <p className="text-sm text-slate-500">No active alerts for this scenario.</p>
            ) : (
              data.recent_alerts.map((alert) => (
                <div key={alert.id} className="rounded-lg border border-slate-100 p-3">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-semibold">{alert.title}</p>
                    <span className="text-[11px] font-medium text-slate-500">{alert.alert_type}</span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">{alert.message}</p>
                </div>
              ))
            )}
          </div>
        </section>
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 font-semibold">AI recommendations</h2>
          <div className="space-y-2">
            {data.recommendations.length === 0 ? (
              <p className="text-sm text-slate-500">No high-risk recommendations right now.</p>
            ) : (
              data.recommendations.map((item) => (
                <div key={`${item.location}-${item.probability}`} className="rounded-lg border border-slate-100 p-3">
                  <div className="flex items-center justify-between">
                    <p className="font-medium">{item.location}</p>
                    <RiskBadge level={item.risk_level} />
                  </div>
                  <p className="mt-1 text-xs text-slate-600">{item.action}</p>
                </div>
              ))
            )}
          </div>
        </section>
      </div>

      <section className="overflow-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Area</th>
              <th className="px-4 py-3">Risk</th>
              <th className="px-4 py-3">Probability</th>
              <th className="px-4 py-3">Rainfall</th>
              <th className="px-4 py-3">River</th>
              <th className="px-4 py-3">Population</th>
            </tr>
          </thead>
          <tbody>
            {data.zones.map((zone) => (
              <tr key={zone.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium">{zone.name}</td>
                <td className="px-4 py-2">
                  <RiskBadge level={zone.risk_level} />
                </td>
                <td className="px-4 py-2">{(zone.probability * 100).toFixed(0)}%</td>
                <td className="px-4 py-2">{zone.rainfall_mm} mm</td>
                <td className="px-4 py-2">{zone.river_level} m</td>
                <td className="px-4 py-2">{zone.population.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}
