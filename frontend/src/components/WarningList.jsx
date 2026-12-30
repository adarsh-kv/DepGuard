import { TriangleAlert } from 'lucide-react'

export default function WarningList({ warnings }) {
  if (!Array.isArray(warnings) || warnings.length === 0) return null
  return (
    <section
      aria-label="Warnings"
      className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3"
    >
      <h3 className="flex items-center gap-2 text-sm font-medium text-amber-900">
        <TriangleAlert className="size-4" aria-hidden="true" />
        {warnings.length === 1 ? '1 warning' : `${warnings.length} warnings`}
      </h3>
      <ul className="mt-2 space-y-1 text-sm text-amber-900">
        {warnings.map((warning, index) => (
          <li key={index} className="break-words">
            {String(warning)}
          </li>
        ))}
      </ul>
    </section>
  )
}
