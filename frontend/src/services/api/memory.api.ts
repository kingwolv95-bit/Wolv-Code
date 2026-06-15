import apiFetch from './index'

export async function addMemory(kind: string, data: any) {
  return apiFetch('/memory/add', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind, data }) })
}

export async function queryMemory(kind?: string, q?: string, limit = 20) {
  const qs = `?kind=${encodeURIComponent(kind || '')}&q=${encodeURIComponent(q || '')}&limit=${limit}`
  return apiFetch(`/memory/query${qs}`)
}

export async function memorySummary(kind?: string, limit = 20) {
  const qs = `?kind=${encodeURIComponent(kind || '')}&limit=${limit}`
  return apiFetch(`/memory/summary${qs}`)
}
