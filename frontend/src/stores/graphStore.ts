import create from 'zustand'

type GraphStore = {
  files: string[]
  setFiles: (f: string[]) => void
}

export const useGraphStore = create<GraphStore>((set) => ({
  files: [],
  setFiles: (f) => set(() => ({ files: f })),
}))

export default useGraphStore
