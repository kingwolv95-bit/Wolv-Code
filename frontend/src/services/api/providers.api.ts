import apiFetch from './index'

export async function providersStatus() {
  return apiFetch('/providers/status')
}

export async function ollamaStatus() {
  return apiFetch('/ollama/status')
}

export async function modelsGet() {
  return apiFetch('/models')
}

export async function modelsSet(config: any) {
  return apiFetch('/models', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(config) })
}

export async function modelSwitch(role: string, model: string) {
  return apiFetch('/models/switch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ role, model }) })
}
