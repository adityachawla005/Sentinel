import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import type { DetectionEvent } from '../types'

interface ChartPoint {
  index: number
  risk: number
  time: string
}

interface Props {
  events: DetectionEvent[]
}

export default function RiskChart({ events }: Props) {
  const data: ChartPoint[] = events
    .slice(0, 30)
    .reverse()
    .map((e, i) => ({
      index: i,
      risk: Math.round(e.scan_result?.risk_score ?? 0),
      time: e.timestamp ? new Date(e.timestamp).toLocaleTimeString() : '',
    }))

  return (
    <ResponsiveContainer width="100%" height={180}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis
          dataKey="time"
          tick={{ fill: '#475569', fontSize: 11 }}
          tickLine={false}
          axisLine={false}
          interval="preserveStartEnd"
        />
        <YAxis
          domain={[0, 100]}
          tick={{ fill: '#475569', fontSize: 11 }}
          tickLine={false}
          axisLine={false}
          width={30}
        />
        <Tooltip
          contentStyle={{ background: '#0f172a', border: '1px solid #334155', borderRadius: 8, fontSize: 12 }}
          labelStyle={{ color: '#94a3b8' }}
          itemStyle={{ color: '#ef4444' }}
        />
        <Line
          type="monotone"
          dataKey="risk"
          stroke="#ef4444"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 4, fill: '#ef4444' }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
