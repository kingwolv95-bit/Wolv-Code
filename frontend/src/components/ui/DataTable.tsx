import React from 'react'

type Column<T> = { key: string; title: string; render?: (row:T)=>React.ReactNode }

export default function DataTable<T>({columns, data}:{columns:Column<T>[], data:T[]}){
  return (
    <div className="card" style={{overflowX:'auto'}}>
      <table style={{width:'100%', borderCollapse:'collapse'}}>
        <thead>
          <tr>
            {columns.map(c=> <th key={c.key} style={{textAlign:'left', padding:12, color:'var(--text-secondary)'}}>{c.title}</th>)}
          </tr>
        </thead>
        <tbody>
          {data.length === 0 && <tr><td colSpan={columns.length} style={{padding:20}}><div className="muted">No data</div></td></tr>}
          {data.map((row, i)=> (
            <tr key={i} style={{borderTop:'1px solid rgba(255,255,255,0.03)'}}>
              {columns.map(c=> <td key={c.key} style={{padding:12}}>{c.render ? c.render(row) : (row as any)[c.key]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
import React from 'react'

export default function DataTable({columns,data}:{columns:{key:string,label:string}[], data:any[]}){
  return (
    <div className="card" style={{overflow:'auto'}}>
      <table style={{width:'100%',borderCollapse:'collapse'}}>
        <thead>
          <tr>
            {columns.map(c=> <th key={c.key} style={{textAlign:'left',padding:12,color:'var(--text-secondary)'}}>{c.label}</th>)}
          </tr>
        </thead>
        <tbody>
          {data.map((row,ri)=> (
            <tr key={ri} style={{borderTop:'1px solid rgba(255,255,255,0.03)'}}>
              {columns.map(c=> <td key={c.key} style={{padding:12}}>{row[c.key]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
