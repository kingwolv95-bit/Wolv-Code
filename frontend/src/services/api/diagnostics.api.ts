import apiFetch from './index'

export async function diagnosticsUnified(path?: string) {
  const qs = path ? `?path=${encodeURIComponent(path)}` : ''
  return apiFetch(`/diagnostics/unified${qs}`)
}

export async function systemDiagnostics() {
  return apiFetch('/diagnostics')
}

export async function observabilityLogs(limit = 100) {
  return apiFetch(`/observability/logs?limit=${limit}`)
}

export async function observabilityMetrics(limit = 1000) {
  return apiFetch(`/observability/metrics?limit=${limit}`)
}
