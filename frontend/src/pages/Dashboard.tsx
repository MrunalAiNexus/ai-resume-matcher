import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { Upload, Sparkles, History, Target, TrendingUp, AlertTriangle } from 'lucide-react'
import client, { getErrorMessage } from '../api/client'
import { DashboardStats } from '../types'
import LoadingSkeleton from '../components/LoadingSkeleton'
import EmptyState from '../components/EmptyState'

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    client.get('/dashboard/stats')
      .then((res) => setStats(res.data))
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="card"><LoadingSkeleton rows={6} /></div>
  }

  if (error) {
    return <div className="card text-sm text-red-600">{error}</div>
  }

  if (!stats || stats.total_analyses === 0) {
    return (
      <div>
        <h1 className="font-display text-2xl font-bold text-ink-900">Dashboard</h1>
        <div className="mt-6">
          <EmptyState
            icon={<Sparkles size={32} />}
            title="No analyses yet"
            description="Upload a resume and a job description to get your first match score."
            action={<Link to="/app/upload" className="btn-primary"><Upload size={16} /> Analyze Resume</Link>}
          />
        </div>
      </div>
    )
  }

  const trend = stats.score_trend.map((t, i) => ({ name: `#${i + 1}`, score: t.score }))

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold text-ink-900">Dashboard</h1>
        <Link to="/app/upload" className="btn-primary"><Upload size={16} /> New Analysis</Link>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Target} label="Total Analyses" value={String(stats.total_analyses)} />
        <StatCard icon={TrendingUp} label="Average Match Score" value={`${stats.average_match_score.toFixed(0)}%`} />
        <StatCard icon={AlertTriangle} label="Most Common Missing Skill" value={stats.most_common_missing_skill ?? '—'} />
        <StatCard icon={Sparkles} label="Recommended Role" value={stats.recommended_role ?? '—'} />
      </div>

      {trend.length > 1 && (
        <div className="card">
          <h2 className="font-display text-base font-semibold text-ink-900">Match score over time</h2>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip />
                <Line type="monotone" dataKey="score" stroke="#3d6bf5" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      <div className="card">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-display text-base font-semibold text-ink-900">Recent Analyses</h2>
          <Link to="/app/history" className="flex items-center gap-1 text-sm font-medium text-brand-600 hover:underline">
            <History size={14} /> View all
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left text-slate-500">
                <th className="pb-2 font-medium">Job</th>
                <th className="pb-2 font-medium">Company</th>
                <th className="pb-2 font-medium">Match</th>
                <th className="pb-2 font-medium">ATS</th>
                <th className="pb-2 font-medium">Date</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent_analyses.map((a) => (
                <tr key={a.analysis_id} className="border-b border-slate-100 last:border-0">
                  <td className="py-3">
                    <Link to={`/app/analysis/${a.analysis_id}`} className="font-medium text-ink-900 hover:text-brand-600">{a.job_title}</Link>
                  </td>
                  <td className="py-3 text-slate-500">{a.company ?? '—'}</td>
                  <td className="py-3"><ScoreBadge value={a.match_score} /></td>
                  <td className="py-3 text-slate-600">{a.ats_score.toFixed(0)}/100</td>
                  <td className="py-3 text-slate-500">{new Date(a.date).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon: Icon, label, value }: { icon: any; label: string; value: string }) {
  return (
    <div className="card">
      <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
        <Icon size={18} />
      </div>
      <p className="text-xs font-medium text-slate-500">{label}</p>
      <p className="mt-1 truncate font-display text-xl font-bold text-ink-900">{value}</p>
    </div>
  )
}

function ScoreBadge({ value }: { value: number }) {
  const tone = value >= 75 ? 'bg-accent-500/10 text-accent-500' : value >= 50 ? 'bg-brand-500/10 text-brand-600' : 'bg-amber-500/10 text-amber-600'
  return <span className={`badge ${tone}`}>{value.toFixed(0)}%</span>
}
