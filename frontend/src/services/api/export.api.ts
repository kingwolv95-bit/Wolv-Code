import apiFetch from './index'

export async function generateDocs() {
  return apiFetch('/export/generate_docs', { method: 'POST' })
}

export async function snapshotExport(workspace_id: string, snapshot_name: string) {
  return apiFetch('/export/snapshot', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ workspace_id, snapshot_name }) })
}

export async function versionExport(run_id: string) {
  return apiFetch('/export/version', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ run_id }) })
}
