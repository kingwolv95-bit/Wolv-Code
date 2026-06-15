"use client"
import React from 'react'

export default function Workspace(){
  const files = new Array(18).fill(0).map((_,i)=>({path:`src/module${i}/file${i}.ts`, content:`// sample file ${i}\nexport const v = ${i}`}))
  const [selected, setSelected] = React.useState(files[0])
  const [changes] = React.useState<any[]>(new Array(6).fill(0).map((_,i)=>({file:`src/module${i}/file${i}.ts`, change: i%2===0 ? 'modified' : 'added', summary: ['Refactor','Adjust styles','Add tests','Fix import'][i%4]})))
  const [validation] = React.useState<any>({ok:false, issues:['Missing test coverage in module3','Type mismatch in file7.ts']})
  const [branches] = React.useState(()=>(['main','develop','feature/ui','hotfix/ci']))
  const [tabs, setTabs] = React.useState<string[]>([selected.path])

  return (
    <div style={{minHeight:'100vh', padding:24, background:'#0b0f14', color:'#e6edf3'}}>
      <h2 style={{margin:0}}>Workspace</h2>
      <div style={{display:'grid', gridTemplateColumns:'260px 1fr 360px', gap:12, marginTop:12}}>
        <div>
          <div style={{background:'#05121a', padding:8, borderRadius:8}}>
            <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
              <div style={{fontWeight:700}}>Files</div>
              <div style={{fontSize:12, color:'#9fb0c8'}}>{files.length} files</div>
            </div>
            <div style={{marginTop:8, display:'grid', gap:6}}>
              {files.map(f=> (
                <div key={f.path} onClick={()=>{ setSelected(f); setTabs(t=> [f.path, ...t.filter(x=>x!==f.path)].slice(0,6)) }} style={{padding:8, borderRadius:6, cursor:'pointer', background: selected.path === f.path ? '#07232b' : 'transparent'}}>
                  <div style={{fontSize:13}}>{f.path.split('/').pop()}</div>
                  <div style={{fontSize:11, color:'#9fb0c8'}}>{f.path}</div>
                </div>
              ))}
            </div>
          </div>

          <div style={{background:'#05121a', padding:8, borderRadius:8, marginTop:12}}>
            <div style={{fontWeight:700}}>Branches</div>
            <div style={{display:'flex', gap:6, marginTop:8, flexWrap:'wrap'}}>
              {branches.map(b=> <div key={b} style={{padding:'6px 8px', borderRadius:6, background:'#07232b'}}>{b}</div>)}
            </div>
          </div>
        </div>

        <div>
          <div style={{background:'#05121a', padding:8, borderRadius:8}}>
            <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
              <div style={{display:'flex', gap:8, alignItems:'center'}}>
                {tabs.map(t=> (
                  <div key={t} style={{padding:'6px 10px', borderRadius:6, background: t===tabs[0] ? '#07232b' : 'transparent', cursor:'pointer'}}>{t.split('/').slice(-1)[0]}</div>
                ))}
              </div>
              <div style={{fontSize:12, color:'#9fb0c8'}}>Last saved: just now</div>
            </div>

            <div style={{marginTop:8, minHeight:420}}>
              <pre style={{background:'transparent', color:'#dbeaf6', marginTop:12, whiteSpace:'pre-wrap'}}>{selected.content}</pre>
            </div>
          </div>

          <div style={{display:'flex', gap:8, marginTop:8}}>
            <button className="ui-button--secondary" onClick={()=>alert('Committed changes')}>Commit</button>
            <button className="ui-button--secondary" onClick={()=>alert('Run tests')}>Run Tests</button>
            <button className="ui-button--secondary" onClick={()=>alert('Open in editor')}>Open</button>
          </div>
        </div>

        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <h4 style={{marginTop:0}}>Changes</h4>
            <div style={{display:'grid', gap:8}}>
              {changes.map((c,i)=> (
                <div key={i} style={{padding:8, borderRadius:6, background:'#07232b'}}>
                  <div style={{fontWeight:700}}>{c.file}</div>
                  <div style={{fontSize:12, color:'#9fb0c8'}}>{c.change} — {c.summary}</div>
                </div>
              ))}
            </div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <h4 style={{marginTop:0}}>Validation</h4>
            <div style={{color: validation.ok ? '#8ee08a' : '#f2b8a0', fontWeight:700}}>{validation.ok ? 'All checks passed' : 'Issues found'}</div>
            {validation.issues && validation.issues.length > 0 && (
              <div style={{marginTop:8}}>
                {validation.issues.map((it:any,i:number)=>(
                  <div key={i} style={{fontSize:12, color:'#dbeaf6'}}>- {it}</div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
