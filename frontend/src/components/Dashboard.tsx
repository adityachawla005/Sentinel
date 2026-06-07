import StatsBar from './StatsBar'
import RiskChart from './RiskChart'
import EventFeed from './EventFeed'
import type { DetectionEvent, Stats } from '../types'

interface Props {
  events: DetectionEvent[]
  stats: Stats
  connected: boolean
}

export default function Dashboard({ events, stats, connected }: Props) {
  return (
    <div style={{ minHeight: '100vh', background: '#0f172a', padding: '24px' }}>
      <header style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 28 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 28, fontWeight: 700, color: '#f1f5f9', letterSpacing: '-0.5px' }}>
            <span style={{ color: '#ef4444' }}>⬡</span> Sentinel
          </h1>
          <p style={{ margin: '4px 0 0', fontSize: 13, color: '#64748b' }}>Real-time Data Loss Prevention Proxy</p>
        </div>
        <div style={{
          display: 'flex', alignItems: 'center', gap: 8,
          background: '#1e293b', padding: '8px 16px', borderRadius: 8,
          fontSize: 13, color: connected ? '#22c55e' : '#64748b',
        }}>
          <span style={{ width: 8, height: 8, borderRadius: '50%', background: connected ? '#22c55e' : '#64748b', display: 'inline-block' }} />
          {connected ? 'Live' : 'Connecting…'}
        </div>
      </header>

      <StatsBar stats={stats} />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginTop: 20 }}>
        <div style={{ background: '#1e293b', borderRadius: 12, padding: 20, border: '1px solid #334155' }}>
          <h2 style={{ margin: '0 0 16px', fontSize: 14, fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Risk Score Timeline
          </h2>
          <RiskChart events={events} />
        </div>
        <div style={{ background: '#1e293b', borderRadius: 12, padding: 20, border: '1px solid #334155' }}>
          <h2 style={{ margin: '0 0 16px', fontSize: 14, fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Detection Breakdown
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {([
              { label: 'Blocked', value: stats.total_blocked, color: '#ef4444' },
              { label: 'Redacted', value: stats.total_redacted, color: '#f59e0b' },
              { label: 'Allowed', value: Math.max(0, stats.total_scanned - stats.total_flagged), color: '#22c55e' },
            ] as const).map(item => (
              <div key={item.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 4 }}>
                  <span style={{ color: '#94a3b8' }}>{item.label}</span>
                  <span style={{ color: item.color, fontWeight: 600 }}>{item.value}</span>
                </div>
                <div style={{ height: 6, background: '#0f172a', borderRadius: 3, overflow: 'hidden' }}>
                  <div style={{
                    height: '100%',
                    width: `${stats.total_scanned ? (item.value / stats.total_scanned) * 100 : 0}%`,
                    background: item.color, borderRadius: 3, transition: 'width 0.4s ease',
                  }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={{ marginTop: 20 }}>
        <h2 style={{ margin: '0 0 16px', fontSize: 14, fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          Live Event Feed <span style={{ color: '#334155', fontWeight: 400 }}>({events.length})</span>
        </h2>
        <EventFeed events={events} />
      </div>
    </div>
  )
}
