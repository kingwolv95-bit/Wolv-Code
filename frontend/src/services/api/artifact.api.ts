import apiFetch from './index'

export async function generateArtifact(workspace_id: string, kind = 'export') {
  return apiFetch(`/artifacts/generate?workspace_id=${encodeURIComponent(workspace_id)}&kind=${encodeURIComponent(kind)}`, {
    method: 'POST',
  })
}

export async function listArtifacts() {
  return apiFetch('/artifacts')
}
