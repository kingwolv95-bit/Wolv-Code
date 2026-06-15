import create from 'zustand'

type RepositoryStore = {
  indexed: boolean
  setIndexed: (v: boolean) => void
}

export const useRepositoryStore = create<RepositoryStore>((set) => ({
  indexed: false,
  setIndexed: (v) => set(() => ({ indexed: v })),
}))

export default useRepositoryStore
