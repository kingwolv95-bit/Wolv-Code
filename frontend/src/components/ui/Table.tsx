import React from 'react'

export default function Table({columns, data}:{columns:string[], data:any[]}){
  return (
    <div className="card" style={{overflow:'auto'}}>
      <table style={{width:'100%',borderCollapse:'collapse'}}>
        <thead>
          <tr>
            {columns.map(c=> <th key={c} style={{textAlign:'left',padding:12,color:'var(--text-secondary)'}}>{c}</th>)}
          </tr>
        </thead>
        <tbody>
          {data.map((row,ri)=> (
            <tr key={ri} style={{borderTop:'1px solid rgba(255,255,255,0.02)'}}>
              {columns.map((c,ci)=> <td key={ci} style={{padding:12}}>{row[c]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
