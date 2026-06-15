import React from 'react'

type DiffMap = { [path: string]: string }

export default function DiffViewer({diffs}:{diffs: DiffMap}){
  const files = Object.keys(diffs || {})
  const [selected, setSelected] = React.useState<string | null>(files[0] || null)

  React.useEffect(()=>{
    if(!selected && files.length) setSelected(files[0])
  }, [files])

  return (
    <div style={{display:'flex', gap:12}}>
      <div style={{width:260, background:'#071018', padding:8, borderRadius:6}}>
        <h4 style={{color:'#cfe8ff', marginTop:0}}>Files</h4>
        <div style={{maxHeight:420, overflow:'auto'}}>
          {files.map(f=> (
            <div key={f} onClick={()=>setSelected(f)} style={{padding:8, cursor:'pointer', background: selected===f? '#0f2740':'transparent', color:'#e6edf3', borderRadius:4, marginBottom:6}}>
              {f}
            </div>
          ))}
          {!files.length && <div style={{color:'#9fb0c8'}}>No diffs</div>}
        </div>
      </div>
      <div style={{flex:1, background:'#0b1220', padding:12, borderRadius:6}}>
        <h4 style={{color:'#cfe8ff', marginTop:0}}>Diff</h4>
        <pre style={{whiteSpace:'pre-wrap', color:'#dbeaf6', maxHeight:640, overflow:'auto'}}>
          {selected ? diffs[selected] : 'Select a file to view diff'}
        </pre>
      </div>
    </div>
  )
}
