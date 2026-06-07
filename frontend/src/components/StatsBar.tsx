import type { Stats } from '../types'

interface StatCard {
  key: keyof Stats
  label: string
  color: string
}

const STAT_CARDS: StatCard[] = [
  { key: 'total_scanned', label: 'Messages Scanned', color: '#60a5fa' },
  { key: 'total_flagged', label: 'Flagged', color: '#f59e0b' },
  { key: 'total_blocked', label: 'Blocked', color: '#ef4444' },
]

interface Props {
  stats: Stats
}

export default function StatsBar({ stats }: Props) {
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16 }}>
      {STAT_CARDS.map(card => (
        <div key={card.key} style={{
          background: '#1e293b', borderRadius: 12, padding: '20px 24px',
          border: '1px solid #334155', borderTop: `3px solid ${card.color}`,
        }}>
          <div style={{ fontSize: 32, fontWeight: 700, color: card.color, fontVariantNumeric: 'tabular-nums' }}>
            {stats[card.key] ?? 0}
          </div>
          <div style={{ fontSize: 13, color: '#64748b', marginTop: 4 }}>{card.label}</div>
        </div>
      ))}
    </div>
  )
}
