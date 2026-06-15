import create from 'zustand'

type WorkspaceStore = {
  currentWorkspaceId?: string
  setCurrent: (id?: string) => void
}

export const useWorkspaceStore = create<WorkspaceStore>((set) => ({
  currentWorkspaceId: undefined,
  setCurrent: (id) => set(() => ({ currentWorkspaceId: id })),
}))

export default useWorkspaceStore
