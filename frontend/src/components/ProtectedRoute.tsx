import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Sidebar from './Sidebar'

export default function ProtectedRoute() {
  const { user } = useAuth()
  const hasToken = !!localStorage.getItem('access_token')

  if (!user && !hasToken) {
    return <Navigate to="/login" replace />
  }

  return (
    <div className="flex">
      <Sidebar />
      <main className="min-h-screen flex-1 bg-slate-50 p-8">
        <Outlet />
      </main>
    </div>
  )
}
