"use client"
import React from 'react'

export default function Projects(){
  const [projects] = React.useState(()=> new Array(9).fill(0).map((_,i)=>({
    id:`proj-${i+1}`,
    name:[ 'Agent Builder','Data Pipeline','UI Console','API Gateway','ML Pipeline','Infra','Auth Service','Analytics','Docs'][i%9],
    repo:`github.com/acme/repo-${i+1}`,
    runs: Math.floor(Math.random()*800)+10,
    lastRun: `${Math.floor(Math.random()*60)}m ago`,
    health: ['Healthy','Degraded','Warning'][i%3]
  })))

  const [q, setQ] = React.useState('')
  const [selected, setSelected] = React.useState(projects[0])

  const filtered = projects.filter(p => p.name.toLowerCase().includes(q.toLowerCase()) || p.repo.toLowerCase().includes(q.toLowerCase()))

  return (
    <div style={{background:'#0b0f14', color:'#e6edf3', minHeight:'100vh', padding:20}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Projects</h2>
        <div style={{display:'flex', gap:8}}>
          <input placeholder="Search projects or repo" value={q} onChange={e=>setQ(e.target.value)} style={{width:340, padding:8, borderRadius:6, border:'1px solid rgba(255,255,255,0.04)', background:'#05121a', color:'#e6edf3'}} />
          <button onClick={()=>setQ('')} className="ui-button--secondary">Clear</button>
        </div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'1fr 360px', gap:12, marginTop:12}}>
        <div>
          <div style={{display:'grid', gap:8}}>
            {filtered.map(p=> (
              <div key={p.id} style={{padding:12, background:'#05121a', borderRadius:8, marginBottom:6, display:'flex', justifyContent:'space-between', alignItems:'center', cursor:'pointer'}} onClick={()=>setSelected(p)}>
                <div>
                  <div style={{fontWeight:700}}>{p.name}</div>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>{p.repo}</div>
                </div>
                <div style={{textAlign:'right'}}>
                  <div style={{fontWeight:700}}>{p.runs} runs</div>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>Last: {p.lastRun}</div>
                  <div style={{marginTop:6}}><span style={{padding:'4px 8px', borderRadius:6, background: p.health==='Healthy' ? 'rgba(34,197,94,0.12)' : p.health==='Warning' ? 'rgba(250,204,21,0.12)' : 'rgba(239,68,68,0.08)'}}>{p.health}</span></div>
                </div>
              </div>
            ))}
            {filtered.length === 0 && <div style={{padding:12, background:'#05121a', borderRadius:8}}>No projects match.</div>}
          </div>
        </div>

        <div>
          <div style={{background:'#07121a', padding:12, borderRadius:8}}>
            <div style={{fontWeight:700}}>{selected.name}</div>
            <div style={{fontSize:12, color:'#9fb0c8'}}>{selected.repo}</div>
            <div style={{display:'flex', gap:8, marginTop:12}}>
              <button className="ui-button--secondary" onClick={()=>alert('Open repo')}>Open Repo</button>
              <button className="ui-button--secondary" onClick={()=>alert('Run CI')}>Run CI</button>
              <button className="ui-button--secondary" onClick={()=>alert('View pipeline')}>Pipeline</button>
            </div>

            <div style={{marginTop:12}}>
              <div style={{fontSize:13}}><strong>Recent Runs:</strong></div>
              <div style={{display:'flex', gap:8, marginTop:8}}>
                <div style={{flex:1, padding:10, background:'#07232b', borderRadius:6}}>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>Last run</div>
                  <div style={{fontWeight:700}}>3m ago</div>
                </div>
                <div style={{flex:1, padding:10, background:'#07232b', borderRadius:6}}>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>Avg duration</div>
                  <div style={{fontWeight:700}}>128s</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
