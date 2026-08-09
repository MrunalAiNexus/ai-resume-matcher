import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-6 text-center">
      <p className="font-display text-6xl font-bold text-brand-600">404</p>
      <h1 className="mt-3 font-display text-xl font-semibold text-ink-900">Page not found</h1>
      <Link to="/" className="btn-primary mt-6">Back to home</Link>
    </div>
  )
}
