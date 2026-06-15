import React from 'react'

export default function Tabs({tabs, active, onChange}:{tabs:{id:string,label:string}[], active:string, onChange:(id:string)=>void}){
  return (
    <div style={{display:'flex',gap:8}}>
      {tabs.map(t=> (
        <button key={t.id} onClick={()=>onChange(t.id)} style={{padding:'8px 12px',borderRadius:8,background: t.id===active ? 'var(--ai-accent)' : 'transparent', color: t.id===active ? 'white' : 'var(--text-secondary)', border:'none', cursor:'pointer'}}>{t.label}</button>
      ))}
    </div>
  )
}
