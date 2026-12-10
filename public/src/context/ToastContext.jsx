import { createContext, useCallback, useContext, useState } from 'react'
import { CheckCircle2, XCircle, Info, X } from 'lucide-react'

const ToastContext = createContext(null)

let idCounter = 0

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([])

  const dismiss = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id))
  }, [])

  const showToast = useCallback((message, type = 'info', duration = 3200) => {
    const id = ++idCounter
    setToasts((prev) => [...prev, { id, message, type }])
    if (duration > 0) {
      setTimeout(() => dismiss(id), duration)
    }
    return id
  }, [dismiss])

  return (
    <ToastContext.Provider value={{ showToast, dismiss }}>
      {children}
      <ToastStack toasts={toasts} onDismiss={dismiss} />
    </ToastContext.Provider>
  )
}

export function useToast() {
  return useContext(ToastContext)
}

const ICONS = {
  success: CheckCircle2,
  error: XCircle,
  info: Info,
}

const COLORS = {
  success: 'var(--accent-2)',
  error: '#c0522f',
  info: 'var(--accent)',
}

function ToastStack({ toasts, onDismiss }) {
  if (toasts.length === 0) return null

  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2 w-full max-w-xs">
      {toasts.map((t) => {
        const Icon = ICONS[t.type] || Info
        return (
          <div
            key={t.id}
            className="flex items-start gap-2.5 rounded-xl border px-3.5 py-3 shadow-lg animate-toast-in"
            style={{ background: 'var(--panel)', borderColor: 'var(--line)', boxShadow: '0 10px 30px -10px rgba(0,0,0,0.3)' }}
          >
            <Icon size={16} className="shrink-0 mt-0.5" color={COLORS[t.type] || COLORS.info} />
            <p className="flex-1 text-[13px] leading-snug" style={{ color: 'var(--ink)' }}>{t.message}</p>
            <button
              onClick={() => onDismiss(t.id)}
              className="shrink-0 opacity-50 hover:opacity-100 transition-opacity"
              style={{ color: 'var(--ink-soft)' }}
            >
              <X size={14} />
            </button>
          </div>
        )
      })}
    </div>
  )
}
