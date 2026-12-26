const API_BASE_URL = 'http://127.0.0.1:8000'

export interface HealthResponse {
  status: string
}

export async function checkBackendHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`)

  if (!response.ok) {
    throw new Error(`HTTP error: ${response.status}`)
  }

  const data: HealthResponse = await response.json()

  return data
}
