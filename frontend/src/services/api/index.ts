export * from './client'
export * from './schemas'
const BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000'

export class ApiError extends Error {
  status: number
  body: any
  url?: string
  constructor(status: number, body: any, message?: string) {
    super(message || `API Error: ${status}`)
    this.status = status
    this.body = body
  }
}

export async function apiFetch(path: string, opts: RequestInit = {}) {
  const url = `${BASE}${path.startsWith('/') ? '' : '/'}${path}`
  const res = await fetch(url, { ...opts })
  const text = await res.text()
  let parsed: any = text
  try {
    parsed = JSON.parse(text)
  } catch {
    // keep raw text
  }
  if (!res.ok) {
    const err = new ApiError(res.status, parsed, `API Error ${res.status} for ${url}`)
    err.url = url
    throw err
  }
  return parsed
}

export default apiFetch
