import React from 'react'

export default function MetricCard({title, value, hint}:{title:string, value:React.ReactNode, hint?:string}){
  return (
    <div className="card metric-card">
      <div className="muted" style={{fontSize:14}}>{title}</div>
      <div style={{fontSize:24,fontWeight:700}}>{value}</div>
      {hint && <div className="muted small">{hint}</div>}
    </div>
  )
}
