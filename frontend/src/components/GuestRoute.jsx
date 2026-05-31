import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function GuestRoute({ children }) {
  const { isAuthenticated, loading } = useAuth()

  if (loading) {
    return <p className="muted auth-loading">Загрузка...</p>
  }

  if (isAuthenticated) {
    return <Navigate to="/portal" replace />
  }

  return children
}
