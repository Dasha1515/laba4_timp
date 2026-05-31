import { createContext, useCallback, useContext, useMemo, useState } from 'react'

const ToastContext = createContext(null)

export function ToastProvider({ children }) {
  const [errorMessage, setErrorMessage] = useState(null)
  const [successMessage, setSuccessMessage] = useState(null)

  const clearError = useCallback(() => setErrorMessage(null), [])
  const clearSuccess = useCallback(() => setSuccessMessage(null), [])

  const showToast = useCallback((message, type) => {
    if (type === 'error') {
      setSuccessMessage(null)
      setErrorMessage(message)
      return
    }
    setErrorMessage(null)
    setSuccessMessage(message)
  }, [])

  const value = useMemo(
    () => ({ showToast, errorMessage, successMessage, clearError, clearSuccess }),
    [showToast, errorMessage, successMessage, clearError, clearSuccess],
  )

  return <ToastContext.Provider value={value}>{children}</ToastContext.Provider>
}

export function useToast() {
  const ctx = useContext(ToastContext)
  if (!ctx) throw new Error('useToast must be used within ToastProvider')
  return ctx
}
