import '../styles/globals.css'
import AppShell from '../components/layout/AppShell'
import React from 'react'
import { QueryClientProvider } from '@tanstack/react-query'
import { queryClient } from '../lib/queryClient'

export const metadata = {
  title: 'AI Software Factory',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <QueryClientProvider client={queryClient}>
          <div id="app-root">
            <AppShell>
              {children}
            </AppShell>
          </div>
        </QueryClientProvider>
      </body>
    </html>
  )
}
