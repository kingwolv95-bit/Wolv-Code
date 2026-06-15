import React from 'react'

export default function PageHeader({title, subtitle, actions}:{title:string, subtitle?:string, actions?:React.ReactNode}){
  return (
    <div style={{display:'flex', justifyContent:'space-between', alignItems:'flex-start', gap:16}}>
      <div>
        <h1 style={{fontSize:36, margin:0}}>{title}</h1>
        {subtitle && <div className="muted" style={{marginTop:8}}>{subtitle}</div>}
      </div>
      <div style={{display:'flex', gap:8, alignItems:'center'}}>
        {actions}
      </div>
    </div>
  )
}
