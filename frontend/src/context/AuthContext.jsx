import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { authApi, getStoredToken, setStoredToken } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isGuest, setIsGuest] = useState(false)
  const [loading, setLoading] = useState(true)

  const refreshProfile = useCallback(async () => {
    const token = getStoredToken()
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      const profile = await authApi.me()
      setUser(profile)
      setIsGuest(false)
    } catch {
      setStoredToken(null)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshProfile()
  }, [refreshProfile])

  const login = async (email, password) => {
    const data = await authApi.login({ email, password })
    setStoredToken(data.access_token)
    setUser(data.user)
    setIsGuest(false)
    return data.user
  }

  const register = async (username, email, password) => {
    return authApi.register({ username, email, password })
  }

  const continueAsGuest = () => {
    setStoredToken(null)
    setUser(null)
    setIsGuest(true)
  }

  const logout = async () => {
    try {
      if (getStoredToken()) {
        await authApi.logout()
      }
    } catch {
      // Ignore network errors on logout
    } finally {
      setStoredToken(null)
      setUser(null)
      setIsGuest(false)
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isGuest,
        loading,
        login,
        register,
        continueAsGuest,
        logout,
        refreshProfile,
        setUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return ctx
}
