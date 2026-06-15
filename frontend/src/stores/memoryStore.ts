import create from 'zustand'

type MemoryStore = {
  summaries: any[]
  setSummaries: (s: any[]) => void
}

export const useMemoryStore = create<MemoryStore>((set) => ({
  summaries: [],
  setSummaries: (s) => set(() => ({ summaries: s })),
}))

export default useMemoryStore
