import React from 'react'

export default function Modal({open, onClose, children}:{open:boolean, onClose?:()=>void, children?:React.ReactNode}){
  if(!open) return null
  return (
    <div style={{position:'fixed',inset:0,display:'flex',alignItems:'center',justifyContent:'center',zIndex:1000}}>
      <div onClick={onClose} style={{position:'absolute',inset:0,background:'rgba(0,0,0,0.5)'}} />
      <div style={{background:'var(--card-bg)',borderRadius:'var(--radius-dialog)',padding:24,boxShadow:'var(--shadow-dialog)',zIndex:1001,maxWidth:900,width:'100%'}}>
        {children}
      </div>
    </div>
  )
}
