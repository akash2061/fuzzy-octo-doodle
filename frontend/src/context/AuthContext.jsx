import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { authApi, getStoredToken, setStoredToken } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isGuest, setIsGuest] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  const refreshProfile = useCallback(async () => {
    const accessToken = getStoredToken()
    if (!accessToken) {
      setUser(null)
      setIsLoading(false)
      return
    }
    try {
      const profile = await authApi.fetchCurrentUser()
      setUser(profile)
      setIsGuest(false)
    } catch {
      setStoredToken(null)
      setUser(null)
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshProfile()
  }, [refreshProfile])

  const login = async (email, password) => {
    const authenticationResponse = await authApi.login({ email, password })
    setStoredToken(authenticationResponse.access_token)
    setUser(authenticationResponse.user)
    setIsGuest(false)
    return authenticationResponse.user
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
      setStoredToken(null)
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
        loading: isLoading,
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
  const authContext = useContext(AuthContext)
  if (!authContext) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return authContext
}
