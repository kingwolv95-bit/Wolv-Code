import SSEManager from '../sse/SSEManager'

type WorkflowEvent = {
  run_id?: string
  status?: string
  current_state?: string
  history?: any[]
  model_used?: string
  tools_used?: string[]
  context_size?: number
  files_accessed?: string[]
  errors?: any[]
  [k: string]: any
}

type MessageHandler = (ev: WorkflowEvent) => void

export class WorkflowSSEClient {
  private topic = '/workflow/stream_run'
  private subscriptionId?: string
  private onMessage: MessageHandler = () => {}
  private onError?: (err: any) => void

  setOnMessage(fn: MessageHandler) {
    this.onMessage = fn
  }

  setOnError(fn: (err: any) => void) {
    this.onError = fn
  }

  start(payload?: any) {
    const run_id = payload?.run_id || payload?.runId || ''
    if (!run_id) return
    this.subscriptionId = SSEManager.subscribe(this.topic, { run_id: String(run_id) }, (d) => {
      try { this.onMessage(d as WorkflowEvent) } catch (e) { console.error(e) }
    })
  }

  stop(payload?: any) {
    const run_id = payload?.run_id || payload?.runId || ''
    if (!run_id || !this.subscriptionId) return
    SSEManager.unsubscribe(this.topic, { run_id: String(run_id) }, this.subscriptionId)
    this.subscriptionId = undefined
  }
}

export default WorkflowSSEClient
