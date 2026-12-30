import { useState } from 'react'
import { CheckCircle2 } from 'lucide-react'
import Header from '../components/Header'
import UploadForm from '../components/UploadForm'
import WarningList from '../components/WarningList'
import DependencyTable from '../components/DependencyTable'
import { uploadPom } from '../services/api'
import { displayText, formatBytes } from '../utils/format'

export default function NewAnalysis({ onUploaded, onNavigate }) {
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  async function handleSubmit(values) {
    setUploading(true)
    setError(null)
    setResult(null)
    try {
      const data = await uploadPom(values)
      setResult(data)
      onUploaded(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  const dependencies = Array.isArray(result?.dependencies) ? result.dependencies : []

  return (
    <>
      <Header
        title="New analysis"
        description="Upload a Maven pom.xml to extract its direct dependencies."
      />

      <div className="max-w-2xl">
        <UploadForm onSubmit={handleSubmit} uploading={uploading} />
      </div>

      {error && (
        <p role="alert" className="mt-6 max-w-2xl rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
          <span className="font-medium">Analysis failed.</span> {error}
        </p>
      )}

      {result && (
        <section aria-labelledby="result-heading" className="mt-8 space-y-4">
          <div role="status" className="flex items-start gap-2 text-sm text-emerald-800">
            <CheckCircle2 className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
            <p>{displayText(result.message, 'Analysis completed.')}</p>
          </div>

          <h2 id="result-heading" className="sr-only">Analysis result</h2>
          <dl className="grid max-w-3xl grid-cols-2 gap-x-6 gap-y-3 rounded-md border border-slate-200 bg-white px-4 py-3 text-sm sm:grid-cols-4">
            <div>
              <dt className="text-slate-500">Analysis ID</dt>
              <dd className="font-medium tabular-nums">{displayText(result.analysis_id)}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Project</dt>
              <dd className="font-medium break-words">{displayText(result.project_name, 'Unnamed project')}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Dependencies found</dt>
              <dd className="font-medium tabular-nums">{displayText(result.dependency_count)}</dd>
            </div>
            <div>
              <dt className="text-slate-500">File size</dt>
              <dd className="font-medium">{formatBytes(result.file_size_bytes)}</dd>
            </div>
          </dl>

          <WarningList warnings={result.warnings} />

          {dependencies.length > 0 ? (
            <>
              <DependencyTable dependencies={dependencies} />
              <button
                type="button"
                onClick={() => onNavigate('dependencies')}
                className="text-sm font-medium text-indigo-600 hover:text-indigo-800"
              >
                Open in Dependencies to search and filter
              </button>
            </>
          ) : (
            <p className="text-sm text-slate-600">No dependencies were extracted from this file.</p>
          )}
        </section>
      )}
    </>
  )
}
