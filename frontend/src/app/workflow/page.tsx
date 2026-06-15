"use client"

import React from 'react'
import { useRouter } from 'next/navigation'

export default function WorkflowPage() {
  const [task, setTask] = React.useState('Generate integration tests for API')
  const [runs, setRuns] = React.useState<any[]>(() => (new Array(6).fill(0).map((_,i)=>({
    id: `run-${Date.now()-i*60000}`,
    task: ['Build integration tests','Refactor API client','Add CI checks','Upgrade deps','Lint and fix'][i%5],
    status: ['completed','failed','running','completed','completed'][i%5],
    started: new Date(Date.now()-i*60000).toISOString(),
    duration: `${30 + i*12}s`
  }))))
  const [logs, setLogs] = React.useState<string[]>([])
  const [selectedRun, setSelectedRun] = React.useState<any|null>(null)
  const [result, setResult] = React.useState<any>(null)
  const [running, setRunning] = React.useState(false)

  function addLog(line:string){
    setLogs(l=>[...l, `${new Date().toLocaleTimeString()} - ${line}`])
  }

  async function run(){
    setRunning(true)
    addLog('Starting workflow...')
    // mock a timeline
    const runId = `run-${Date.now()}`
    const newRun = {id:runId, task, status:'running', started: new Date().toISOString(), duration: '—'}
    setRuns(r=>[newRun, ...r].slice(0,20))
    setSelectedRun(newRun)
    await new Promise(r=>setTimeout(r, 800))
    addLog('Planning steps')
    await new Promise(r=>setTimeout(r, 600))
    addLog('Executing step 1: fetch repo')
    await new Promise(r=>setTimeout(r, 800))
    addLog('Executing step 2: apply changes')
    await new Promise(r=>setTimeout(r, 800))
    addLog('Validating changes')
    await new Promise(r=>setTimeout(r, 600))
    addLog('Workflow complete')
    setRuns(r=>r.map(x=> x.id === runId ? {...x, status:'completed', finished: new Date().toISOString(), duration: '48s'} : x))
    setResult({summary:'3 files changed, tests added', run_id: runId, artifacts: ['tests/api.test.ts','src/api/client.ts']})
    setRunning(false)
  }

  return (
    <div style={{minHeight:'100vh', padding:20, background:'#0b0f14', color:'#e6edf3'}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Workflow</h2>
        <div style={{display:'flex', gap:8}}>
          <input value={task} onChange={e=>setTask(e.target.value)} style={{width:420, padding:8, borderRadius:6, border:'1px solid rgba(255,255,255,0.04)', background:'#05121a', color:'#e6edf3'}} />
          <button onClick={run} disabled={running} style={{padding:'8px 12px'}}>{running ? 'Running...' : 'Run'}</button>
        </div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'320px 1fr 420px', gap:16, marginTop:16}}>
        {/* Left: History */}
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <div style={{fontWeight:700, marginBottom:8}}>Recent Runs</div>
            <div style={{display:'flex', flexDirection:'column', gap:8}}>
              {runs.map(r=> (
                <div key={r.id} onClick={()=>setSelectedRun(r)} style={{padding:10, borderRadius:6, cursor:'pointer', background: selectedRun?.id === r.id ? '#07232b' : 'transparent', display:'flex', justifyContent:'space-between', alignItems:'center'}}>
                  <div>
                    <div style={{fontWeight:700, fontSize:13}}>{r.task}</div>
                    <div style={{fontSize:12, color:'#9fb0c8'}}>{new Date(r.started).toLocaleTimeString()} • {r.id}</div>
                  </div>
                  <div style={{textAlign:'right'}}>
                    <div style={{fontWeight:700}}>{r.status}</div>
                    <div style={{fontSize:12, color:'#9fb0c8'}}>{r.duration || '—'}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Center: Visual Graph */}
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, minHeight:480}}>
            <div style={{fontWeight:700, marginBottom:12}}>Visual Workflow</div>
            <div style={{display:'flex', justifyContent:'center', alignItems:'center', height:420}}>
              <svg width="820" height="360" viewBox="0 0 820 360">
                {/* Links */}
                <line x1="80" y1="60" x2="260" y2="60" stroke="#233" strokeWidth="2" />
                <line x1="260" y1="60" x2="440" y2="60" stroke="#233" strokeWidth="2" />
                <line x1="440" y1="60" x2="620" y2="60" stroke="#233" strokeWidth="2" />
                <line x1="260" y1="180" x2="440" y2="180" stroke="#233" strokeWidth="2" />
                {/* Nodes */}
                {renderNode(80,60,'Planner')}
                {renderNode(260,60,'Architect')}
                {renderNode(440,60,'Coder')}
                {renderNode(620,60,'Reviewer')}
                {renderNode(260,180,'Tester')}
                {renderNode(440,180,'Validator')}
              </svg>
            </div>
            <div style={{fontSize:12, color:'var(--text-secondary)', marginTop:8}}>Nodes are interactive in full product — here shown for demo.</div>
          </div>
        </div>

        {/* Right: Inspector */}
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <div style={{fontWeight:700}}>Inspector</div>
            {!selectedRun && <div style={{color:'#9fb0c8', marginTop:8}}>Select a run to see details</div>}
            {selectedRun && (
              <div style={{marginTop:8}}>
                <div style={{fontWeight:700}}>{selectedRun.task}</div>
                <div style={{fontSize:12, color:'#9fb0c8'}}>{selectedRun.id} • {new Date(selectedRun.started).toLocaleString()}</div>
                <div style={{marginTop:8}}><strong>Status:</strong> {selectedRun.status}</div>
                <div style={{marginTop:6}}><strong>Duration:</strong> {selectedRun.duration || '—'}</div>
                <div style={{marginTop:8}}><strong>Artifacts</strong>
                  <ul style={{marginTop:6}}>
                    {(result?.artifacts || []).map((a:string,i:number)=>(<li key={i} style={{fontSize:13}}>{a}</li>))}
                  </ul>
                </div>
              </div>
            )}
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <div style={{fontWeight:700}}>Execution Log</div>
            <div style={{maxHeight:260, overflow:'auto', marginTop:8}}>
              {logs.length === 0 && <div style={{color:'#9fb0c8'}}>No logs yet. Run a workflow to generate logs.</div>}
              {logs.map((l,i)=> <div key={i} style={{fontSize:13, color:'#dbeaf6', paddingBottom:6}}>{l}</div>)}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function WorkflowQuickActions(){
  const router = useRouter()

  return (
    <div style={{display:'flex', gap:8}}>
      <button onClick={()=>router.push('/workflow')} className="ui-button">New Workflow</button>
      <button onClick={()=>router.push('/workflow?tab=history')} className="ui-button--secondary">View History</button>
      <button onClick={()=>{ alert('Started project scan — results will appear in Activity') }} className="ui-button--secondary">Scan Projects</button>
      <button onClick={()=>router.push('/models')} className="ui-button--secondary">Model Config</button>
    </div>
  )
}

function renderNode(x:number,y:number,label:string){
  return (
    <g key={label}>
      <rect x={x-70/2} y={y-28} width={140} height={48} rx={8} fill="#07232b" stroke="#174" />
      <text x={x} y={y} fill="#dbeaf6" fontSize={13} fontWeight={600} textAnchor="middle" dominantBaseline="middle">{label}</text>
    </g>
  )
}
