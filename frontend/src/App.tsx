import { Routes, Route } from 'react-router-dom'
import { ToastProvider } from './components/Toast'
import ProtectedRoute from './components/ProtectedRoute'

import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import DemoResult from './pages/DemoResult'
import Dashboard from './pages/Dashboard'
import UploadResume from './pages/UploadResume'
import AnalysisResult from './pages/AnalysisResult'
import Interview from './pages/Interview'
import History from './pages/History'
import NotFound from './pages/NotFound'

export default function App() {
  return (
    <ToastProvider>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/demo" element={<DemoResult />} />

        <Route path="/app" element={<ProtectedRoute />}>
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="upload" element={<UploadResume />} />
          <Route path="analysis/:id" element={<AnalysisResult />} />
          <Route path="interview/:id" element={<Interview />} />
          <Route path="history" element={<History />} />
        </Route>

        <Route path="*" element={<NotFound />} />
      </Routes>
    </ToastProvider>
  )
}
