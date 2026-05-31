import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function RootRedirect() {
  const { isAuthenticated, loading } = useAuth()

  if (loading) {
    return <p className="muted auth-loading">Загрузка...</p>
  }

  return <Navigate to={isAuthenticated ? '/portal' : '/login'} replace />
}
