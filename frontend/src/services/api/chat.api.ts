import apiFetch, { ApiError } from './index'
import { z } from 'zod'

export const ChatMessage = z.object({ role: z.string(), content: z.string() })
export const ChatRequest = z.object({ messages: z.array(ChatMessage), model: z.string().optional() })

export async function chat(messages: {role:string,content:string}[], model?: string, signal?: AbortSignal) {
  try {
    const res = await apiFetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages, model }),
      signal,
    } as RequestInit)
    return res
  } catch (e) {
    if (e instanceof ApiError) throw e
    throw e
  }
}

export async function streamChat(
  messages: { role: string; content: string }[],
  model: string | undefined,
  onChunk: (chunk: string) => void,
  signal?: AbortSignal
) {
  const base = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000'
  const url = `${base}/chat/stream`
  const resp = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages, model }),
    signal,
  })
  if (!resp.body) return
  const reader = resp.body.getReader()
  const decoder = new TextDecoder()
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    const text = decoder.decode(value)
    // server emits SSE-style "data: ...\n\n" chunks; strip prefix if present
    const cleaned = text.replace(/^data:\s*/gm, '')
    onChunk(cleaned)
  }
}
