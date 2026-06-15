import apiFetch, { ApiError } from './index'

export async function createWorkspace(path: string) {
  try {
    return await apiFetch('/workspace/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path }),
    })
  } catch (e) {
    if (e instanceof ApiError) throw e
    throw e
  }
}

export async function listWorkspaces() {
  return apiFetch('/workspaces')
}

export async function snapshotWorkspace(workspace_id: string) {
  return apiFetch('/workspace/snapshot', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ workspace_id }),
  })
}

export async function applyWorkspace(workspace_id: string, force = false) {
  return apiFetch('/workspace/apply', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ workspace_id, force }),
  })
}

export async function listSnapshots(workspace_id: string) {
  return apiFetch(`/workspace/snapshots?workspace_id=${encodeURIComponent(workspace_id)}`)
}
