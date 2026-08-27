export function Disclaimer() {
  return (
    <div className="mb-5 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-950">
      <strong>Disclaimer:</strong> AI FloodSafe is a decision-support prototype. Predictions are
      estimates and should not replace official emergency alerts or instructions from local
      authorities. Model outputs are not guaranteed to be correct.
    </div>
  )
}

export function Loading({ label = 'Loading…' }: { label?: string }) {
  return (
    <div className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-4 py-6 text-slate-600">
      <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-cyan-700" />
      {label}
    </div>
  )
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">{message}</div>
  )
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="rounded-lg border border-dashed border-slate-300 bg-white px-4 py-8 text-center text-sm text-slate-500">
      {message}
    </div>
  )
}

export function RiskBadge({ level }: { level: string }) {
  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold risk-${level}`}>
      {level}
    </span>
  )
}

export function StatCard({
  label,
  value,
  hint,
  tone = 'slate',
}: {
  label: string
  value: string | number
  hint?: string
  tone?: 'slate' | 'red' | 'orange' | 'green' | 'cyan'
}) {
  const tones = {
    slate: 'border-slate-200',
    red: 'border-red-200',
    orange: 'border-orange-200',
    green: 'border-emerald-200',
    cyan: 'border-cyan-200',
  }
  return (
    <div className={`rounded-xl border bg-white p-4 shadow-sm ${tones[tone]}`}>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold text-slate-900">{value}</p>
      {hint ? <p className="mt-1 text-xs text-slate-500">{hint}</p> : null}
    </div>
  )
}
