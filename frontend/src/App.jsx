import { BrowserRouter, NavLink, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import AuthPage from './pages/AuthPage'
import DashboardPage from './pages/DashboardPage'
import ModerationPage from './pages/ModerationPage'
import ProfilePage from './pages/ProfilePage'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="card">Loading...</div>
  if (!user) return <Navigate to="/auth" replace />
  return children
}

function AppShell() {
  const { user, isGuest, loading, logout } = useAuth()

  if (loading) {
    return <div className="main-content">Loading...</div>
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <NavLink to="/" className="brand">
          <span>♔</span>
          <span>Chess Arena</span>
        </NavLink>

        <nav className="nav-links">
          {(user || isGuest) && <NavLink to="/">Dashboard</NavLink>}
          {user && <NavLink to="/profile">Profile</NavLink>}
          {user && (
            <NavLink to="/moderation">
              {user.role === 'ADMIN' ? 'Moderation' : 'Reports'}
            </NavLink>
          )}
          {user ? (
            <button type="button" className="btn btn-secondary" onClick={logout}>
              Log Out ({user.username})
            </button>
          ) : (
            <NavLink to="/auth" className="btn">
              {isGuest ? 'Sign In / Register' : 'Log In'}
            </NavLink>
          )}
        </nav>
      </header>

      <main className="main-content">
        <Routes>
          <Route
            path="/"
            element={user || isGuest ? <DashboardPage /> : <Navigate to="/auth" replace />}
          />
          <Route path="/auth" element={<AuthPage />} />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/moderation"
            element={
              <ProtectedRoute>
                <ModerationPage />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </BrowserRouter>
  )
}
