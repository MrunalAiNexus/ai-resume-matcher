import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  CheckCircle2, AlertTriangle, CircleDashed, ShieldCheck, Wrench,
  Sparkles, MessageSquareText, Loader2,
} from 'lucide-react'
import client, { getErrorMessage } from '../api/client'
import { Analysis } from '../types'
import ScoreRing from '../components/ScoreRing'
import ScoreBar from '../components/ScoreBar'
import LoadingSkeleton from '../components/LoadingSkeleton'

export default function AnalysisResult() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [error, setError] = useState('')
  const [starting, setStarting] = useState(false)

  useEffect(() => {
    client.get(`/analysis/${id}`)
      .then((res) => setAnalysis(res.data))
      .catch((err) => setError(getErrorMessage(err)))
  }, [id])

  const startInterview = async () => {
    if (!analysis) return
    setStarting(true)
    try {
      const { data } = await client.post('/interview/generate', { analysis_id: analysis.id, count: 8 })
      navigate(`/app/interview/${data.id}`)
    } catch (err) {
      setError(getErrorMessage(err))
      setStarting(false)
    }
  }

  if (error) return <div className="card text-sm text-red-600">{error}</div>
  if (!analysis) return <div className="card"><LoadingSkeleton rows={8} /></div>

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      {/* Top score */}
      <div className="card flex flex-col items-center py-10 text-center">
        <p className="text-sm font-medium text-slate-500">Resume Match</p>
        <div className="mt-4">
          <ScoreRing score={analysis.overall_score} size={180} />
        </div>
        <button
          onClick={startInterview}
          disabled={starting}
          className="btn-primary mt-8"
        >
          {starting ? <><Loader2 size={16} className="animate-spin" /> Preparing…</> : <><MessageSquareText size={16} /> Prepare for Interview</>}
        </button>
      </div>

      {/* Sub-scores */}
      <div className="card">
        <h2 className="font-display text-base font-semibold text-ink-900">Score Breakdown</h2>
        <p className="mt-1 text-xs text-slate-500">
          Overall = 0.35×Skills + 0.20×Experience + 0.10×Education + 0.20×Keywords + 0.10×Projects + 0.05×Certifications
        </p>
        <div className="mt-5 grid gap-5 sm:grid-cols-2">
          <ScoreBar label="Skills" value={analysis.skill_score} />
          <ScoreBar label="Experience" value={analysis.experience_score} />
          <ScoreBar label="Education" value={analysis.education_score} />
          <ScoreBar label="Keywords" value={analysis.keyword_score} />
          <ScoreBar label="Projects" value={analysis.project_score} />
          <ScoreBar label="ATS" value={analysis.ats_score} />
        </div>
      </div>

      {/* Skills breakdown */}
      <div className="grid gap-6 sm:grid-cols-3">
        <SkillCard
          icon={<CheckCircle2 size={16} className="text-accent-500" />}
          title="Matched Skills"
          items={analysis.matched_skills}
          tone="bg-accent-500/10 text-accent-600"
          empty="No direct skill matches found."
        />
        <SkillCard
          icon={<AlertTriangle size={16} className="text-amber-500" />}
          title="Missing Skills"
          items={analysis.missing_skills}
          tone="bg-amber-500/10 text-amber-700"
          empty="No missing skills detected — great coverage!"
        />
        <div className="card">
          <h3 className="mb-3 flex items-center gap-2 font-display text-sm font-semibold text-ink-900">
            <CircleDashed size={16} className="text-brand-500" /> Partial Skills
          </h3>
          {analysis.partial_skills.length === 0 ? (
            <p className="text-sm text-slate-400">No partial-strength skills.</p>
          ) : (
            <ul className="space-y-2">
              {analysis.partial_skills.map((p) => (
                <li key={p.skill} className="flex items-center justify-between text-sm">
                  <span className="capitalize text-ink-800">{p.skill}</span>
                  <span className="badge bg-brand-500/10 text-brand-700">{p.level}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* ATS Analysis */}
      <div className="card">
        <h2 className="flex items-center gap-2 font-display text-base font-semibold text-ink-900">
          <ShieldCheck size={18} className="text-brand-600" /> ATS Analysis — {analysis.ats_score.toFixed(0)}/100
        </h2>
        {analysis.ats_problems.length === 0 ? (
          <p className="mt-3 text-sm text-slate-500">No major ATS issues detected.</p>
        ) : (
          <ul className="mt-4 space-y-2">
            {analysis.ats_problems.map((p, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-ink-800">
                <AlertTriangle size={14} className="mt-0.5 shrink-0 text-amber-500" /> {p}
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Suggestions */}
      <div className="card">
        <h2 className="flex items-center gap-2 font-display text-base font-semibold text-ink-900">
          <Wrench size={18} className="text-brand-600" /> Improvement Suggestions
        </h2>
        <div className="mt-4 space-y-4">
          {Object.entries(analysis.suggestions).map(([category, items]) => (
            <div key={category}>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">{category}</p>
              <ul className="mt-1.5 space-y-1.5">
                {items.map((item, i) => (
                  <li key={i} className="text-sm text-ink-800">• {item}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>

      {/* Recommended roles */}
      <div className="card">
        <h2 className="flex items-center gap-2 font-display text-base font-semibold text-ink-900">
          <Sparkles size={18} className="text-brand-600" /> Recommended Roles
        </h2>
        <p className="mt-1 text-xs text-slate-500">Based on your resume's skills — not a hiring guarantee.</p>
        <div className="mt-4 space-y-3">
          {analysis.recommended_roles.map((r, i) => (
            <div key={r.role} className="flex items-center justify-between rounded-lg border border-slate-100 px-4 py-3">
              <div>
                <p className="text-sm font-semibold text-ink-900">{i + 1}. {r.role}</p>
                <p className="mt-0.5 text-xs text-slate-500">{r.reason}</p>
              </div>
              <span className="badge bg-brand-500/10 text-brand-700 shrink-0">{r.match_percentage.toFixed(0)}%</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function SkillCard({ icon, title, items, tone, empty }: { icon: React.ReactNode; title: string; items: string[]; tone: string; empty: string }) {
  return (
    <div className="card">
      <h3 className="mb-3 flex items-center gap-2 font-display text-sm font-semibold text-ink-900">{icon} {title}</h3>
      {items.length === 0 ? (
        <p className="text-sm text-slate-400">{empty}</p>
      ) : (
        <div className="flex flex-wrap gap-1.5">
          {items.map((s) => (
            <span key={s} className={`badge ${tone} capitalize`}>{s}</span>
          ))}
        </div>
      )}
    </div>
  )
}
