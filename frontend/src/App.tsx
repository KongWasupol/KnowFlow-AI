import { useEffect, useState } from 'react'
import { checkBackendHealth } from './services/api'
import './App.css'

function App() {
  const [status, setStatus] = useState('Connecting...')
  const [error, setError] = useState('')

  useEffect(() => {
    async function connectToBackend() {
      try {
        const data = await checkBackendHealth()

        if (data.status === 'healthy') {
          setStatus('Backend connected successfully!')
        } else {
          setStatus('Backend returned an unexpected status.')
        }
      } catch (err) {
        setStatus('Backend connection failed.')
        setError(
          err instanceof Error ? err.message : 'Unknown error'
        )
      }
    }

    connectToBackend()
  }, [])

  return (
    <main>
      <h1>KnowFlow AI</h1>
      <p>AI-Powered Knowledge Assistant</p>

      <section>
        <h2>Backend Connection</h2>
        <p>{status}</p>

        {error && <p>Error: {error}</p>}
      </section>
    </main>
  )
}

export default App
