import { useState } from 'react'
import { FileUp, Loader2 } from 'lucide-react'
import { formatBytes } from '../utils/format'

const REQUIRED_NAME = 'pom.xml'
const MAX_BYTES = 5 * 1024 * 1024

export default function UploadForm({ onSubmit, uploading }) {
  const [file, setFile] = useState(null)
  const [projectName, setProjectName] = useState('')
  const [fileError, setFileError] = useState(null)
  const [dragging, setDragging] = useState(false)

  function chooseFile(candidate) {
    if (!candidate) return
    setFile(null)
    if (candidate.name !== REQUIRED_NAME) {
      setFileError(`The file must be named exactly ${REQUIRED_NAME}. You selected "${candidate.name}".`)
    } else if (candidate.size === 0) {
      setFileError('The selected file is empty.')
    } else if (candidate.size > MAX_BYTES) {
      setFileError(`The file is ${formatBytes(candidate.size)}. The maximum size is 5 MB.`)
    } else {
      setFileError(null)
      setFile(candidate)
    }
  }

  function handleDrop(event) {
    event.preventDefault()
    setDragging(false)
    chooseFile(event.dataTransfer.files?.[0])
  }

  function handleSubmit(event) {
    event.preventDefault()
    if (!file || uploading) return
    onSubmit({ file, projectName: projectName.trim() })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label
          htmlFor="pom-file"
          onDragOver={(event) => {
            event.preventDefault()
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          className={`flex cursor-pointer flex-col items-center rounded-md border border-dashed px-6 py-8 text-center has-[input:focus-visible]:outline-2 has-[input:focus-visible]:outline-offset-2 has-[input:focus-visible]:outline-indigo-600 ${
            dragging ? 'border-indigo-500 bg-indigo-50' : 'border-slate-300 bg-white hover:bg-slate-50'
          }`}
        >
          <FileUp className="size-6 text-slate-400" aria-hidden="true" />
          <span className="mt-2 text-sm font-medium text-slate-900">
            Drop pom.xml here or <span className="text-indigo-600 underline">browse</span>
          </span>
          <span className="mt-1 text-sm text-slate-600">Maven projects only. Maximum 5 MB.</span>
          <input
            id="pom-file"
            type="file"
            accept=".xml"
            className="sr-only"
            disabled={uploading}
            onChange={(event) => {
              chooseFile(event.target.files?.[0])
              event.target.value = ''
            }}
          />
        </label>

        {file && (
          <p className="mt-2 text-sm text-slate-700">
            Selected: <span className="font-mono">{file.name}</span> ({formatBytes(file.size)})
          </p>
        )}
        {fileError && (
          <p role="alert" className="mt-2 text-sm text-red-700">
            {fileError}
          </p>
        )}
      </div>

      <div>
        <label htmlFor="project-name" className="block text-sm font-medium text-slate-900">
          Project name <span className="font-normal text-slate-500">(optional)</span>
        </label>
        <input
          id="project-name"
          type="text"
          value={projectName}
          onChange={(event) => setProjectName(event.target.value)}
          disabled={uploading}
          maxLength={255}
          placeholder="e.g. Payment service"
          className="mt-1 block w-full max-w-sm rounded-md border border-slate-300 bg-white px-3 py-2 text-sm placeholder:text-slate-400 disabled:bg-slate-100"
        />
      </div>

      <button
        type="submit"
        disabled={!file || uploading}
        className="inline-flex items-center gap-2 rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
      >
        {uploading && <Loader2 className="size-4 animate-spin" aria-hidden="true" />}
        {uploading ? 'Analysing…' : 'Analyse pom.xml'}
      </button>
    </form>
  )
}
