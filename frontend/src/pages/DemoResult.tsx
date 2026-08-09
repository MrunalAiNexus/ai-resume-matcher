import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Sparkles, CheckCircle2, AlertTriangle, ArrowRight } from 'lucide-react'
import ScoreRing from '../components/ScoreRing'
import ScoreBar from '../components/ScoreBar'

export default function DemoResult() {
  const navigate = useNavigate()
  const [data, setData] = useState<any>(null)

  useEffect(() => {
    const raw = sessionStorage.getItem('demo_result')
    if (!raw) {
      navigate('/')
      return
    }
    setData(JSON.parse(raw))
  }, [navigate])

  if (!data) return null

  return (
    <div className="min-h-screen bg-slate-50">
      <div className="border-b border-slate-100 bg-white">
        <div className="mx-auto flex max-w-4xl items-center justify-between px-6 py-4">
          <Link to="/" className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white"><Sparkles size={16} /></div>
            <span className="font-display text-lg font-bold text-ink-900">ResumeIQ</span>
          </Link>
          <Link to="/register" className="btn-primary">Analyze your own resume <ArrowRight size={16} /></Link>
        </div>
      </div>

      <div className="mx-auto max-w-4xl space-y-8 px-6 py-10">
        <div className="rounded-lg bg-brand-50 px-4 py-2.5 text-center text-sm font-medium text-brand-700">
          Demo mode — showing a sample resume matched against a sample "{data.job_title}" role at {data.job_company}.
        </div>

        <div className="card flex flex-col items-center py-10 text-center">
          <p className="text-sm font-medium text-slate-500">Resume Match</p>
          <div className="mt-4"><ScoreRing score={data.match.overall_score} /></div>
        </div>

        <div className="card">
          <h2 className="font-display text-base font-semibold text-ink-900">Score Breakdown</h2>
          <div className="mt-5 grid gap-5 sm:grid-cols-2">
            <ScoreBar label="Skills" value={data.match.skill_score} />
            <ScoreBar label="Experience" value={data.match.experience_score} />
            <ScoreBar label="Education" value={data.match.education_score} />
            <ScoreBar label="Keywords" value={data.match.keyword_score} />
            <ScoreBar label="Projects" value={data.match.project_score} />
            <ScoreBar label="ATS" value={data.ats.score} />
          </div>
        </div>

        <div className="grid gap-6 sm:grid-cols-2">
          <div className="card">
            <h3 className="mb-3 flex items-center gap-2 font-display text-sm font-semibold text-ink-900">
              <CheckCircle2 size={16} className="text-accent-500" /> Matched Skills
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {data.match.matched_skills.map((s: string) => (
                <span key={s} className="badge bg-accent-500/10 text-accent-600 capitalize">{s}</span>
              ))}
            </div>
          </div>
          <div className="card">
            <h3 className="mb-3 flex items-center gap-2 font-display text-sm font-semibold text-ink-900">
              <AlertTriangle size={16} className="text-amber-500" /> Missing Skills
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {data.match.missing_skills.map((s: string) => (
                <span key={s} className="badge bg-amber-500/10 text-amber-700 capitalize">{s}</span>
              ))}
            </div>
          </div>
        </div>

        <div className="card text-center">
          <p className="font-display text-lg font-semibold text-ink-900">Want this for your own resume?</p>
          <p className="mt-1 text-sm text-slate-500">Create a free account to upload your resume and any job description.</p>
          <Link to="/register" className="btn-primary mt-5 inline-flex">Get Started <ArrowRight size={16} /></Link>
        </div>
      </div>
    </div>
  )
}
