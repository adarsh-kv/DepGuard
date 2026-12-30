import { useCallback, useEffect, useState } from 'react'

// Loads data with a fetcher(signal) function. The fetcher must be a stable
// reference (a module-level function or a useCallback result).
// Requests are aborted on unmount, which also prevents duplicate requests
// from React StrictMode's double-run of effects in development.
export default function useResource(fetcher) {
  const [state, setState] = useState({ status: 'loading', data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    fetcher(controller.signal)
      .then((data) => setState({ status: 'success', data, error: null }))
      .catch((error) => {
        if (error?.name === 'AbortError') return
        setState({ status: 'error', data: null, error: error.message })
      })
    return () => controller.abort()
  }, [fetcher, attempt])

  const reload = useCallback(() => {
    setState((current) => ({ ...current, status: 'loading', error: null }))
    setAttempt((count) => count + 1)
  }, [])

  return { ...state, reload }
}
