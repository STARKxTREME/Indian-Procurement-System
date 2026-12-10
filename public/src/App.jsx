import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { HistoryProvider } from './context/HistoryContext'
import { ThemeProvider } from './context/ThemeContext'
import { ToastProvider } from './context/ToastContext'
import Sidebar from './components/Sidebar'
import Login from './pages/Login'
import Workspace from './pages/Workspace'

function RequireAuth({ children }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return null
  if (!user) return <Navigate to="/login" state={{ from: location.pathname }} replace />
  return children
}

function AppShell() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <Routes>
        <Route index element={<Workspace />} />
        <Route path="c/:conversationId" element={<Workspace />} />
      </Routes>
    </div>
  )
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <HistoryProvider>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/" element={<Navigate to="/app" replace />} />
              <Route
                path="/app/*"
                element={
                  <RequireAuth>
                    <AppShell />
                  </RequireAuth>
                }
              />
            </Routes>
          </HistoryProvider>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  )
}