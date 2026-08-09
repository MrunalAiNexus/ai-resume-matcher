import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { Loader2, ArrowRight, CheckCircle2, AlertCircle, Award } from 'lucide-react'
import client, { getErrorMessage } from '../api/client'
import { InterviewSession } from '../types'
import LoadingSkeleton from '../components/LoadingSkeleton'
import { useToast } from '../components/Toast'

export default function Interview() {
  const { id } = useParams()
  const { showToast } = useToast()
  const [session, setSession] = useState<InterviewSession | null>(null)
  const [error, setError] = useState('')
  const [index, setIndex] = useState(0)
  const [answer, setAnswer] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    client.get(`/interview/sessions/${id}`)
      .then((res) => setSession(res.data))
      .catch((err) => setError(getErrorMessage(err)))
  }, [id])

  if (error) return <div className="card text-sm text-red-600">{error}</div>
  if (!session) return <div className="card"><LoadingSkeleton rows={6} /></div>

  const question = session.questions[index]
  const isLast = index === session.questions.length - 1

  const submitAnswer = async () => {
    if (!answer.trim()) return
    setSubmitting(true)
    try {
      const { data } = await client.post('/interview/evaluate', { question_id: question.id, answer })
      setSession((prev) => prev ? { ...prev, questions: prev.questions.map((q) => q.id === data.id ? data : q) } : prev)
      showToast('Answer evaluated.')
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    } finally {
      setSubmitting(false)
    }
  }

  const goNext = () => {
    setAnswer('')
    setIndex((i) => Math.min(i + 1, session.questions.length - 1))
  }

  const answered = session.questions.filter((q) => q.evaluation).length

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold text-ink-900">Interview Practice</h1>
        <span className="badge bg-brand-500/10 text-brand-700">{answered}/{session.questions.length} answered</span>
      </div>

      <div className="card">
        <div className="mb-3 flex items-center gap-2">
          <span className="badge bg-slate-100 text-slate-600">{question.category}</span>
          <span className="badge bg-slate-100 text-slate-600">{question.difficulty}</span>
        </div>
        <p className="font-display text-lg font-semibold text-ink-900">{question.question}</p>
        {question.why_asked && <p className="mt-2 text-xs text-slate-500">Why this is asked: {question.why_asked}</p>}

        {!question.evaluation ? (
          <div className="mt-5">
            <textarea
              className="input min-h-[140px] resize-y"
              placeholder="Type your answer…"
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
            />
            <button onClick={submitAnswer} disabled={submitting || !answer.trim()} className="btn-primary mt-3">
              {submitting ? <><Loader2 size={16} className="animate-spin" /> Evaluating…</> : 'Submit Answer'}
            </button>
          </div>
        ) : (
          <div className="mt-5 space-y-4">
            <div className="rounded-lg bg-slate-50 p-4 text-sm text-ink-800">{question.answer}</div>

            <div className="flex items-center gap-3">
              <Award size={20} className="text-brand-600" />
              <span className="font-display text-2xl font-bold text-ink-900">{question.evaluation.score}/100</span>
            </div>

            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Strengths</p>
              <ul className="mt-1.5 space-y-1">
                {question.evaluation.strengths.map((s, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-ink-800">
                    <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-accent-500" /> {s}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Improvements</p>
              <ul className="mt-1.5 space-y-1">
                {question.evaluation.improvements.map((s, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-ink-800">
                    <AlertCircle size={14} className="mt-0.5 shrink-0 text-amber-500" /> {s}
                  </li>
                ))}
              </ul>
            </div>

            {!isLast ? (
              <button onClick={goNext} className="btn-primary">
                Next Question <ArrowRight size={16} />
              </button>
            ) : (
              <Link to="/app/dashboard" className="btn-secondary">Finish & return to Dashboard</Link>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
