export type Severity = 'low' | 'medium' | 'high' | 'critical'
export type Action = 'allow' | 'redact' | 'block'
export type Direction = 'inbound' | 'outbound'

export interface Detection {
  stage: 1 | 2 | 3
  type: string
  value: string
  reason: string
  confidence: number
  severity: Severity
  needs_arbitration?: boolean
}

export interface ScanResult {
  message: string
  direction: Direction
  detections: Detection[]
  action: Action
  redacted_message: string | null
  risk_score: number
  latency_ms: number
}

export interface DetectionEvent {
  id: string
  timestamp: string
  scan_result: ScanResult
}

export interface Stats {
  total_scanned: number
  total_flagged: number
  total_blocked: number
  total_redacted: number
}
