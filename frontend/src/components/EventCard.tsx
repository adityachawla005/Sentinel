import type { DetectionEvent, Action, Severity } from '../types'

const ACTION_COLORS: Record<Action, string> = {
  block: '#ef4444',
  redact: '#f59e0b',
  allow: '#22c55e',
}

const SEVERITY_COLORS: Record<Severity, string> = {
  critical: '#ef4444',
  high: '#f97316',
  medium: '#f59e0b',
  low: '#60a5fa',
}

const STAGE_LABELS: Record<1 | 2 | 3, string> = {
  1: 'Pattern',
  2: 'Semantic',
  3: 'AI Arbiter',
}

interface Props {
  event: DetectionEvent
}

export default function EventCard({ event }: Props) {
  const result = event.scan_result
  const action = result.action
  const color = ACTION_COLORS[action] ?? '#64748b'
  const topDetection = result.detections[0]
  const messagePreview = (result.redacted_message ?? result.message ?? '').slice(0, 120)

  return (
    <div style={{
      background: '#1e293b', borderRadius: 10, padding: '14px 18px',
      border: '1px solid #334155', borderLeft: `4px solid ${color}`,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
        <span style={{
          background: `${color}22`, color, fontSize: 11, fontWeight: 700,
          padding: '2px 10px', borderRadius: 20, textTransform: 'uppercase', letterSpacing: '0.05em',
        }}>
          {action}
        </span>
        <span style={{
          background: '#0f172a', color: '#64748b', fontSize: 11,
          padding: '2px 10px', borderRadius: 20, textTransform: 'capitalize',
        }}>
          {result.direction}
        </span>
        {topDetection && (
          <span style={{ background: '#0f172a', color: '#60a5fa', fontSize: 11, padding: '2px 10px', borderRadius: 20 }}>
            Stage {topDetection.stage} — {STAGE_LABELS[topDetection.stage]}
          </span>
        )}
        <span style={{ marginLeft: 'auto', fontSize: 11, color: '#475569' }}>
          {event.timestamp ? new Date(event.timestamp).toLocaleTimeString() : ''}
        </span>
        <span style={{ background: '#0f172a', borderRadius: 6, padding: '2px 8px', fontSize: 11, color, fontWeight: 600 }}>
          Risk {Math.round(result.risk_score)}
        </span>
      </div>

      {topDetection && (
        <div style={{ fontSize: 12, color: '#94a3b8', marginBottom: 6 }}>
          <span style={{ color: SEVERITY_COLORS[topDetection.severity], fontWeight: 600 }}>
            [{topDetection.severity.toUpperCase()}]
          </span>{' '}
          {topDetection.type} — {topDetection.reason}
        </div>
      )}

      <div style={{
        fontFamily: 'monospace', fontSize: 12, color: '#64748b',
        background: '#0f172a', padding: '8px 12px', borderRadius: 6,
        overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
      }}>
        {messagePreview || <em>empty message</em>}
      </div>

      {result.detections.length > 1 && (
        <div style={{ marginTop: 6, fontSize: 11, color: '#475569' }}>
          +{result.detections.length - 1} more detection{result.detections.length > 2 ? 's' : ''}
        </div>
      )}
    </div>
  )
}
