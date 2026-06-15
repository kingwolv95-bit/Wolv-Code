import apiFetch from './index'

export async function metricsAgents() {
  return apiFetch('/metrics/agents')
}

export async function observabilityLogs(limit = 100) {
  return apiFetch(`/observability/logs?limit=${limit}`)
}

export async function observabilityMetrics(limit = 1000) {
  return apiFetch(`/observability/metrics?limit=${limit}`)
}
