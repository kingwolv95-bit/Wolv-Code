import React from 'react'

export default function Avatar({name}:{name?:string}){
  const label = (name || 'AI').split(' ').map(s=>s[0]).slice(0,2).join('').toUpperCase()
  return (<div className="avatar" title={name}>{label}</div>)
}
