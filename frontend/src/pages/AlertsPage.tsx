import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import { EmptyState, ErrorState, Loading, RiskBadge } from '../components/ui'
import type { AlertItem, LocationItem } from '../types'

export function AlertsPage() {
  const [alerts, setAlerts] = useState<AlertItem[]>([])
  const [locations, setLocations] = useState<LocationItem[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [showAll, setShowAll] = useState(false)
  const [form, setForm] = useState({
    location_id: 0,
    alert_type: 'WARNING',
    title: '',
    message: '',
    probability: 0.4,
    recommended_action: 'Monitor local bulletins.',
  })

  const load = useCallback(() => {
    setLoading(true)
    Promise.all([api.alerts(!showAll), api.locations()])
      .then(([a, l]) => {
        setAlerts(a)
        setLocations(l)
        if (!form.location_id && l[0]) setForm((prev) => ({ ...prev, location_id: l[0].id }))
        setError('')
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Could not load alerts'))
      .finally(() => setLoading(false))
  }, [showAll, form.location_id])

  useEffect(() => {
    load()
    const handler = () => load()
    window.addEventListener('floodsafe:refresh', handler)
    return () => window.removeEventListener('floodsafe:refresh', handler)
  }, [load])

  async function acknowledge(id: number) {
    await api.ackAlert(id)
    load()
  }

  async function createAlert() {
    try {
      await api.createAlert(form)
      setForm((prev) => ({ ...prev, title: '', message: '' }))
      load()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Could not create alert')
    }
  }

  if (loading && alerts.length === 0) return <Loading label="Loading alert feed…" />

  return (
    <div className="grid gap-5 xl:grid-cols-3">
      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm xl:col-span-2">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="font-semibold">Alert feed</h2>
          <label className="text-xs">
            <input type="checkbox" className="mr-2" checked={showAll} onChange={(event) => setShowAll(event.target.checked)} />
            Include acknowledged
          </label>
        </div>
        {error ? <ErrorState message={error} /> : null}
        {alerts.length === 0 ? (
          <EmptyState message="No alerts for the current filter." />
        ) : (
          <div className="space-y-3">
            {alerts.map((alert) => (
              <article key={alert.id} className="rounded-lg border border-slate-200 p-4">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <p className="text-xs font-semibold uppercase text-slate-500">{alert.alert_type}</p>
                    <h3 className="font-semibold">{alert.title}</h3>
                    <p className="text-sm text-slate-600">{alert.location}</p>
                  </div>
                  <RiskBadge
                    level={
                      alert.alert_type.includes('EXTREME')
                        ? 'EXTREME'
                        : alert.alert_type.includes('HIGH')
                          ? 'HIGH'
                          : alert.alert_type === 'WARNING'
                            ? 'MODERATE'
                            : 'LOW'
                    }
                  />
                </div>
                <p className="mt-2 text-sm">{alert.message}</p>
                <p className="mt-2 text-sm text-slate-600">
                  Probability {(alert.probability * 100).toFixed(0)}% · {alert.recommended_action}
                </p>
                <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
                  <span>{new Date(alert.created_at).toLocaleString()}</span>
                  {alert.is_active ? (
                    <button type="button" className="rounded border px-2 py-1" onClick={() => acknowledge(alert.id)}>
                      Acknowledge
                    </button>
                  ) : (
                    <span>Acknowledged</span>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="mb-3 font-semibold">Create operator alert</h2>
        <div className="space-y-3 text-sm">
          <select
            className="w-full rounded-md border px-3 py-2"
            value={form.location_id}
            onChange={(event) => setForm((prev) => ({ ...prev, location_id: Number(event.target.value) }))}
          >
            {locations.map((loc) => (
              <option key={loc.id} value={loc.id}>
                {loc.name}
              </option>
            ))}
          </select>
          <select
            className="w-full rounded-md border px-3 py-2"
            value={form.alert_type}
            onChange={(event) => setForm((prev) => ({ ...prev, alert_type: event.target.value }))}
          >
            {['INFO', 'WARNING', 'HIGH RISK', 'EXTREME RISK'].map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
          <input
            className="w-full rounded-md border px-3 py-2"
            placeholder="Title"
            value={form.title}
            onChange={(event) => setForm((prev) => ({ ...prev, title: event.target.value }))}
          />
          <textarea
            className="w-full rounded-md border px-3 py-2"
            placeholder="Message"
            rows={4}
            value={form.message}
            onChange={(event) => setForm((prev) => ({ ...prev, message: event.target.value }))}
          />
          <button type="button" className="w-full rounded-lg bg-[#0e7490] py-2 font-semibold text-white" onClick={createAlert}>
            Publish alert
          </button>
        </div>
      </section>
    </div>
  )
}
