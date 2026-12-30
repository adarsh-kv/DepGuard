import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import NewAnalysis from './pages/NewAnalysis'
import Dependencies from './pages/Dependencies'
import AnalysisHistory from './pages/AnalysisHistory'
import useResource from './hooks/useResource'
import { getAnalyses } from './services/api'

export default function App() {
  const [page, setPage] = useState('overview')
  const [selectedId, setSelectedId] = useState(null)
  const [dependencySource, setDependencySource] = useState(null)

  // One shared request for the history list, used by Overview and History.
  const analyses = useResource(getAnalyses)

  function handleUploaded(result) {
    setSelectedId(result.analysis_id ?? null)
    setDependencySource({
      analysisId: result.analysis_id,
      projectName: result.project_name,
      dependencies: Array.isArray(result.dependencies) ? result.dependencies : [],
      warnings: result.warnings,
    })
    analyses.reload()
  }

  function openAnalysis(id) {
    setSelectedId(id)
    setPage('history')
  }

  function openDependencies(source) {
    setDependencySource(source)
    setPage('dependencies')
  }

  return (
    <div className="min-h-screen lg:pl-56">
      <Sidebar page={page} onNavigate={setPage} />
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-8 sm:py-8">
        {page === 'overview' && (
          <Dashboard analyses={analyses} onNavigate={setPage} onOpenAnalysis={openAnalysis} />
        )}
        {page === 'new-analysis' && <NewAnalysis onUploaded={handleUploaded} onNavigate={setPage} />}
        {page === 'dependencies' && <Dependencies source={dependencySource} onNavigate={setPage} />}
        {page === 'history' && (
          <AnalysisHistory
            analyses={analyses}
            selectedId={selectedId}
            onSelect={setSelectedId}
            onOpenDependencies={openDependencies}
          />
        )}
      </main>
    </div>
  )
}
