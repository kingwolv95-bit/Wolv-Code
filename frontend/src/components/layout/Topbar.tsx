import React from 'react'
import Input from '../ui/Input'

export default function Topbar(){
  return (
    <div className="app-shell__topbar">
      <div style={{display:'flex', alignItems:'center', gap:16, width:'100%'}}>
        <div style={{display:'flex', alignItems:'center', gap:12}}>
          <div className="muted small">Overview</div>
        </div>

        <div style={{flex:1, display:'flex', justifyContent:'center'}}>
          <Input placeholder="Search projects, workflows, files..." style={{width:'100%', maxWidth:720}} />
        </div>

        <div style={{display:'flex', gap:12, alignItems:'center'}}>
          <button className="ui-button--ghost" aria-label="notifications">🔔</button>
          <div className="muted small">Backend: /api</div>
          <div className="avatar" title="Active model">AI</div>
        </div>
      </div>
    </div>
  )
}
