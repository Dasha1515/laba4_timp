import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AuthEvents from './components/AuthEvents'
import AuthLayout from './components/AuthLayout'
import GuestRoute from './components/GuestRoute'
import ProtectedLayout from './components/ProtectedLayout'
import RootRedirect from './components/RootRedirect'
import { AuthProvider } from './context/AuthContext'
import { ToastProvider } from './context/ToastContext'
import Dashboard from './pages/Dashboard'
import Home from './pages/Home'
import Login from './pages/Login'
import PostDetail from './pages/PostDetail'
import PostForm from './pages/PostForm'
import Profile from './pages/Profile'
import Register from './pages/Register'
import './App.css'

export default function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <BrowserRouter>
          <AuthEvents />
          <Routes>
            <Route path="/" element={<RootRedirect />} />

            <Route element={<AuthLayout />}>
              <Route
                path="login"
                element={
                  <GuestRoute>
                    <Login />
                  </GuestRoute>
                }
              />
              <Route
                path="register"
                element={
                  <GuestRoute>
                    <Register />
                  </GuestRoute>
                }
              />
            </Route>

            <Route element={<ProtectedLayout />}>
              <Route path="portal" element={<Home />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="posts/new" element={<PostForm />} />
              <Route path="posts/:id/edit" element={<PostForm />} />
              <Route path="posts/:id" element={<PostDetail />} />
              <Route path="profile" element={<Profile />} />
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </ToastProvider>
    </AuthProvider>
  )
}
