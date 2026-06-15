type Callback = (data: any) => void

type Sub = {
  id: string
  cb: Callback
}

export class SSEManager {
  private base: string
  private connections: Map<string, { eventSource?: EventSource | null; subs: Sub[] }>

  constructor(base = (process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000')) {
    this.base = base
    this.connections = new Map()
  }

  subscribe(topic: string, params: Record<string,string>, cb: Callback) {
    const key = this.keyFor(topic, params)
    const entry = this.connections.get(key) || { eventSource: null, subs: [] }
    const id = `${Date.now()}_${Math.random().toString(36).slice(2,8)}`
    entry.subs.push({ id, cb })
    if (!entry.eventSource) {
      const url = `${this.base}${topic.startsWith('/') ? '' : '/'}${topic}`
      // open EventSource with params
      const search = new URLSearchParams(params).toString()
      const es = new EventSource(`${url}?${search}`)
      es.onmessage = (ev) => {
        try { const d = JSON.parse(ev.data); entry.subs.forEach(s=>s.cb(d)) } catch {}
      }
      es.onerror = (e) => {
        // propagate error to subscribers
        entry.subs.forEach(s=>s.cb({ error: 'sse_error' }))
      }
      entry.eventSource = es
    }
    this.connections.set(key, entry)
    return id
  }

  unsubscribe(topic: string, params: Record<string,string>, id: string) {
    const key = this.keyFor(topic, params)
    const entry = this.connections.get(key)
    if (!entry) return
    entry.subs = entry.subs.filter(s=>s.id !== id)
    if (entry.subs.length === 0) {
      if (entry.eventSource) entry.eventSource.close()
      this.connections.delete(key)
    } else {
      this.connections.set(key, entry)
    }
  }

  private keyFor(topic: string, params: Record<string,string>) {
    const p = Object.keys(params).sort().map(k=>`${k}=${params[k]}`).join('&')
    return `${topic}?${p}`
  }
}

export default new SSEManager()
