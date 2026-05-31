// ============================================================
// Auth Context - Global authentication state management
// ============================================================
// Instead of Redux, we use React's built-in Context API.
// This creates a "global store" for auth data that any
// component can access using the useAuth() hook.
//
// How it works:
//   1. AuthProvider wraps the entire app (in main.jsx)
//   2. It stores user data and token in state
//   3. Any component calls useAuth() to get user/login/logout
//   4. When login succeeds, token is saved to localStorage
//   5. On page refresh, token is loaded from localStorage
// ============================================================

import { createContext, useContext, useState, useEffect } from 'react'
import { authAPI } from '../services/api.js'

// Step 1: Create the context (like creating an empty box)
const AuthContext = createContext(null)

// Step 2: Create the provider component (fills the box with data)
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  // On app load, check if there's a saved token
  useEffect(() => {
    const savedUser = localStorage.getItem('user')
    const savedToken = localStorage.getItem('token')
    
    if (savedUser && savedToken) {
      setUser(JSON.parse(savedUser))
    }
    setLoading(false)
  }, [])

  // Login function - called from Login page
  const login = async (email, password) => {
    const response = await authAPI.login(email, password)
    const userData = {
      email: response.user?.email || email,
      role: response.user?.role || 'member',
      name: response.user?.full_name || response.user?.username || email.split('@')[0]
    }
    
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('user', JSON.stringify(userData))
    setUser(userData)
    return response
  }

  // Register function - called from Register page
  const register = async (userData) => {
    const response = await authAPI.register(userData)
    return response
  }

  // Logout function - clears everything
  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
  }

  // The value object that all components can access
  const value = {
    user,
    loading,
    login,
    register,
    logout,
    isAuthenticated: !!user
  }

  // Don't render children until we've checked localStorage
  if (loading) {
    return <div className="loading-screen">Loading...</div>
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

// Step 3: Custom hook for easy access (instead of useContext everywhere)
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
