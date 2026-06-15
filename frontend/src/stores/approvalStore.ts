import create from 'zustand'

type ApprovalStore = {
  queue: string[]
  setQueue: (q: string[]) => void
}

export const useApprovalStore = create<ApprovalStore>((set) => ({
  queue: [],
  setQueue: (q) => set(() => ({ queue: q })),
}))

export default useApprovalStore
