import apiFetch, { ApiError } from './index'
import WorkflowSSEClient from '../ws/workflow.ws'
import { z } from 'zod'

export const WorkflowStatusSchema = z.object({
  run_id: z.string(),
  status: z.string(),
})

export type WorkflowEvent = {
  run_id?: string
  status?: string
  current_state?: string
  history?: any[]
  model_used?: string[] | string
  tools_used?: string[]
  context_size?: number
  files_accessed?: string[]
  errors?: any[]
  [k: string]: any
}

export async function runWorkflow(task: any, workspace_id?: string, signal?: AbortSignal) {
  try {
    const res = await apiFetch('/workflow/state_run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task, workspace_id }),
      signal,
    } as RequestInit)
    return res
  } catch (e) {
    if (e instanceof ApiError) throw e
    throw new Error(String(e))
  }
}

export async function getWorkflowStatus(run_id: string) {
  return apiFetch(`/workflow/status?run_id=${encodeURIComponent(run_id)}`)
}

export function createWorkflowSSEClient(base?: string) {
  return new WorkflowSSEClient()
}
