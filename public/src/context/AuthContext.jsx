import { createContext, useContext, useEffect, useState } from 'react'
import { api, saveToken, clearToken, getStoredToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  // On first load, if a token exists, verify it and restore the session.
  useEffect(() => {
    const token = getStoredToken()
    if (!token) {
      setLoading(false)
      return
    }
    api
      .me()
      .then((data) => setUser(data.user))
      .catch(() => clearToken())
      .finally(() => setLoading(false))
  }, [])

  const login = async ({ email, password }) => {
    const data = await api.login({ email, password })
    saveToken(data.token)
    setUser(data.user)
    return data.user
  }

  const signup = async ({ name, email, password }) => {
    // Only creates the account. Does NOT log the user in —
    // Login.jsx switches to the login form after this succeeds.
    await api.signup({ name, email, password })
  }

  const logout = () => {
    clearToken()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
