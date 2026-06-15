import create from 'zustand'

type WorkflowStore = {
  runs: Record<string, any>
  setRun: (id: string, data: any) => void
}

export const useWorkflowStore = create<WorkflowStore>((set) => ({
  runs: {},
  setRun: (id, data) => set((s) => ({ runs: { ...s.runs, [id]: data } })),
}))

export default useWorkflowStore
