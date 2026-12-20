import { NavLink, Outlet } from 'react-router-dom'
import { buildNavigationLinks, ROUTES } from '../app/routes'
import { useAuth } from '../context/AuthContext'

export default function AppLayout() {
  const { user, isGuest, loading, logout } = useAuth()

  if (loading) {
    return <div className="main-content">Loading...</div>
  }

  const navigationLinks = buildNavigationLinks(user, isGuest)

  return (
    <div className="app-shell">
      <header className="topbar">
        <NavLink to={ROUTES.HOME} className="brand">
          <img src="/knight-logo.jpg" alt="Chess Arena" className="brand-logo" />
          <span>Chess Arena</span>
        </NavLink>

        <nav className="nav-links">
          {navigationLinks.map((navigationLink) => (
            <NavLink key={navigationLink.path} to={navigationLink.path}>
              {navigationLink.label}
            </NavLink>
          ))}
          {user ? (
            <button type="button" className="btn btn-secondary" onClick={logout}>
              Log Out ({user.username})
            </button>
          ) : (
            <NavLink to={ROUTES.AUTH} className="btn">
              {isGuest ? 'Sign In / Register' : 'Log In'}
            </NavLink>
          )}
        </nav>
      </header>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}
