import React from 'react'

export default function Drawer({open, onClose, children, width=480}:{open:boolean,onClose?:()=>void,children?:React.ReactNode,width?:number}){
  return (
    <div aria-hidden={!open} style={{position:'fixed',inset:0,zIndex:1000,pointerEvents: open ? 'auto' : 'none'}}>
      <div onClick={onClose} style={{position:'absolute',inset:0,background:'rgba(0,0,0,0.4)',opacity: open ? 1 : 0,transition:'opacity .2s'}} />
      <div style={{position:'absolute',top:0,right:0,height:'100%',width,background:'var(--card-bg)',boxShadow:'var(--shadow-dialog)',transform: open ? 'translateX(0)' : `translateX(${width}px)`,transition:'transform .24s'}}>
        {children}
      </div>
    </div>
  )
}
