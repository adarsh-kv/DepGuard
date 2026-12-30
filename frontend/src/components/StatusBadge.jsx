import { displayText } from '../utils/format'

const TONES = {
  COMPLETED: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
  FAILED: 'bg-red-50 text-red-700 ring-red-600/20',
}

export default function StatusBadge({ status }) {
  const raw = displayText(status, 'Unknown')
  const label = raw.charAt(0) + raw.slice(1).toLowerCase()
  const tone = TONES[raw.toUpperCase()] ?? 'bg-slate-100 text-slate-700 ring-slate-500/20'
  return (
    <span
      className={`inline-flex items-center rounded px-1.5 py-0.5 text-xs font-medium ring-1 ring-inset ${tone}`}
    >
      {label}
    </span>
  )
}
