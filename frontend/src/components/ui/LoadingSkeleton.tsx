import React from 'react'

export default function LoadingSkeleton({width='100%', height=16}:{width?:string|number, height?:string|number}){
  return (
    <div style={{width, height, background:'linear-gradient(90deg, rgba(255,255,255,0.03), rgba(255,255,255,0.06), rgba(255,255,255,0.03))', borderRadius:8}} />
  )
}
