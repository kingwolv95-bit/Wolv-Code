import React from 'react'
import Link from 'next/link'

function Section({title, items}:{title:string, items:{label:string, href:string}[]}){
  return (
    <div style={{marginBottom:16}}>
      <div style={{fontSize:12, color:'var(--text-secondary)', marginBottom:8}}>{title}</div>
      <div style={{display:'flex', flexDirection:'column', gap:6}}>
        {items.map(it => (
          <Link
            key={it.href}
            href={it.href}
            style={{padding:'8px 10px', borderRadius:8, color:'var(--text-primary)', textDecoration:'none'}}
          >
            {it.label}
          </Link>
        ))}
      </div>
    </div>
  )
}

export default function Sidebar(){
  return (
    <aside className="app-shell__sidebar">
      <div style={{fontSize:14, fontWeight:800, marginBottom:8}}>AI Software Factory — Frontend</div>
      <div style={{fontSize:12, color:'var(--text-secondary)', marginBottom:20}}>Dashboard and tools UI scaffold. Connects to backend at /api by default.</div>

      <Section title="Overview" items={[{label:'Dashboard', href:'/dashboard'}]} />
      <Section title="Factory" items={[{label:'Workflow', href:'/workflow'},{label:'Agents', href:'/agents'},{label:'Tasks', href:'/tasks'},{label:'Approvals', href:'/approvals'}]} />
      <Section title="Development" items={[{label:'Projects', href:'/projects'},{label:'Repository', href:'/repository'},{label:'Workspace', href:'/workspace'},{label:'Memory Graph', href:'/memory-graph'}]} />
      <Section title="AI" items={[{label:'Chat', href:'/chat'},{label:'Models', href:'/models'},{label:'Providers', href:'/providers'}]} />
      <Section title="Observability" items={[{label:'Logs', href:'/observability'},{label:'Metrics', href:'/metrics'},{label:'Traces', href:'/traces'},{label:'Streaming', href:'/streaming'}]} />
      <Section title="Administration" items={[{label:'Settings', href:'/settings'},{label:'Diagnostics', href:'/diagnostics'}]} />

      <div style={{marginTop:24, borderTop:'1px solid rgba(255,255,255,0.03)', paddingTop:12}}>
        <div style={{fontSize:12, color:'var(--text-secondary)'}}>System health</div>
        <div style={{marginTop:8}}><span className="status-badge status-badge--healthy">OK</span></div>
      </div>
    </aside>
  )
}
