import React from 'react'

type ToastItem = {id:string, message: string}

const containerStyle: React.CSSProperties = {position:'fixed', right:20, top:20, display:'flex', flexDirection:'column', gap:8, zIndex:2000}

export function ToastContainer({items}:{items:ToastItem[]}){
  return (
    <div style={containerStyle}>
      {items.map(t=> (
        <div key={t.id} className="card" style={{minWidth:220}}>{t.message}</div>
      ))}
    </div>
  )
}

export function useToast(){
  const [items,setItems] = React.useState<ToastItem[]>([])
  function push(message:string){
    const id = String(Date.now())
    setItems(s=>[...s,{id,message}])
    setTimeout(()=> setItems(s=>s.filter(x=>x.id!==id)), 5000)
  }
  return {items,push}
}
