export const VERSION_MISSING = 'Not explicitly specified'

export function displayText(value, fallback = '—') {
  if (value === null || value === undefined || value === '') return fallback
  return String(value)
}

export function formatBytes(bytes) {
  if (typeof bytes !== 'number' || Number.isNaN(bytes)) return '—'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

// Newest first, using the start time and falling back to the id.
export function sortNewestFirst(analyses) {
  return [...analyses].sort((a, b) => {
    const timeA = new Date(a.started_at).getTime() || 0
    const timeB = new Date(b.started_at).getTime() || 0
    if (timeA !== timeB) return timeB - timeA
    return (b.analysis_id ?? 0) - (a.analysis_id ?? 0)
  })
}
