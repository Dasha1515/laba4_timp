import { useEffect } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'

export default function AppLayout() {
  const { user, logout } = useAuth()
  const { errorMessage, successMessage, clearError, clearSuccess } = useToast()
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    clearError()
    clearSuccess()
  }, [location.pathname, clearError, clearSuccess])

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="app-shell">
      <div className="container">
        <header className="card site-nav">
          <Link to="/portal" className="brand">
            Портал электронных услуг
          </Link>
          <nav>
            <NavLink to="/portal" end>
              Главная
            </NavLink>
            <NavLink to="/dashboard">Реестр обращений</NavLink>
            <NavLink to="/posts/new">Подать обращение</NavLink>
            <NavLink to="/profile">Личный кабинет</NavLink>
          </nav>
          <div className="user-bar">
            <span>{user?.username}</span>
            <button className="btn btn-light" type="button" onClick={handleLogout}>
              Выйти
            </button>
          </div>
        </header>
        {errorMessage && (
          <p className="page-error" role="alert">
            {errorMessage}
            <button type="button" className="page-error-dismiss" onClick={clearError} aria-label="Закрыть">
              ×
            </button>
          </p>
        )}
        {successMessage && (
          <p className="page-success" role="status">
            {successMessage}
            <button type="button" className="page-error-dismiss page-success-dismiss" onClick={clearSuccess} aria-label="Закрыть">
              ×
            </button>
          </p>
        )}
        <Outlet />
      </div>
    </div>
  )
}
