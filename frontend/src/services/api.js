// Central place for all backend communication.
// The base URL comes from VITE_API_BASE_URL (see frontend/.env).

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')

export class ApiError extends Error {
  constructor(message, status = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

// FastAPI sends `detail` as a string, or as a list for validation errors.
function describeDetail(detail) {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const field = Array.isArray(item?.loc)
          ? item.loc.filter((part) => part !== 'body').join('.')
          : ''
        const message = item?.msg ?? 'Invalid value'
        return field ? `${field}: ${message}` : message
      })
      .join('; ')
  }
  return null
}

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options)
  } catch (error) {
    if (error?.name === 'AbortError') throw error
    throw new ApiError(
      `Cannot reach the backend at ${API_BASE_URL}. Make sure it is running and that it allows requests from this page.`,
    )
  }

  const text = await response.text()
  let body = null
  if (text) {
    try {
      body = JSON.parse(text)
    } catch {
      body = null
    }
  }

  if (!response.ok) {
    throw new ApiError(
      describeDetail(body?.detail) ??
        `The backend returned an error (HTTP ${response.status}).`,
      response.status,
    )
  }
  return body
}

export function getHealth(signal) {
  return request('/health', { signal })
}

export function getDatabaseHealth(signal) {
  return request('/health/database', { signal })
}

export async function getAnalyses(signal) {
  const data = await request('/api/analyses/', { signal })
  return Array.isArray(data) ? data : []
}

export function getAnalysis(analysisId, signal) {
  return request(`/api/analyses/${encodeURIComponent(analysisId)}`, { signal })
}

// The upload endpoint analyses the POM and creates the analysis record itself.
// FormData sets the multipart Content-Type (with boundary) automatically.
export function uploadPom({ file, projectName }, signal) {
  const formData = new FormData()
  formData.append('file', file)
  if (projectName) formData.append('project_name', projectName)
  return request('/api/upload/pom', { method: 'POST', body: formData, signal })
}
