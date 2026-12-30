import { useState } from 'react'
import Header from '../components/Header'
import EmptyState from '../components/EmptyState'
import WarningList from '../components/WarningList'
import DependencyTable from '../components/DependencyTable'
import { displayText } from '../utils/format'

export default function Dependencies({ source, onNavigate }) {
  const [query, setQuery] = useState('')

  if (!source) {
    return (
      <>
        <Header title="Dependencies" description="Dependencies extracted from a pom.xml." />
        <EmptyState
          title="No dependencies to show"
          action={
            <div className="flex justify-center gap-3">
              <button
                type="button"
                onClick={() => onNavigate('new-analysis')}
                className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700"
              >
                Analyse a pom.xml
              </button>
              <button
                type="button"
                onClick={() => onNavigate('history')}
                className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Open from history
              </button>
            </div>
          }
        >
          Upload a pom.xml, or open an earlier analysis from the history.
        </EmptyState>
      </>
    )
  }

  const needle = query.trim().toLowerCase()
  const visible = needle
    ? source.dependencies.filter((dependency) =>
        `${dependency.group_id ?? ''}:${dependency.artifact_id ?? ''}`.toLowerCase().includes(needle),
      )
    : source.dependencies

  return (
    <>
      <Header
        title="Dependencies"
        description={`${displayText(source.projectName, 'Unnamed project')} · analysis #${source.analysisId}`}
      />

      <div className="space-y-4">
        <WarningList warnings={source.warnings} />

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <label htmlFor="dependency-search" className="sr-only">
              Filter dependencies by group or artifact
            </label>
            <input
              id="dependency-search"
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Filter by group or artifact"
              className="w-72 max-w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm placeholder:text-slate-400"
            />
          </div>
          <p className="text-sm text-slate-600" aria-live="polite">
            Showing {visible.length} of {source.dependencies.length}
          </p>
        </div>

        {visible.length > 0 ? (
          <DependencyTable dependencies={visible} />
        ) : (
          <EmptyState title={source.dependencies.length === 0 ? 'No dependencies in this analysis' : 'No matching dependencies'}>
            {source.dependencies.length === 0
              ? 'The backend did not extract any dependencies from this pom.xml.'
              : 'Try a different group or artifact name.'}
          </EmptyState>
        )}
      </div>
    </>
  )
}
