import create from 'zustand'
import WorkflowSSEClient from '../services/ws/workflow.ws'

type WorkflowState = {
  runs: Record<string, any>
  setRun: (id: string, data: any) => void
  connectRun: (run_id: string, payload?: any) => void
  disconnectRun: () => void
}

let _client: WorkflowSSEClient | null = null

export const useWorkflowStore = create<WorkflowState>((set) => ({
  runs: {},
  setRun: (id, data) => set((s) => ({ runs: { ...s.runs, [id]: data } })),
  connectRun: (run_id: string, payload?: any) => {
    if (_client) {
      _client.stop()
      _client = null
    }
    _client = new WorkflowSSEClient()
    _client.setOnMessage((ev) => {
      const id = ev.run_id || run_id
      if (!id) return
      set((s) => ({ runs: { ...s.runs, [id]: { ...(s.runs[id] || {}), ...ev } } }))
    })
    _client.setOnError((err) => {
      console.error('Workflow SSE error', err)
    })
    _client.start(payload || { run_id })
  },
  disconnectRun: () => {
    if (_client) {
      _client.stop()
      _client = null
    }
  },
}))

export default useWorkflowStore
