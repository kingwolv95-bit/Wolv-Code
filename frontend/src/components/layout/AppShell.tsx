import React from 'react'
import Topbar from './Topbar'
import Sidebar from './Sidebar'
export default function AppShell({ children }: { children: React.ReactNode }) {
  return (
          <div className="app-shell">
            <Topbar />
            <div className="app-shell__body">
              <Sidebar />
              <div className="app-shell__main">
                {children}
              </div>
            </div>
          </div>
  )
}

