"use client"
import React from 'react'

export default function Observability(){
  const [logs] = React.useState(() => new Array(28).fill(0).map((_,i)=>({
    id: `log-${i}`,
    ts: Date.now() - i*60000,
    level: ['info','warn','error'][i%3],
    message: ['Agent executed','Validation failed','Deployment started'][i%3],
    details: {run: `run-${1000+i}`, project: ['Agent Builder','Data Pipeline'][i%2]}
  })))

  const [metrics] = React.useState(()=>({
    total_runs: 1842,
    avg_duration: 2.34,
    avg_files_changed: 3.2,
    validation_ok_rate: 0.954,
    errors_last_hour: 4,
    p95_latency_ms: 482
  }))

  return (
    <div style={{background:'#0b0f14', color:'#e6edf3', minHeight:'100vh', padding:20}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Observability</h2>
        <div style={{fontSize:13, color:'#9fb0c8'}}>Last updated: a few seconds ago</div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'360px 1fr', gap:12, marginTop:12}}>
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <h4 style={{marginTop:0}}>Overview Metrics</h4>
            <div style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:8}}>
              <div style={{padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>Total runs</div>
                <div style={{fontWeight:700, fontSize:20}}>{metrics.total_runs}</div>
              </div>
              <div style={{padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>Validation OK</div>
                <div style={{fontWeight:700, fontSize:20}}>{(metrics.validation_ok_rate*100).toFixed(1)}%</div>
              </div>
              <div style={{padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>Errors (1h)</div>
                <div style={{fontWeight:700, fontSize:20}}>{metrics.errors_last_hour}</div>
              </div>
              <div style={{padding:10, background:'#07232b', borderRadius:6}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>P95 Latency</div>
                <div style={{fontWeight:700, fontSize:20}}>{metrics.p95_latency_ms}ms</div>
              </div>
            </div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Quick Checks</h4>
            <div style={{display:'flex', gap:8, marginTop:8}}>
              <button className="ui-button--secondary" onClick={()=>alert('Fetching logs...')}>Fetch Logs</button>
              <button className="ui-button--secondary" onClick={()=>alert('Running diagnostics...')}>Run Diagnostics</button>
            </div>
          </div>
        </div>

        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Recent Logs</h4>
            <div style={{maxHeight:620, overflow:'auto', marginTop:8}}>
              <table style={{width:'100%', borderCollapse:'collapse'}}>
                <thead>
                  <tr>
                    <th style={{textAlign:'left', padding:8, color:'#9fb0c8'}}>Time</th>
                    <th style={{textAlign:'left', padding:8, color:'#9fb0c8'}}>Level</th>
                    <th style={{textAlign:'left', padding:8, color:'#9fb0c8'}}>Message</th>
                    <th style={{textAlign:'left', padding:8, color:'#9fb0c8'}}>Details</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map(l=> (
                    <tr key={l.id} style={{borderBottom:'1px solid rgba(255,255,255,0.03)'}}>
                      <td style={{padding:8, fontSize:13}}>{new Date(l.ts).toLocaleTimeString()}</td>
                      <td style={{padding:8, fontSize:13}}>{l.level}</td>
                      <td style={{padding:8, fontSize:13}}>{l.message}</td>
                      <td style={{padding:8, fontSize:13, color:'#9fb0c8'}}>{l.details.run} • {l.details.project}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
