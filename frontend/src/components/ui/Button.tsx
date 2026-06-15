import React from 'react'

type ButtonProps = {
  children: React.ReactNode
  onClick?: () => void
  disabled?: boolean
  variant?: 'primary' | 'secondary' | 'ghost'
  className?: string
}

export default function Button({ children, onClick, disabled, variant = 'primary', className = '' }: ButtonProps) {
  const cls = `ui-button ${variant === 'secondary' ? 'ui-button--secondary' : ''} ${variant === 'ghost' ? 'ui-button--ghost' : ''} ${className}`
  return (
    <button className={cls} onClick={onClick} disabled={disabled}>
      {children}
    </button>
  )
}
