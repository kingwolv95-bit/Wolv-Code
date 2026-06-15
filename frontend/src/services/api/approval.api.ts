import apiFetch, { ApiError } from './index'

export async function requestChanges(run_id: string, reason = 'changes requested', actor = 'reviewer') {
  try {
    return await apiFetch('/approval/request-changes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ run_id, reason, actor }),
    })
  } catch (e) {
    if (e instanceof ApiError) throw e
    throw e
  }
}

export async function approve(run_id: string, actor = 'system') {
  return apiFetch('/approval/approve', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ run_id, actor }),
  })
}

export async function reject(run_id: string, reason = 'rejected', actor = 'system') {
  return apiFetch('/approval/reject', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ run_id, reason, actor }),
  })
}

export async function approvalPreview(run_id: string) {
  return apiFetch(`/approval/preview?run_id=${encodeURIComponent(run_id)}`)
}

export async function approvalStatus(run_id: string) {
  return apiFetch(`/approval/status?run_id=${encodeURIComponent(run_id)}`)
}
