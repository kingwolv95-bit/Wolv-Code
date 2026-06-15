import { z } from 'zod'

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

export async function apiFetch<T = any>(path: string, opts: RequestInit = {}, schema?: z.ZodType<any>): Promise<T> {
  const url = `${BASE}${path.startsWith('/') ? '' : '/'}${path}`
  const res = await fetch(url, { ...opts })
  const text = await res.text()
  let parsed: any = text
  try { parsed = JSON.parse(text) } catch {}
  if (!res.ok) {
    const err = new ApiError(res.status, parsed, `API Error ${res.status} for ${url}`)
    err.url = url
    throw err
  }
  if (schema) {
    const parsedOk = schema.safeParse(parsed)
    if (!parsedOk.success) throw new ApiError(500, { error: 'response schema validation failed', issues: parsedOk.error.issues })
    return parsedOk.data as T
  }
  return parsed as T
}

export function makeTypedFetcher<TReq = any, TRes = any>(schema?: z.ZodTypeAny) {
  return (path: string, opts: RequestInit = {}) => apiFetch<TRes>(path, opts, schema)
}

export default apiFetch
