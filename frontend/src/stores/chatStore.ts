import create from 'zustand'

type ChatMessage = { role: string; content: string }

type ChatStore = {
  messages: ChatMessage[]
  addMessage: (m: ChatMessage) => void
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  addMessage: (m) => set((s) => ({ messages: [...s.messages, m] })),
}))

export default useChatStore
