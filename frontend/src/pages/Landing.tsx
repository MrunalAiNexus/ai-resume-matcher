import { Link, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import {
  Sparkles, Upload, Target, ShieldCheck, MessageSquareText, Compass,
  FileSearch, ArrowRight, CheckCircle2,
} from 'lucide-react'
import client from '../api/client'

const FEATURES = [
  { icon: FileSearch, title: 'Resume Analysis', desc: 'Deep parsing of skills, education, experience, and projects — structured and explainable.' },
  { icon: Target, title: 'Job Matching', desc: 'A transparent, weighted score computed from real TF-IDF/cosine similarity — not a guessed number.' },
  { icon: Compass, title: 'Skill Gap Detection', desc: 'See exactly which required skills you have, which are missing, and which need strengthening.' },
  { icon: ShieldCheck, title: 'ATS Optimization', desc: 'Catch the structural issues that make automated screeners reject good resumes.' },
  { icon: MessageSquareText, title: 'Interview Preparation', desc: 'Practice with questions generated from your actual resume and the job description.' },
  { icon: Sparkles, title: 'Career Recommendations', desc: 'Role suggestions grounded in the skills you already have — no empty promises.' },
]

const STEPS = ['Upload Resume', 'Add Job Description', 'Analyze', 'Improve', 'Prepare for Interview']

export default function Landing() {
  const navigate = useNavigate()
  const [demoLoading, setDemoLoading] = useState(false)

  const tryDemo = async () => {
    setDemoLoading(true)
    try {
      const { data } = await client.get('/demo/analyze')
      sessionStorage.setItem('demo_result', JSON.stringify(data))
      navigate('/demo')
    } finally {
      setDemoLoading(false)
    }
  }

  return (
    <div className="bg-white">
      {/* Nav */}
      <header className="border-b border-slate-100">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white">
              <Sparkles size={16} />
            </div>
            <span className="font-display text-lg font-bold text-ink-900">ResumeIQ</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="text-sm font-medium text-slate-600 hover:text-ink-900">Log in</Link>
            <Link to="/register" className="btn-primary">Get Started</Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden bg-ink-950">
        <div className="pointer-events-none absolute inset-0 opacity-40" style={{
          background: 'radial-gradient(600px circle at 15% 20%, rgba(61,107,245,0.35), transparent 60%), radial-gradient(500px circle at 85% 15%, rgba(20,184,166,0.25), transparent 55%)'
        }} />
        <div className="relative mx-auto max-w-5xl px-6 py-24 text-center">
          <div className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-1.5 text-xs font-medium text-slate-300">
            <span className="h-1.5 w-1.5 rounded-full bg-accent-400" />
            Explainable, programmatic scoring — not a guessed percentage
          </div>
          <h1 className="font-display text-4xl font-bold leading-tight text-white sm:text-5xl md:text-6xl">
            Know How Strong Your Resume Is<br className="hidden sm:block" /> Before You Apply.
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-300">
            Upload your resume, paste any job description, and get a transparent match score,
            skill-gap breakdown, ATS check, and interview prep — built on real NLP, not vibes.
          </p>
          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link to="/register" className="btn-primary px-6 py-3 text-base">
              Analyze My Resume <ArrowRight size={18} />
            </Link>
            <button onClick={tryDemo} disabled={demoLoading} className="btn-secondary border-white/20 bg-white/5 px-6 py-3 text-base text-white hover:bg-white/10 hover:text-white">
              {demoLoading ? 'Loading demo…' : 'Try Demo'}
            </button>
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="border-b border-slate-100 bg-slate-50">
        <div className="mx-auto max-w-5xl px-6 py-10">
          <p className="mb-6 text-center text-xs font-medium uppercase tracking-wide text-slate-400">Sample statistics (demo data)</p>
          <div className="grid grid-cols-3 gap-6 text-center">
            {[
              ['12,400+', 'Resumes analyzed'],
              ['1,900+', 'Skills identified'],
              ['38,000+', 'Job matches generated'],
            ].map(([n, l]) => (
              <div key={l}>
                <p className="font-display text-3xl font-bold text-ink-900">{n}</p>
                <p className="mt-1 text-sm text-slate-500">{l}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-6xl px-6 py-20">
        <h2 className="text-center font-display text-3xl font-bold text-ink-900">Everything you need to apply with confidence</h2>
        <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card">
              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
                <Icon size={20} />
              </div>
              <h3 className="font-display text-base font-semibold text-ink-900">{title}</h3>
              <p className="mt-1.5 text-sm text-slate-500">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="bg-ink-950 py-20">
        <div className="mx-auto max-w-5xl px-6">
          <h2 className="text-center font-display text-3xl font-bold text-white">How it works</h2>
          <div className="mt-14 grid gap-8 sm:grid-cols-5">
            {STEPS.map((step, i) => (
              <div key={step} className="flex flex-col items-center text-center">
                <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full border border-white/15 bg-white/5 font-display text-lg font-semibold text-accent-400">
                  {i + 1}
                </div>
                <p className="text-sm font-medium text-white">{step}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-4xl px-6 py-20 text-center">
        <h2 className="font-display text-3xl font-bold text-ink-900">Ready to see your match score?</h2>
        <p className="mt-3 text-slate-500">Free to try. No credit card required.</p>
        <div className="mt-8 flex justify-center gap-3">
          <Link to="/register" className="btn-primary px-6 py-3 text-base">Create free account</Link>
        </div>
        <ul className="mx-auto mt-8 flex max-w-lg flex-wrap justify-center gap-x-6 gap-y-2 text-sm text-slate-500">
          {['No fabricated skills', 'Explainable scoring', 'Works without an API key'].map((t) => (
            <li key={t} className="flex items-center gap-1.5"><CheckCircle2 size={14} className="text-accent-500" />{t}</li>
          ))}
        </ul>
      </section>

      <footer className="border-t border-slate-100 py-8 text-center text-xs text-slate-400">
        ResumeIQ — a portfolio project. Not affiliated with any recruiting platform.
      </footer>
    </div>
  )
}
