import create from 'zustand'

type ProviderStore = {
  health: Record<string, any>
  setHealth: (h: Record<string, any>) => void
}

export const useProviderStore = create<ProviderStore>((set) => ({
  health: {},
  setHealth: (h) => set(() => ({ health: h })),
}))

export default useProviderStore
