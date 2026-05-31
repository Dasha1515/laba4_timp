import { useEffect } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { useToast } from '../context/ToastContext'

export default function AuthLayout() {
  const { errorMessage, successMessage, clearError, clearSuccess } = useToast()
  const location = useLocation()

  useEffect(() => {
    clearError()
    clearSuccess()
  }, [location.pathname, clearError, clearSuccess])

  return (
    <div className="auth-shell">
      <div className="auth-container">
        <header className="auth-header">
          <h1 className="auth-title">Портал электронных услуг</h1>
          <p className="auth-subtitle">Безопасная подача заявлений граждан</p>
        </header>
        {errorMessage && (
          <p className="page-error page-error--auth" role="alert">
            {errorMessage}
            <button type="button" className="page-error-dismiss" onClick={clearError} aria-label="Закрыть">
              ×
            </button>
          </p>
        )}
        {successMessage && (
          <p className="page-success page-success--auth" role="status">
            {successMessage}
            <button type="button" className="page-error-dismiss page-success-dismiss" onClick={clearSuccess} aria-label="Закрыть">
              ×
            </button>
          </p>
        )}
        <Outlet />
        <footer className="auth-footer muted">
          Для работы с порталом необходимо войти или зарегистрироваться
        </footer>
      </div>
    </div>
  )
}
