import React from 'react'

export default function AppCard({children, className = ''}: {children: React.ReactNode, className?: string}){
  return (
    <div className={`card ${className}`}>
      {children}
    </div>
  )
}
