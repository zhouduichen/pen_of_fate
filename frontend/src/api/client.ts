import axios from 'axios'

let initialized = false
let backendUrl = 'http://127.0.0.1:8000'
let authToken = ''

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export async function initApiClient(): Promise<void> {
  if (initialized) return

  // Check if running in Tauri
  if (typeof window !== 'undefined' && (window as any).__TAURI_INTERNALS__) {
    try {
      const { invoke } = await import('@tauri-apps/api/core')
      backendUrl = await invoke<string>('get_backend_url')
      authToken = await invoke<string>('get_token')
      api.defaults.baseURL = `${backendUrl}/api`
      if (authToken) {
        api.defaults.headers.common['Authorization'] = `Bearer ${authToken}`
      }
    } catch (e) {
      console.warn('Tauri init failed, using dev proxy fallback', e)
    }
  }

  initialized = true
}

export { backendUrl }
export default api
