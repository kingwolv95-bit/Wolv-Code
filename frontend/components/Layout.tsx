import React from 'react'
import Link from 'next/link'

export default function Layout({children}:{children:React.ReactNode}){
  return (
    <div style={{display:'flex'}}>
      <nav style={{width:220, background:'#071018', color:'#9fb4c6', minHeight:'100vh', padding:12}}>
        <h3>AI Factory</h3>
        <ul style={{listStyle:'none', padding:0}}>
          <li><Link href="/">Home</Link></li>
          <li><Link href="/projects">Projects</Link></li>
          <li><Link href="/workspace">Workspace</Link></li>
          <li><Link href="/streaming">Streaming</Link></li>
          <li><Link href="/diagnostics">Diagnostics</Link></li>
          <li><Link href="/models">Models</Link></li>
          <li><Link href="/models">Run Viewer</Link></li>
        </ul>
      </nav>
      <main style={{flex:1}}>{children}</main>
    </div>
  )
}
