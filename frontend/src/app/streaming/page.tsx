"use client"
import React from 'react'

export default function StreamingChat(){
  const [prompt, setPrompt] = React.useState('Generate a summary of recent runs')
  const [out, setOut] = React.useState('')
  const [running, setRunning] = React.useState(false)

  async function send(){
    setOut('')
    setRunning(true)
    // Simulate streaming chunks for demo
    const chunks = [
      'Analyzing recent runs...\n',
      'Found 12 failed validations.\n',
      'Top issue: missing tests in module3.\n',
      'Generating suggested fixes...\n',
      'Done.'
    ]
    for (const c of chunks){
      await new Promise(r=>setTimeout(r, 450))
      setOut(prev=> prev + c)
    }
    setRunning(false)
  }

  return (
    <div style={{background:'#0b0f14', color:'#e6edf3', minHeight:'100vh', padding:20}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Streaming</h2>
        <div style={{fontSize:13, color:'#9fb0c8'}}>{running ? 'Streaming...' : 'Idle'}</div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'1fr 360px', gap:12, marginTop:12}}>
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Live Stream</h4>
            <div style={{minHeight:320, maxHeight:520, overflow:'auto', whiteSpace:'pre-wrap', color:'#dbeaf6', padding:8, background:'#07232b', borderRadius:6}}>{out || 'No stream yet. Send a prompt to begin.'}</div>
            <div style={{display:'flex', gap:8, marginTop:8}}>
              <textarea value={prompt} onChange={e=>setPrompt(e.target.value)} rows={3} style={{flex:1}} />
              <div style={{display:'flex', flexDirection:'column', gap:8}}>
                <button onClick={send} className="ui-button">Send</button>
                <button onClick={()=>{ setOut(''); setRunning(false) }} className="ui-button--secondary">Clear</button>
              </div>
            </div>
          </div>
        </div>

        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <h4 style={{marginTop:0}}>Stream Health</h4>
            <div style={{display:'grid', gap:8}}>
              <div style={{display:'flex', justifyContent:'space-between'}}><div style={{color:'#9fb0c8'}}>Uptime</div><div>99.98%</div></div>
              <div style={{display:'flex', justifyContent:'space-between'}}><div style={{color:'#9fb0c8'}}>Avg latency</div><div>210ms</div></div>
              <div style={{display:'flex', justifyContent:'space-between'}}><div style={{color:'#9fb0c8'}}>Active streams</div><div>3</div></div>
            </div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Recent Stream Events</h4>
            <div style={{display:'flex', flexDirection:'column', gap:8}}>
              <div style={{padding:8, background:'#07232b', borderRadius:6}}>Stream started for run-1234</div>
              <div style={{padding:8, background:'#07232b', borderRadius:6}}>Chunk dropped — retry succeeded</div>
              <div style={{padding:8, background:'#07232b', borderRadius:6}}>Stream ended: 5 chunks</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
