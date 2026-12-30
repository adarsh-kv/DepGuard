import { useCallback, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import Header from '../components/Header'
import EmptyState from '../components/EmptyState'
import StatusBadge from '../components/StatusBadge'
import WarningList from '../components/WarningList'
import useResource from '../hooks/useResource'
import { getAnalysis } from '../services/api'
import { displayText, formatDate, sortNewestFirst } from '../utils/format'

function AnalysisDetail({ analysisId, onOpenDependencies }) {
  const fetcher = useCallback((signal) => getAnalysis(analysisId, signal), [analysisId])
  const { status, data, error } = useResource(fetcher)

  if (status === 'loading') return <p className="text-sm text-slate-600">Loading details…</p>
  if (status === 'error') {
    return (
      <p role="alert" className="text-sm text-red-800">
        Could not load analysis #{analysisId}. {error}
      </p>
    )
  }

  const hasDependencies = Array.isArray(data.dependencies)
  const rows = [
    ['Analysis ID', displayText(data.analysis_id)],
    ['Project', displayText(data.project_name, 'Unnamed project')],
    ['POM file', displayText(data.pom_file_name)],
    ['Started', formatDate(data.started_at)],
    ['Completed', formatDate(data.completed_at)],
  ]

  return (
    <div className="space-y-4">
      <dl className="space-y-2 text-sm">
        {rows.map(([label, value]) => (
          <div key={label} className="flex justify-between gap-4">
            <dt className="text-slate-500">{label}</dt>
            <dd className="text-right font-medium break-words">{value}</dd>
          </div>
        ))}
        <div className="flex justify-between gap-4">
          <dt className="text-slate-500">Status</dt>
          <dd><StatusBadge status={data.analysis_status} /></dd>
        </div>
      </dl>

      {data.error_message && (
        <p className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm break-words text-red-800">
          {data.error_message}
        </p>
      )}

      <WarningList warnings={data.warnings} />

      {hasDependencies ? (
        <button
          type="button"
          onClick={() =>
            onOpenDependencies({
              analysisId: data.analysis_id ?? analysisId,
              projectName: data.project_name,
              dependencies: data.dependencies,
              warnings: data.warnings,
            })
          }
          className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700"
        >
          View {data.dependencies.length} dependencies
        </button>
      ) : (
        <p className="text-sm text-slate-600">
          The backend did not include a dependency list for this analysis.
        </p>
      )}
    </div>
  )
}

export default function AnalysisHistory({ analyses, selectedId, onSelect, onOpenDependencies }) {
  const [localSelected, setLocalSelected] = useState(null)
  const activeId = localSelected ?? selectedId
  const items = sortNewestFirst(analyses.data ?? [])

  function select(id) {
    setLocalSelected(id)
    onSelect(id)
  }

  return (
    <>
      <Header title="Analysis history" description="Every pom.xml analysed so far, newest first.">
        <button
          type="button"
          onClick={analyses.reload}
          className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          <RefreshCw className="size-4" aria-hidden="true" />
          Refresh
        </button>
      </Header>

      {analyses.status === 'loading' && !analyses.data && (
        <p className="text-sm text-slate-600">Loading analyses…</p>
      )}
      {analyses.status === 'error' && (
        <p role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
          Could not load analysis history. {analyses.error}
        </p>
      )}
      {analyses.status === 'success' && items.length === 0 && (
        <EmptyState title="No analyses yet">
          Analyses appear here after you upload a pom.xml.
        </EmptyState>
      )}

      {items.length > 0 && (
        <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_20rem]">
          <div className="overflow-x-auto rounded-md border border-slate-200 bg-white">
            <table className="w-full min-w-[34rem] text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <tr>
                  <th scope="col" className="px-3 py-2 font-medium">ID</th>
                  <th scope="col" className="px-3 py-2 font-medium">Project</th>
                  <th scope="col" className="px-3 py-2 font-medium">POM file</th>
                  <th scope="col" className="px-3 py-2 font-medium">Status</th>
                  <th scope="col" className="px-3 py-2 font-medium">Started</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.map((item) => {
                  const selected = item.analysis_id === activeId
                  return (
                    <tr
                      key={item.analysis_id}
                      onClick={() => select(item.analysis_id)}
                      className={`cursor-pointer ${selected ? 'bg-indigo-50' : 'hover:bg-slate-50'}`}
                    >
                      <td className="px-3 py-2 tabular-nums">{item.analysis_id}</td>
                      <td className="px-3 py-2">
                        <button
                          type="button"
                          onClick={(event) => {
                            event.stopPropagation()
                            select(item.analysis_id)
                          }}
                          aria-pressed={selected}
                          className="text-left font-medium text-indigo-600 hover:text-indigo-800 hover:underline"
                        >
                          {displayText(item.project_name, 'Unnamed project')}
                        </button>
                      </td>
                      <td className="px-3 py-2 font-mono text-xs">{displayText(item.pom_file_name)}</td>
                      <td className="px-3 py-2"><StatusBadge status={item.analysis_status} /></td>
                      <td className="px-3 py-2 text-slate-600">{formatDate(item.started_at)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          <aside aria-label="Analysis details" className="rounded-md border border-slate-200 bg-white p-4">
            {activeId === null ? (
              <p className="text-sm text-slate-600">Select an analysis to see its details.</p>
            ) : (
              <AnalysisDetail key={activeId} analysisId={activeId} onOpenDependencies={onOpenDependencies} />
            )}
          </aside>
        </div>
      )}
    </>
  )
}
