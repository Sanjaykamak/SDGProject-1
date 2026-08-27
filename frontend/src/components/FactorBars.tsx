import type { Factor } from '../types'

export function FactorBars({ factors }: { factors: Factor[] }) {
  const top = factors.slice(0, 8)
  return (
    <div className="space-y-3">
      {top.map((factor) => (
        <div key={factor.feature}>
          <div className="mb-1 flex items-center justify-between text-sm">
            <span className="font-medium text-slate-700">{factor.label}</span>
            <span className="text-xs text-slate-500">
              {factor.display_value} · {factor.direction === 'increases' ? 'raises risk' : 'lowers risk'}
            </span>
          </div>
          <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
            <div
              className={`h-full rounded-full ${factor.direction === 'increases' ? 'bg-orange-500' : 'bg-emerald-500'}`}
              style={{ width: `${Math.max(6, factor.impact * 100)}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}
