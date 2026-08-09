import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { History as HistoryIcon, Upload } from 'lucide-react'
import client, { getErrorMessage } from '../api/client'
import { AnalysisSummary } from '../types'
import LoadingSkeleton from '../components/LoadingSkeleton'
import EmptyState from '../components/EmptyState'

export default function History() {
  const [analyses, setAnalyses] = useState<AnalysisSummary[] | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    client.get('/analysis')
      .then((res) => setAnalyses(res.data))
      .catch((err) => setError(getErrorMessage(err)))
  }, [])

  return (
    <div>
      <h1 className="font-display text-2xl font-bold text-ink-900">Analysis History</h1>

      {error && <div className="card mt-6 text-sm text-red-600">{error}</div>}

      {!error && !analyses && <div className="card mt-6"><LoadingSkeleton rows={5} /></div>}

      {analyses && analyses.length === 0 && (
        <div className="mt-6">
          <EmptyState
            icon={<HistoryIcon size={32} />}
            title="No analyses yet"
            description="Your past resume/job matches will show up here."
            action={<Link to="/app/upload" className="btn-primary"><Upload size={16} /> Analyze Resume</Link>}
          />
        </div>
      )}

      {analyses && analyses.length > 0 && (
        <div className="card mt-6 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left text-slate-500">
                <th className="pb-2 font-medium">Match Score</th>
                <th className="pb-2 font-medium">ATS Score</th>
                <th className="pb-2 font-medium">Date</th>
                <th className="pb-2" />
              </tr>
            </thead>
            <tbody>
              {analyses.map((a) => (
                <tr key={a.id} className="border-b border-slate-100 last:border-0">
                  <td className="py-3 font-semibold text-ink-900">{a.overall_score.toFixed(0)}%</td>
                  <td className="py-3 text-slate-600">{a.ats_score.toFixed(0)}/100</td>
                  <td className="py-3 text-slate-500">{new Date(a.created_at).toLocaleString()}</td>
                  <td className="py-3 text-right">
                    <Link to={`/app/analysis/${a.id}`} className="text-sm font-medium text-brand-600 hover:underline">View</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
