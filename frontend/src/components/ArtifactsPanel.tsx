"use client"

import React from 'react'
import { generateArtifact, listArtifacts } from '../services/api/artifact.api'
import { listWorkspaces } from '../services/api/workspace.api'

export default function ArtifactsPanel() {
  const [items, setItems] = React.useState<any[]>([])
  const [loading, setLoading] = React.useState(false)
  const [workspaceId, setWorkspaceId] = React.useState('demo-workspace')
  const [availableWorkspaces, setAvailableWorkspaces] = React.useState<string[]>([])

  async function refresh() {
    try {
      const res = await listArtifacts()
      setItems(res?.artifacts || [])
    } catch {
      setItems([])
    }
  }

  React.useEffect(() => { void refresh() }, [])

  React.useEffect(() => {
    let mounted = true
    async function loadWorkspaces() {
      try {
        const res = await listWorkspaces()
        const ws = res?.workspaces || []
        const ids = ws.map((w: any) => w.id)
        if (!mounted) return
        setAvailableWorkspaces(ids)
        if (ids.length > 0 && workspaceId === 'demo-workspace') {
          setWorkspaceId(ids[0])
        }
      } catch (e) {
        // ignore
      }
    }
    void loadWorkspaces()
    return () => { mounted = false }
  }, [])

  async function createArtifact() {
    setLoading(true)
    try {
      await generateArtifact(workspaceId)
      await refresh()
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
        <div>
          <h3 style={{ margin: '0 0 4px 0', fontSize: 18, fontWeight: 600 }}>Artifacts</h3>
          <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: 13 }}>Generate and list real ZIP exports from approved workspaces.</p>
        </div>
        <button onClick={createArtifact} className="ui-button" disabled={loading}>{loading ? 'Generating…' : 'Generate Artifact'}</button>
      </div>
      <input value={workspaceId} onChange={(e) => setWorkspaceId(e.target.value)} style={{ marginTop: 12, width: '100%', padding: 8, borderRadius: 6, border: '1px solid rgba(255,255,255,0.08)', background: '#07111a', color: '#fff' }} placeholder="workspace_id" />
      <div style={{ marginTop: 12, display: 'flex', flexDirection: 'column', gap: 8 }}>
        {items.length === 0 && <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>No artifacts generated yet.</div>}
        {availableWorkspaces.length === 0 && <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>No workspaces available — create or import a workspace first.</div>}
        {items.map((item) => (
          <div key={item.artifact_id} style={{ padding: 10, borderRadius: 8, background: 'rgba(123,58,237,0.06)', border: '1px solid rgba(123,58,237,0.15)' }}>
            <div style={{ fontWeight: 600 }}>{item.name || item.artifact_id}</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{item.kind} • {item.status} • {item.size_bytes} bytes</div>
            <div style={{ fontSize: 11, color: 'var(--text-secondary)', wordBreak: 'break-all' }}>{item.archive_path}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
