import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
} from 'react'

import { api } from '../api/client'
import { useAuth } from './AuthContext'

const HistoryContext = createContext(null)

export function HistoryProvider({ children }) {
  const { user } = useAuth()

  const [list, setList] = useState([])
  const [conversations, setConversations] = useState({})
  const [loadingList, setLoadingList] = useState(false)

  // ============================================================
  // REFRESH SIDEBAR HISTORY
  // ============================================================

  const refreshList = useCallback(async () => {
    if (!user) {
      setList([])
      return []
    }

    setLoadingList(true)

    try {
      const data = await api.listConversations()

      const nextList = Array.isArray(data?.conversations)
        ? data.conversations
        : []

      setList(nextList)

      return nextList
    } catch (err) {
      console.error('[HistoryContext] refreshList error:', err)
      throw err
    } finally {
      setLoadingList(false)
    }
  }, [user])

  // ============================================================
  // LOAD HISTORY WHEN USER LOGS IN
  // ============================================================

  useEffect(() => {
    if (!user) {
      setList([])
      setConversations({})
      return
    }

    refreshList().catch((err) => {
      console.error(
        '[HistoryContext] Initial history load failed:',
        err
      )
    })
  }, [user, refreshList])

  // ============================================================
  // LOAD ONE CONVERSATION
  // ============================================================

  const loadConversation = useCallback(async (id) => {
    if (!id) return null

    const data = await api.getConversation(id)

    const conversation = data?.conversation

    if (!conversation?._id) {
      throw new Error(
        'Conversation was returned without a valid ID.'
      )
    }

    setConversations((prev) => ({
      ...prev,
      [conversation._id]: conversation,
    }))

    return conversation
  }, [])

  // ============================================================
  // CREATE NEW CONVERSATION
  // ============================================================

  const createConversation = useCallback(
    async (text) => {
      const value = String(text || '').trim()

      if (!value) {
        throw new Error('Message cannot be empty.')
      }

      const data = await api.createConversation(value)

      const conversation = data?.conversation

      if (!conversation?._id) {
        throw new Error(
          'Conversation created, but no conversation ID was returned.'
        )
      }

      // Immediately store full conversation
      setConversations((prev) => ({
        ...prev,
        [conversation._id]: conversation,
      }))

      // Refresh sidebar in the background (do NOT block the UI on it)
      refreshList().catch((err) =>
        console.error('[HistoryContext] History refresh after create failed:', err)
      )

      return conversation._id
    },
    [refreshList]
  )

  // ============================================================
  // SEND MESSAGE
  // ============================================================

  const sendMessage = useCallback(
    async (id, text) => {
      if (!id) {
        throw new Error('Conversation ID is missing.')
      }

      const value = String(text || '').trim()

      if (!value) {
        throw new Error('Message cannot be empty.')
      }

      // Show the user's message immediately
      const tempId = `tmp-${Date.now()}`

      setConversations((prev) => {
        const conv = prev[id]
        if (!conv) return prev
        return {
          ...prev,
          [id]: {
            ...conv,
            messages: [
              ...(conv.messages || []),
              { _id: tempId, role: 'user', text: value },
            ],
          },
        }
      })

      try {
        const data = await api.addMessage(id, value)

        if (data?.conversation?._id) {
          setConversations((prev) => ({
            ...prev,
            [data.conversation._id]: data.conversation,
          }))
        }

        // Sidebar refresh in background
        refreshList().catch((err) =>
          console.error('[HistoryContext] History refresh after message failed:', err)
        )

        return data?.message
      } catch (err) {
        // Roll back the optimistic message (server did not save it)
        setConversations((prev) => {
          const conv = prev[id]
          if (!conv) return prev
          return {
            ...prev,
            [id]: {
              ...conv,
              messages: (conv.messages || []).filter((m) => m._id !== tempId),
            },
          }
        })
        throw err
      }
    },
    [refreshList]
  )

  // ============================================================
  // DELETE CONVERSATION
  // ============================================================

  const deleteConversation = useCallback(async (id) => {
    if (!id) return

    await api.deleteConversation(id)

    setList((prev) =>
      prev.filter((conversation) => conversation._id !== id)
    )

    setConversations((prev) => {
      const next = { ...prev }

      delete next[id]

      return next
    })
  }, [])

  // ============================================================
  // CONTEXT
  // ============================================================

  return (
    <HistoryContext.Provider
      value={{
        list,
        conversations,
        loadingList,
        refreshList,
        loadConversation,
        createConversation,
        sendMessage,
        deleteConversation,
      }}
    >
      {children}
    </HistoryContext.Provider>
  )
}

export function useHistory() {
  const context = useContext(HistoryContext)

  if (!context) {
    throw new Error(
      'useHistory must be used inside HistoryProvider'
    )
  }

  return context
}