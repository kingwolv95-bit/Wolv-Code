import { z } from 'zod'

export const WorkspacesSchema = z.object({ workspaces: z.array(z.object({ id: z.string(), meta: z.any() })) })
export const WorkflowStatusSchema = z.object({ run_id: z.string(), status: z.string() }).partial()
