interface Props {
  score: number
  size?: number
  label?: string
}

function tone(score: number) {
  if (score >= 75) return { ring: '#14b8a6', text: 'text-accent-500', label: 'Strong Match' }
  if (score >= 50) return { ring: '#3d6bf5', text: 'text-brand-600', label: 'Moderate Match' }
  return { ring: '#f59e0b', text: 'text-amber-600', label: 'Needs Work' }
}

export default function ScoreRing({ score, size = 160, label }: Props) {
  const t = tone(score)
  const radius = (size - 16) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} stroke="#e2e8f0" strokeWidth={12} fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={t.ring}
          strokeWidth={12}
          fill="none"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.8s ease' }}
        />
      </svg>
      <div className="-mt-[104px] flex flex-col items-center">
        <span className="font-display text-4xl font-bold text-ink-900">{score.toFixed(0)}%</span>
        <span className={`mt-1 text-sm font-semibold ${t.text}`}>{label ?? t.label}</span>
      </div>
    </div>
  )
}
