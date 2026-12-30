import { CheckCircle2, CircleAlert, Loader2 } from 'lucide-react'

// One row in a status list: label, result and an optional explanation.
export default function StatusCard({ label, status, detail }) {
  const view = {
    loading: { icon: Loader2, text: 'Checking…', tone: 'text-slate-500', spin: true },
    success: { icon: CheckCircle2, text: 'Connected', tone: 'text-emerald-700', spin: false },
    error: { icon: CircleAlert, text: 'Unavailable', tone: 'text-red-700', spin: false },
  }[status]
  const Icon = view.icon

  return (
    <div className="flex items-start justify-between gap-4 px-4 py-3">
      <div>
        <p className="text-sm font-medium text-slate-900">{label}</p>
        {detail && <p className="mt-0.5 text-sm text-slate-600">{detail}</p>}
      </div>
      <p className={`flex shrink-0 items-center gap-1.5 text-sm font-medium ${view.tone}`}>
        <Icon className={`size-4 ${view.spin ? 'animate-spin' : ''}`} aria-hidden="true" />
        {view.text}
      </p>
    </div>
  )
}
