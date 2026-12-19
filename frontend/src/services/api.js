import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sb_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err?.response?.status === 401) {
      // don't hard redirect during login/register failures
      const url = err?.config?.url || ''
      if (!url.includes('/login') && !url.includes('/register')) {
        localStorage.removeItem('sb_token')
        localStorage.removeItem('sb_user')
      }
    }
    return Promise.reject(err)
  }
)

export default api
