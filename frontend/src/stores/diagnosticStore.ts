import create from 'zustand'

type DiagnosticStore = {
  diagnostics: any
  setDiagnostics: (d: any) => void
}

export const useDiagnosticStore = create<DiagnosticStore>((set) => ({
  diagnostics: null,
  setDiagnostics: (d) => set(() => ({ diagnostics: d })),
}))

export default useDiagnosticStore
