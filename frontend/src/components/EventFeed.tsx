import EventCard from './EventCard'
import type { DetectionEvent } from '../types'

interface Props {
  events: DetectionEvent[]
}

export default function EventFeed({ events }: Props) {
  if (events.length === 0) {
    return (
      <div style={{
        background: '#1e293b', borderRadius: 12, border: '1px solid #334155',
        padding: '48px 24px', textAlign: 'center', color: '#475569',
      }}>
        No events yet. Connect a WebSocket client through the proxy to start scanning.
      </div>
    )
  }
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10, maxHeight: 520, overflowY: 'auto' }}>
      {events.map(event => (
        <EventCard key={event.id} event={event} />
      ))}
    </div>
  )
}
