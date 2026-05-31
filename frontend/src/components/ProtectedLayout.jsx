import AppLayout from './AppLayout'
import ProtectedRoute from './ProtectedRoute'

export default function ProtectedLayout() {
  return (
    <ProtectedRoute>
      <AppLayout />
    </ProtectedRoute>
  )
}
