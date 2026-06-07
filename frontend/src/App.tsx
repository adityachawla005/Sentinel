import { useEffect, useState, useRef, useCallback } from 'react'
import Dashboard from './components/Dashboard'
import type { DetectionEvent, Stats } from './types'

const WS_URL = 'ws://localhost:8000/ws/dashboard'
const API_BASE = 'http://localhost:8000'

const DEFAULT_STATS: Stats = {
  total_scanned: 0,
  total_flagged: 0,
  total_blocked: 0,
  total_redacted: 0,
}

export default function App() {
  const [events, setEvents] = useState<DetectionEvent[]>([])
  const [stats, setStats] = useState<Stats>(DEFAULT_STATS)
  const [connected, setConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)

  const fetchInitial = useCallback(async () => {
    try {
      const [evRes, stRes] = await Promise.all([
        fetch(`${API_BASE}/api/events`),
        fetch(`${API_BASE}/api/stats`),
      ])
      const [evData, stData]: [DetectionEvent[], Stats] = await Promise.all([
        evRes.json(),
        stRes.json(),
      ])
      setEvents(evData.slice(0, 50))
      setStats(stData)
    } catch {
      // backend not yet ready
    }
  }, [])

  useEffect(() => {
    fetchInitial()
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null

    const connect = () => {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => setConnected(true)
      ws.onclose = () => {
        setConnected(false)
        reconnectTimer = setTimeout(connect, 3000)
      }
      ws.onerror = () => ws.close()
      ws.onmessage = (e: MessageEvent<string>) => {
        try {
          const event = JSON.parse(e.data) as DetectionEvent
          setEvents(prev => [event, ...prev].slice(0, 100))
          setStats(prev => {
            const action = event.scan_result?.action
            return {
              total_scanned: prev.total_scanned + 1,
              total_flagged: action !== 'allow' ? prev.total_flagged + 1 : prev.total_flagged,
              total_blocked: action === 'block' ? prev.total_blocked + 1 : prev.total_blocked,
              total_redacted: action === 'redact' ? prev.total_redacted + 1 : prev.total_redacted,
            }
          })
        } catch {
          // ignore malformed events
        }
      }
    }

    connect()
    return () => {
      if (reconnectTimer) clearTimeout(reconnectTimer)
      wsRef.current?.close()
    }
  }, [fetchInitial])

  return <Dashboard events={events} stats={stats} connected={connected} />
}
