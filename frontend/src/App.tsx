import { useEffect, useState } from 'react'

type HealthResponse = {
  status: string
  application: string
}

const API_URL = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    fetch(`${API_URL}/health`, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error(`API returned ${response.status}`)
        return (await response.json()) as HealthResponse
      })
      .then(setHealth)
      .catch((cause: unknown) => {
        if (cause instanceof Error && cause.name !== 'AbortError') {
          setError(cause.message)
        }
      })

    return () => controller.abort()
  }, [])

  return (
    <main className="shell">
      <section className="panel">
        <p className="eyebrow">AGENT EXECUTION PLATFORM</p>
        <h1>Agent Fabric</h1>
        <p className="description">
          Governed execution for agents, workflows and enterprise tools.
        </p>
        <div className="status" role="status">
          <span className={`indicator ${health ? 'online' : 'offline'}`} />
          {health ? `Backend: ${health.status}` : error ? `Backend unavailable: ${error}` : 'Checking backend…'}
        </div>
      </section>
    </main>
  )
}
