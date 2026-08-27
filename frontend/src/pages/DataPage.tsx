import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api'
import { EmptyState, ErrorState, Loading } from '../components/ui'

type Analysis = {
  filename?: string
  row_count?: number
  column_count?: number
  columns?: { name: string; dtype: string }[]
  missing_values?: Record<string, number>
  statistics?: Record<string, { mean: number; min: number; max: number; std: number }>
  preview?: Record<string, unknown>[]
  charts?: { column: string; values: number[] }[]
  error?: string
}

export function DataPage() {
  const [builtin, setBuiltin] = useState<Analysis | null>(null)
  const [uploaded, setUploaded] = useState<Analysis | null>(null)
  const [datasets, setDatasets] = useState<Record<string, unknown>[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.builtinData(), api.dataStats()])
      .then(([b, s]) => {
        setBuiltin(b as Analysis)
        setDatasets(s.datasets)
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Could not load datasets'))
      .finally(() => setLoading(false))
  }, [])

  async function onUpload(file: File | undefined) {
    if (!file) return
    setError('')
    try {
      const result = (await api.uploadCsv(file)) as Analysis
      setUploaded(result)
      const stats = await api.dataStats()
      setDatasets(stats.datasets)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    }
  }

  if (loading) return <Loading label="Loading datasets…" />

  const active = uploaded || builtin

  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="font-semibold">Upload CSV</h2>
        <p className="mt-1 text-sm text-slate-500">
          Files are validated before analysis. Only CSV up to 5 MB is accepted. Malformed files will be rejected
          without crashing the application.
        </p>
        <input
          type="file"
          accept=".csv,text/csv"
          className="mt-3 block text-sm"
          onChange={(event) => onUpload(event.target.files?.[0])}
        />
      </section>
      {error ? <ErrorState message={error} /> : null}

      {active ? <AnalysisPanel title={uploaded ? 'Uploaded dataset' : 'Built-in training dataset'} data={active} /> : <EmptyState message="No dataset available." />}

      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="mb-3 font-semibold">Stored uploads</h2>
        {datasets.length === 0 ? (
          <EmptyState message="No uploaded files yet." />
        ) : (
          <ul className="space-y-2 text-sm">
            {datasets.map((item) => (
              <li key={String(item.id)} className="rounded border border-slate-100 px-3 py-2">
                {String(item.filename)} · {String(item.row_count)} rows · {String(item.column_count)} columns
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}

function AnalysisPanel({ title, data }: { title: string; data: Analysis }) {
  return (
    <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h2 className="font-semibold">{title}</h2>
      <div className="grid gap-3 sm:grid-cols-3">
        <p className="rounded bg-slate-50 p-3 text-sm">Rows: {data.row_count}</p>
        <p className="rounded bg-slate-50 p-3 text-sm">Columns: {data.column_count}</p>
        <p className="rounded bg-slate-50 p-3 text-sm">File: {data.filename || 'upload'}</p>
      </div>
      <div className="overflow-auto">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-3 py-2">Column</th>
              <th className="px-3 py-2">Type</th>
              <th className="px-3 py-2">Missing</th>
            </tr>
          </thead>
          <tbody>
            {(data.columns || []).map((col) => (
              <tr key={col.name} className="border-t">
                <td className="px-3 py-2">{col.name}</td>
                <td className="px-3 py-2">{col.dtype}</td>
                <td className="px-3 py-2">{data.missing_values?.[col.name] ?? 0}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data.statistics ? (
        <div className="overflow-auto">
          <h3 className="mb-2 text-sm font-semibold">Numeric statistics</h3>
          <table className="min-w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-3 py-2">Column</th>
                <th className="px-3 py-2">Mean</th>
                <th className="px-3 py-2">Std</th>
                <th className="px-3 py-2">Min</th>
                <th className="px-3 py-2">Max</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(data.statistics).map(([name, stats]) => (
                <tr key={name} className="border-t">
                  <td className="px-3 py-2">{name}</td>
                  <td className="px-3 py-2">{stats.mean.toFixed(2)}</td>
                  <td className="px-3 py-2">{stats.std.toFixed(2)}</td>
                  <td className="px-3 py-2">{stats.min.toFixed(2)}</td>
                  <td className="px-3 py-2">{stats.max.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
      {data.charts?.[0] ? (
        <div className="h-56">
          <ResponsiveContainer>
            <BarChart data={data.charts[0].values.map((value, index) => ({ i: index + 1, value }))}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="i" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#0e7490" name={data.charts[0].column} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : null}
      <div className="overflow-auto">
        <h3 className="mb-2 text-sm font-semibold">Preview</h3>
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              {(data.columns || []).map((col) => (
                <th key={col.name} className="px-2 py-1">
                  {col.name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(data.preview || []).map((row, index) => (
              <tr key={index} className="border-t">
                {(data.columns || []).map((col) => (
                  <td key={col.name} className="px-2 py-1">
                    {String(row[col.name] ?? '')}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
