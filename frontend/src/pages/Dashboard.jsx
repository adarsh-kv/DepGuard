import { RefreshCw } from 'lucide-react'
import Header from '../components/Header'
import StatusCard from '../components/StatusCard'
import StatusBadge from '../components/StatusBadge'
import EmptyState from '../components/EmptyState'
import useResource from '../hooks/useResource'
import { API_BASE_URL, getDatabaseHealth, getHealth } from '../services/api'
import { displayText, formatDate, sortNewestFirst } from '../utils/format'

const NOT_AVAILABLE_YET = [
  'Transitive dependency resolution',
  'Outdated dependency detection',
  'Dependency conflict detection',
  'Failure risk prediction',
]

export default function Dashboard({ analyses, onNavigate, onOpenAnalysis }) {
  const backend = useResource(getHealth)
  const database = useResource(getDatabaseHealth)
  const recent = sortNewestFirst(analyses.data ?? []).slice(0, 5)

  function recheck() {
    backend.reload()
    database.reload()
    analyses.reload()
  }

  return (
    <>
      <Header title="Overview" description="Connection status and your most recent Maven analyses.">
        <button
          type="button"
          onClick={recheck}
          className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          <RefreshCw className="size-4" aria-hidden="true" />
          Refresh
        </button>
      </Header>

      <section aria-labelledby="status-heading" className="mb-8">
        <h2 id="status-heading" className="mb-2 text-sm font-semibold text-slate-900">
          System status
        </h2>
        <div className="divide-y divide-slate-200 rounded-md border border-slate-200 bg-white">
          <StatusCard
            label="Backend API"
            status={backend.status}
            detail={backend.status === 'error' ? backend.error : API_BASE_URL}
          />
          <StatusCard
            label="MySQL database"
            status={database.status}
            detail={database.status === 'error' ? database.error : undefined}
          />
        </div>
      </section>

      <section aria-labelledby="recent-heading" className="mb-8">
        <div className="mb-2 flex items-center justify-between">
          <h2 id="recent-heading" className="text-sm font-semibold text-slate-900">
            Recent analyses
          </h2>
          {recent.length > 0 && (
            <button
              type="button"
              onClick={() => onNavigate('history')}
              className="text-sm font-medium text-indigo-600 hover:text-indigo-800"
            >
              View all
            </button>
          )}
        </div>

        {analyses.status === 'loading' && !analyses.data && (
          <p className="text-sm text-slate-600">Loading analyses…</p>
        )}
        {analyses.status === 'error' && (
          <p role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            Could not load analyses. {analyses.error}
          </p>
        )}
        {analyses.status === 'success' && recent.length === 0 && (
          <EmptyState
            title="No analyses yet"
            action={
              <button
                type="button"
                onClick={() => onNavigate('new-analysis')}
                className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700"
              >
                Analyse a pom.xml
              </button>
            }
          >
            Upload a Maven pom.xml to extract its dependencies. Results will appear here.
          </EmptyState>
        )}
        {recent.length > 0 && (
          <div className="overflow-x-auto rounded-md border border-slate-200 bg-white">
            <table className="w-full min-w-[36rem] text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <tr>
                  <th scope="col" className="px-3 py-2 font-medium">ID</th>
                  <th scope="col" className="px-3 py-2 font-medium">Project</th>
                  <th scope="col" className="px-3 py-2 font-medium">Status</th>
                  <th scope="col" className="px-3 py-2 font-medium">Started</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recent.map((item) => (
                  <tr key={item.analysis_id} className="hover:bg-slate-50">
                    <td className="px-3 py-2 tabular-nums">{item.analysis_id}</td>
                    <td className="px-3 py-2">
                      <button
                        type="button"
                        onClick={() => onOpenAnalysis(item.analysis_id)}
                        className="font-medium text-indigo-600 hover:text-indigo-800 hover:underline"
                      >
                        {displayText(item.project_name, 'Unnamed project')}
                      </button>
                    </td>
                    <td className="px-3 py-2"><StatusBadge status={item.analysis_status} /></td>
                    <td className="px-3 py-2 text-slate-600">{formatDate(item.started_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section aria-labelledby="planned-heading">
        <h2 id="planned-heading" className="mb-1 text-sm font-semibold text-slate-900">
          Planned, not available yet
        </h2>
        <p className="mb-2 text-sm text-slate-600">
          These parts of DepGuard are still under development and are not part of this version.
        </p>
        <ul className="list-inside list-disc text-sm text-slate-600">
          {NOT_AVAILABLE_YET.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>
    </>
  )
}
