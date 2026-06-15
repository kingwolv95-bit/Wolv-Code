import React from 'react'

export default function StatusBadge({status}:{status:'healthy'|'degraded'|'danger'|'info'|'warning'}){
  const cls = status === 'healthy' ? 'status-badge--healthy' : status === 'degraded' ? 'status-badge--degraded' : status === 'danger' ? 'status-badge--danger' : ''
  return <span className={`status-badge ${cls}`}>{status}</span>
}
import React from 'react'

export default function StatusBadge({status}:{status:string}){
  const cls = status === 'Healthy' ? 'status-badge status-badge--healthy' : status === 'Degraded' ? 'status-badge status-badge--degraded' : 'status-badge status-badge--danger'
  return (<span className={cls}>{status}</span>)
}
