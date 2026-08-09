import { useState, useRef, DragEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { UploadCloud, FileText, CheckCircle2, ArrowRight, Loader2, AlertCircle } from 'lucide-react'
import client, { getErrorMessage } from '../api/client'
import { Resume } from '../types'
import { useToast } from '../components/Toast'

type Step = 'upload' | 'job' | 'analyzing'

export default function UploadResume() {
  const navigate = useNavigate()
  const { showToast } = useToast()
  const fileInputRef = useRef<HTMLInputElement>(null)

  const [step, setStep] = useState<Step>('upload')
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploadError, setUploadError] = useState('')
  const [resume, setResume] = useState<Resume | null>(null)

  const [title, setTitle] = useState('')
  const [company, setCompany] = useState('')
  const [description, setDescription] = useState('')
  const [jobError, setJobError] = useState('')

  const handleFile = async (file: File) => {
    setUploadError('')
    const ext = file.name.split('.').pop()?.toLowerCase()
    if (ext !== 'pdf' && ext !== 'docx') {
      setUploadError('Only PDF and DOCX files are supported.')
      return
    }
    if (file.size > 5 * 1024 * 1024) {
      setUploadError('File exceeds the 5MB size limit.')
      return
    }
    setUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      const { data } = await client.post<Resume>('/resumes/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResume(data)
      setStep('job')
      showToast('Resume uploaded and parsed successfully.')
    } catch (err) {
      setUploadError(getErrorMessage(err))
    } finally {
      setUploading(false)
    }
  }

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setDragActive(false)
    const file = e.dataTransfer.files?.[0]
    if (file) handleFile(file)
  }

  const submitJobAndAnalyze = async () => {
    setJobError('')
    if (!title.trim() || description.trim().length < 20) {
      setJobError('Please provide a job title and a description of at least 20 characters.')
      return
    }
    if (!resume) return

    setStep('analyzing')
    try {
      const { data: job } = await client.post('/jobs', { title, company: company || null, description })
      const { data: analysis } = await client.post('/analyze', { resume_id: resume.id, job_id: job.id })
      navigate(`/app/analysis/${analysis.id}`)
    } catch (err) {
      setJobError(getErrorMessage(err))
      setStep('job')
    }
  }

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="font-display text-2xl font-bold text-ink-900">Analyze Resume</h1>
      <p className="mt-1 text-sm text-slate-500">Upload your resume, then paste the job description you're targeting.</p>

      {/* Step indicator */}
      <div className="mt-6 flex items-center gap-2 text-xs font-medium text-slate-400">
        <StepDot active={step !== 'upload'} label="Resume" />
        <div className="h-px w-8 bg-slate-200" />
        <StepDot active={step === 'analyzing'} label="Job" />
        <div className="h-px w-8 bg-slate-200" />
        <StepDot active={false} label="Results" />
      </div>

      {step === 'upload' && (
        <div className="card mt-6">
          <div
            onDragOver={(e) => { e.preventDefault(); setDragActive(true) }}
            onDragLeave={() => setDragActive(false)}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-16 text-center transition ${
              dragActive ? 'border-brand-500 bg-brand-50' : 'border-slate-300 hover:border-brand-300'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx"
              className="hidden"
              onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
            />
            {uploading ? (
              <>
                <Loader2 size={36} className="mb-3 animate-spin text-brand-600" />
                <p className="text-sm font-medium text-ink-900">Parsing your resume…</p>
              </>
            ) : (
              <>
                <UploadCloud size={36} className="mb-3 text-slate-400" />
                <p className="text-sm font-medium text-ink-900">Drag & drop your resume here, or click to browse</p>
                <p className="mt-1 text-xs text-slate-500">PDF or DOCX, up to 5MB</p>
              </>
            )}
          </div>
          {uploadError && (
            <div className="mt-4 flex items-center gap-2 rounded-lg bg-red-50 px-3 py-2.5 text-sm text-red-700">
              <AlertCircle size={16} /> {uploadError}
            </div>
          )}
        </div>
      )}

      {(step === 'job' || step === 'analyzing') && resume && (
        <div className="mt-6 space-y-4">
          <div className="card flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent-500/10 text-accent-500">
              <CheckCircle2 size={18} />
            </div>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-ink-900">{resume.filename}</p>
              <p className="text-xs text-slate-500">
                {resume.parsed_data.personal_info.name ?? 'Name not detected'} · {Object.values(resume.parsed_data.skills).flat().length} skills found
              </p>
            </div>
          </div>

          <div className="card space-y-4">
            <h2 className="flex items-center gap-2 font-display text-base font-semibold text-ink-900">
              <FileText size={16} /> Job Description
            </h2>
            {jobError && (
              <div className="flex items-center gap-2 rounded-lg bg-red-50 px-3 py-2.5 text-sm text-red-700">
                <AlertCircle size={16} /> {jobError}
              </div>
            )}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Job Title</label>
                <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Python Backend Developer" />
              </div>
              <div>
                <label className="label">Company (optional)</label>
                <input className="input" value={company} onChange={(e) => setCompany(e.target.value)} placeholder="Acme Corp" />
              </div>
            </div>
            <div>
              <label className="label">Description</label>
              <textarea
                className="input min-h-[180px] resize-y"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Paste the full job description here…"
              />
            </div>
            <button
              onClick={submitJobAndAnalyze}
              disabled={step === 'analyzing'}
              className="btn-primary w-full"
            >
              {step === 'analyzing' ? (
                <><Loader2 size={16} className="animate-spin" /> Analyzing…</>
              ) : (
                <>Analyze Match <ArrowRight size={16} /></>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function StepDot({ active, label }: { active: boolean; label: string }) {
  return (
    <span className={`flex items-center gap-1.5 ${active ? 'text-brand-600' : ''}`}>
      <span className={`h-2 w-2 rounded-full ${active ? 'bg-brand-600' : 'bg-slate-300'}`} />
      {label}
    </span>
  )
}
