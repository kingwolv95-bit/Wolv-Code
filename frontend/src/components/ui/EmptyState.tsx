import React from 'react'

export default function EmptyState({title, subtitle}:{title:string, subtitle?:string}){
  return (
    <div style={{textAlign:'center', padding:40}}>
      <div style={{fontSize:20, fontWeight:700}}>{title}</div>
      {subtitle && <div className="muted" style={{marginTop:8}}>{subtitle}</div>}
    </div>
  )
}
