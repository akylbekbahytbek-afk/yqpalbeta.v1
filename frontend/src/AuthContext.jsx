import { createContext, useContext, useState, useEffect } from 'react'
import { authAPI } from './api/auth'
import { clearToken, getToken, setToken } from './api/client'

const AuthContext = createContext()

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const checkAuth = async () => {
      const token = getToken()
      if (token) {
        try {
          const response = await authAPI.getCurrentUser()
          setUser(response.data)
        } catch (error) {
          clearToken()
        }
      }
      setIsLoading(false)
    }
    
    checkAuth()
  }, [])

  const login = async (email, password) => {
    const response = await authAPI.login(email, password)
    setToken(response.data.access_token)
    setUser(response.data.user)
    return response.data
  }

  const logout = async () => {
    try {
      await authAPI.logout()
    } finally {
      clearToken()
    }
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, isLoading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
