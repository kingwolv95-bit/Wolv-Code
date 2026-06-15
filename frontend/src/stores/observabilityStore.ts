import create from 'zustand'

type ObservabilityStore = {
  metrics: any
  setMetrics: (m: any) => void
}

export const useObservabilityStore = create<ObservabilityStore>((set) => ({
  metrics: null,
  setMetrics: (m) => set(() => ({ metrics: m })),
}))

export default useObservabilityStore
