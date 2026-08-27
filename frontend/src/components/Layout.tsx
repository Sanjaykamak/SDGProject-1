import type { ReactNode } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  Activity,
  AlertTriangle,
  Database,
  History,
  Info,
  LayoutDashboard,
  Map as MapIcon,
  Route,
  Waves,
} from 'lucide-react'
import { useEffect, useState } from 'react'
import { api } from '../api'
import { Disclaimer } from './ui'

const NAV = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/flood-prediction', label: 'Flood Prediction', icon: Waves },
  { to: '/map', label: 'Risk Map', icon: MapIcon },
  { to: '/evacuation', label: 'Evacuation', icon: Route },
  { to: '/history', label: 'History', icon: History },
  { to: '/data', label: 'Data', icon: Database },
  { to: '/alerts', label: 'Alerts', icon: AlertTriangle },
  { to: '/about', label: 'About & SDGs', icon: Info },
]

export function Layout({ children }: { children: ReactNode }) {
  const location = useLocation()
  const [scenarios, setScenarios] = useState<{ id: string; label: string }[]>([])
  const [scenario, setScenario] = useState('heavy_rainfall')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [open, setOpen] = useState(false)

  useEffect(() => {
    api.scenarios().then(setScenarios).catch(() => setScenarios([]))
  }, [])

  async function applyScenario(id: string) {
    setBusy(true)
    setNotice('')
    try {
      const result = await api.applyScenario(id)
      setScenario(id)
      setNotice(result.message)
      window.dispatchEvent(new Event('floodsafe:refresh'))
    } catch (error) {
      setNotice(error instanceof Error ? error.message : 'Scenario failed')
    } finally {
      setBusy(false)
    }
  }

  const title = NAV.find((item) => item.to === location.pathname)?.label ?? 'AI FloodSafe'

  return (
    <div className="min-h-screen bg-[#e8eef4] text-slate-800">
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col bg-[#10243d] text-slate-100 lg:flex">
        <div className="flex items-center gap-3 border-b border-white/10 px-5 py-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-cyan-500 text-lg font-bold text-[#10243d]">
            FS
          </div>
          <div>
            <p className="text-sm font-semibold tracking-wide">AI FloodSafe</p>
            <p className="text-[11px] text-cyan-200/80">Kochi hyperlocal demo</p>
          </div>
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto p-3">
          {NAV.map((item) => {
            const Icon = item.icon
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm ${
                    isActive ? 'bg-cyan-500/20 text-white' : 'text-slate-300 hover:bg-white/5'
                  }`
                }
              >
                <Icon size={16} />
                {item.label}
              </NavLink>
            )
          })}
        </nav>
        <div className="border-t border-white/10 p-4 text-[11px] leading-relaxed text-slate-400">
          Decision-support prototype. Not an official warning system.
        </div>
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
          <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
            <div className="flex items-center gap-3">
              <button
                className="rounded-md border border-slate-200 px-2 py-1 text-sm lg:hidden"
                onClick={() => setOpen((v) => !v)}
                type="button"
              >
                Menu
              </button>
              <div>
                <div className="flex items-center gap-2 text-sm text-slate-500">
                  <Activity size={14} />
                  Operations console
                </div>
                <h1 className="text-lg font-semibold text-slate-900">{title}</h1>
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <label className="text-xs font-medium text-slate-500">Demo scenario</label>
              <select
                className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
                value={scenario}
                disabled={busy}
                onChange={(event) => applyScenario(event.target.value)}
              >
                {scenarios.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
          {notice ? (
            <div className="border-t border-cyan-100 bg-cyan-50 px-4 py-2 text-sm text-cyan-900 sm:px-6">{notice}</div>
          ) : null}
        </header>

        {open ? (
          <div className="border-b border-slate-200 bg-[#10243d] p-3 lg:hidden">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setOpen(false)}
                className="block rounded px-3 py-2 text-sm text-slate-100"
              >
                {item.label}
              </NavLink>
            ))}
          </div>
        ) : null}

        <main className="px-4 py-5 sm:px-6">
          <Disclaimer />
          {children}
        </main>
      </div>
    </div>
  )
}
