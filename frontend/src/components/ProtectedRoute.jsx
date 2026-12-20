import { Navigate } from 'react-router-dom'
import { ROUTES } from '../app/routes'
import { useAuth } from '../context/AuthContext'

export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()

  if (loading) {
    return <div className="card">Loading...</div>
  }

  if (!user) {
    return <Navigate to={ROUTES.AUTH} replace />
  }

  return children
}
