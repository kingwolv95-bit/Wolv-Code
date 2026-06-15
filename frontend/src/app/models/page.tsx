"use client"
import React from 'react'

export default function Models(){
  const [roles] = React.useState(()=>([
    {role:'supervisor', model:'gpt-demo-1', latency:'120ms'},
    {role:'chat', model:'gpt-demo-2', latency:'98ms'},
    {role:'coder', model:'llm-local', latency:'430ms'},
    {role:'reviewer', model:'gpt-demo-1', latency:'150ms'},
    {role:'validator', model:'gpt-demo-2', latency:'210ms'},
  ]))

  const [history] = React.useState(()=> new Array(6).fill(0).map((_,i)=>({ts: Date.now()-i*60000, action: 'switched', role: roles[i%roles.length].role, model: roles[i%roles.length].model})))

  return (
    <div style={{background:'#0b0f14', color:'#e6edf3', minHeight:'100vh', padding:20}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Models</h2>
        <div style={{fontSize:13, color:'#9fb0c8'}}>Configured roles: {roles.length}</div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'360px 1fr', gap:12, marginTop:12}}>
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Role Mappings</h4>
            <div style={{display:'flex', flexDirection:'column', gap:8}}>
              {roles.map(r=> (
                <div key={r.role} style={{padding:10, borderRadius:6, background:'#07232b', display:'flex', justifyContent:'space-between', alignItems:'center'}}>
                  <div>
                    <div style={{fontWeight:700}}>{r.role}</div>
                    <div style={{fontSize:12, color:'#9fb0c8'}}>{r.model}</div>
                  </div>
                  <div style={{textAlign:'right'}}>
                    <div style={{fontSize:12, color:'#9fb0c8'}}>{r.latency}</div>
                    <div style={{marginTop:6}}><button className="ui-button--secondary" onClick={()=>alert('Switched model for '+r.role)}>Switch</button></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <h4 style={{marginTop:0}}>Recent Changes</h4>
            <div style={{display:'grid', gap:8}}>
              {history.map((h,i)=> (
                <div key={i} style={{padding:8, borderRadius:6, background:'#07232b'}}>
                  <div style={{fontSize:13}}><strong>{h.role}</strong> {h.action} to <em>{h.model}</em></div>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>{new Date(h.ts).toLocaleString()}</div>
                </div>
              ))}
            </div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Usage</h4>
            <div style={{display:'flex', gap:8, marginTop:8}}>
              <div style={{flex:1, padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>Tokens / 24h</div>
                <div style={{fontWeight:700}}>1.2M</div>
              </div>
              <div style={{flex:1, padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>Est. Cost</div>
                <div style={{fontWeight:700}}>$12.40</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
