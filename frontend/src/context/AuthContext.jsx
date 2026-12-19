import { createContext, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem('sb_user')
    return raw ? JSON.parse(raw) : null
  })
  const [token, setToken] = useState(() => localStorage.getItem('sb_token'))
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const init = async () => {
      if (!token) {
        setLoading(false)
        return
      }
      try {
        const res = await api.get('/profile')
        setUser((prev) => ({ ...(prev || {}), ...res.data }))
        localStorage.setItem('sb_user', JSON.stringify({ ...(user || {}), ...res.data }))
      } catch {
        localStorage.removeItem('sb_token')
        localStorage.removeItem('sb_user')
        setToken(null)
        setUser(null)
      } finally {
        setLoading(false)
      }
    }
    init()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const login = async (email, password) => {
    const res = await api.post('/login', { email, password })
    localStorage.setItem('sb_token', res.data.access_token)
    localStorage.setItem('sb_user', JSON.stringify(res.data.user))
    setToken(res.data.access_token)
    setUser(res.data.user)
    return res.data
  }

  const register = async (payload) => {
    const res = await api.post('/register', payload)
    localStorage.setItem('sb_token', res.data.access_token)
    localStorage.setItem('sb_user', JSON.stringify(res.data.user))
    setToken(res.data.access_token)
    setUser(res.data.user)
    return res.data
  }

  const logout = async () => {
    try { await api.post('/logout') } catch { /* ignore */ }
    localStorage.removeItem('sb_token')
    localStorage.removeItem('sb_user')
    setToken(null)
    setUser(null)
  }

  const refreshProfile = async () => {
    const res = await api.get('/profile')
    setUser((prev) => {
      const merged = { ...(prev || {}), ...res.data }
      localStorage.setItem('sb_user', JSON.stringify(merged))
      return merged
    })
    return res.data
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, refreshProfile, isAuthenticated: !!token }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
