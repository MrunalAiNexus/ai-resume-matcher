interface Props {
  label: string
  value: number
}

function barColor(value: number) {
  if (value >= 75) return 'bg-accent-500'
  if (value >= 50) return 'bg-brand-500'
  return 'bg-amber-500'
}

export default function ScoreBar({ label, value }: Props) {
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm">
        <span className="font-medium text-ink-800">{label}</span>
        <span className="font-semibold text-ink-900">{value.toFixed(0)}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
        <div className={`h-full rounded-full ${barColor(value)}`} style={{ width: `${Math.min(value, 100)}%` }} />
      </div>
    </div>
  )
}
