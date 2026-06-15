import { z } from 'zod'

export const WorkflowEventSchema = z.object({
  run_id: z.string().optional(),
  status: z.string().optional(),
  current_state: z.string().optional(),
  history: z.array(z.any()).optional(),
  model_used: z.any().optional(),
  tools_used: z.array(z.string()).optional(),
  context_size: z.number().optional(),
  files_accessed: z.array(z.string()).optional(),
  errors: z.array(z.any()).optional(),
})

export type WorkflowEvent = z.infer<typeof WorkflowEventSchema>

export const WorkflowRecordSchema = z.object({
  run_id: z.string(),
  task: z.any(),
  workspace_id: z.string().nullable().optional(),
  status: z.string(),
  current_state: z.string().optional(),
  history: z.array(z.any()).optional(),
})
export type WorkflowRecord = z.infer<typeof WorkflowRecordSchema>

export const ChatRequestSchema = z.object({ messages: z.array(z.object({ role: z.string(), content: z.string() })), model: z.string().optional() })
export type ChatRequest = z.infer<typeof ChatRequestSchema>

export const GraphFilesSchema = z.object({ files: z.array(z.object({ path: z.string() })) })
export type GraphFiles = z.infer<typeof GraphFilesSchema>

export const ModelsSchema = z.object({ env: z.record(z.string()), override: z.record(z.any()).optional() })
export type Models = z.infer<typeof ModelsSchema>

export const DiagnosticsSchema = z.any()
export type Diagnostics = unknown

export default {} as any
