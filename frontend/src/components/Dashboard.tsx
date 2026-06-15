"use client"
import React from 'react'
import { useRouter } from 'next/navigation'
import MetricCard from './ui/MetricCard'
import Badge from './ui/Badge'
import { useToast, ToastContainer } from './ui/Toast'
import PageHeader from './ui/PageHeader'
import AppCard from './ui/AppCard'
import ArtifactsPanel from './ArtifactsPanel'

export default function Dashboard() {
  const metrics = [
    { title: 'Active Projects', value: '12', hint: '+2 this week' },
    { title: 'Executions Today', value: '342', hint: '+28% vs yesterday' },
    { title: 'Success Rate', value: '98.2%', hint: 'Avg latency: 1.2s' },
    { title: 'System Health', value: 'Healthy', hint: 'All services online' }
  ]

  const recentActivity = [
    { time: '2m ago', event: 'Codebase indexing completed', project: 'Agent Builder', type: 'success' },
    { time: '8m ago', event: 'Workflow execution failed', project: 'Data Pipeline', type: 'error' },
    { time: '15m ago', event: 'Model switched to GPT-4', project: 'Chat', type: 'info' },
    { time: '22m ago', event: 'Workspace validated', project: 'UI Console', type: 'success' },
    { time: '35m ago', event: 'Agent review completed', project: 'Agent Builder', type: 'success' },
    { time: '48m ago', event: 'Deployment initiated', project: 'Data Pipeline', type: 'info' }
  ]

  const executionMetrics = [
    { hour: '00:00', executions: 24, success: 23 },
    { hour: '06:00', executions: 42, success: 41 },
    { hour: '12:00', executions: 68, success: 67 },
    { hour: '18:00', executions: 89, success: 87 },
    { hour: '23:59', executions: 119, success: 117 }
  ]

  const { items, push } = useToast()
  const router = useRouter()

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', gap: 32 }}>
      <PageHeader title="Dashboard" subtitle="System overview and execution metrics" actions={<div />} />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
        {metrics.map((m, i) => <MetricCard key={i} title={m.title} value={m.value} hint={m.hint} />)}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
          <AppCard>
            <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>Recent Activity</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {recentActivity.map((a, i) => (
                <div key={i} style={{ display: 'flex', gap: 12, paddingBottom: 12, borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                  <div style={{ width: 8, height: 8, borderRadius: '50%', background: a.type === 'success' ? 'var(--success)' : a.type === 'error' ? 'var(--danger)' : 'var(--info)', marginTop: 6 }} />
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{a.time}</div>
                    <div style={{ fontSize: 14, fontWeight: 500, marginTop: 2 }}>{a.event}</div>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{a.project}</div>
                  </div>
                </div>
              ))}
            </div>
          </AppCard>

          <AppCard>
            <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>Execution Volume</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 8 }}>
              {executionMetrics.map((m, i) => (
                <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  <div style={{ height: 120, background: 'linear-gradient(180deg, rgba(123,58,237,0.3), rgba(123,58,237,0.05))', borderRadius: 8, position: 'relative' }}>
                    <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, height: `${(m.success / m.executions) * 100}%`, background: 'var(--success)', borderRadius: '0 0 8px 8px' }} />
                  </div>
                  <div style={{ fontSize: 12, textAlign: 'center' }}>
                    <div style={{ fontWeight: 600 }}>{m.executions}</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: 11 }}>{m.hour}</div>
                  </div>
                </div>
              ))}
            </div>
          </AppCard>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
          <AppCard>
            <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>System Status</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: 12, borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                <span>API Uptime</span>
                <Badge className="status-badge--healthy">99.97%</Badge>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: 12, borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                <span>Avg Latency</span>
                <span style={{ fontWeight: 600 }}>142ms</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: 12, borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                <span>Queue Depth</span>
                <span style={{ fontWeight: 600 }}>23</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span>Active Workers</span>
                <span style={{ fontWeight: 600 }}>8/10</span>
              </div>
            </div>
          </AppCard>

          <AppCard>
            <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>Agent Status</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {[0,1,2].map((i)=> (
                <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: 8, borderRadius: 8, background: 'rgba(123,58,237,0.05)' }}>
                  <div>
                    <div style={{ fontSize: 13, fontWeight: 500 }}>{['Planner','Architect','Coder'][i]}</div>
                    <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{['GPT-4','GPT-4','Claude-3'][i]}</div>
                  </div>
                  <Badge className={'status-badge--healthy'}>{'Active'}</Badge>
                </div>
              ))}
            </div>
          </AppCard>

          <AppCard>
            <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>Quick Actions</h3>
            <div style={{display:'flex', gap:8}}>
              <button onClick={()=>{router.push('/workflow')}} className="ui-button">New Workflow</button>
              <button onClick={()=>{router.push('/workflow?tab=history')}} className="ui-button--secondary">View History</button>
            </div>
          </AppCard>

          <ArtifactsPanel />
        </div>
      </div>

      <div>
        <h3 style={{ margin: '0 0 16px 0', fontSize: 18, fontWeight: 600 }}>Project Health</h3>
        <div className="card">
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Project</th>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Status</th>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Branch</th>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Last Run</th>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Executions</th>
                <th style={{ textAlign: 'left', padding: 12, fontSize: 12, color: 'var(--text-secondary)', fontWeight: 500, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>Health</th>
              </tr>
            </thead>
            <tbody>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                <td style={{ padding: 12, fontWeight: 500 }}>Agent Builder</td>
                <td style={{ padding: 12 }}><Badge className={'status-badge--healthy'}>Healthy</Badge></td>
                <td style={{ padding: 12, fontSize: 13, color: 'var(--text-secondary)' }}>main</td>
                <td style={{ padding: 12, fontSize: 13, color: 'var(--text-secondary)' }}>2m ago</td>
                <td style={{ padding: 12, fontWeight: 500 }}>248</td>
                <td style={{ padding: 12, fontWeight: 500 }}>99.1%</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
