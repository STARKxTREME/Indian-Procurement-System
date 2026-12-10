import { useState } from 'react'
import { NavLink, useNavigate, useMatch } from 'react-router-dom'
import { Plus, MessageSquare, LogOut, Sparkles, Trash2, Sun, Moon, Check, X } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useHistory } from '../context/HistoryContext'
import { useTheme } from '../context/ThemeContext'
import { useToast } from '../context/ToastContext'
import logo from '../assets/logo.png'

function timeAgo(iso) {
  const days = Math.floor((Date.now() - new Date(iso).getTime()) / 86400000)
  if (days <= 0) return 'Today'
  if (days === 1) return 'Yesterday'
  if (days < 7) return `${days}d ago`
  return new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
}

export default function Sidebar() {
  const { user, logout } = useAuth()
  const { list, deleteConversation } = useHistory()
  const { theme, toggleTheme } = useTheme()
  const { showToast } = useToast()
  const navigate = useNavigate()
  const match = useMatch('/app/c/:conversationId')
  const conversationId = match?.params?.conversationId
  const [confirmingId, setConfirmingId] = useState(null)

  const sorted = [...list].sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt))

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const askDelete = (e, id) => {
    e.preventDefault()
    e.stopPropagation()
    setConfirmingId(id)
  }

  const cancelDelete = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setConfirmingId(null)
  }

  const confirmDelete = async (e, id) => {
    e.preventDefault()
    e.stopPropagation()
    setConfirmingId(null)
    try {
      await deleteConversation(id)
      showToast('Conversation deleted', 'success')
      if (conversationId === id) navigate('/app')
    } catch (err) {
      showToast(err.message || 'Could not delete conversation', 'error')
    }
  }

  return (
    <aside
      className="w-72 shrink-0 h-screen sticky top-0 flex flex-col border-r"
      style={{ background: 'var(--panel)', borderColor: 'var(--line)' }}
    >
      <div className="px-5 pt-6 pb-5 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div
            className="w-8 h-8 flex items-center justify-center rounded-lg"
          >
           <img src={logo} alt="logo" className="h-7 w-9 rounded-full" />
          </div>
          <span className="font-display font-semibold text-[16px] tracking-tight" style={{ color: 'var(--ink)' }}>
            IPS
          </span>
        </div>
        <button
          onClick={toggleTheme}
          title={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
          className="p-1.5 rounded-lg hover:bg-black/5 transition-colors"
          style={{ color: 'var(--ink-soft)' }}
        >
          {theme === 'light' ? <Moon size={15} /> : <Sun size={15} />}
        </button>
      </div>

      <div className="px-3">
        <NavLink
          to="/app"
          end
          className="flex items-center justify-center gap-2 text-[13.5px] font-medium px-3 py-2.5 rounded-xl transition-colors"
          style={{ background: 'var(--accent)', color: '#0b0d12' }}
        >
          <Plus size={16} strokeWidth={2.5} /> New search
        </NavLink>
      </div>

      <div className="mt-7 px-5 flex items-center gap-1.5 text-[10.5px] font-medium uppercase tracking-wider" style={{ color: 'var(--ink-faint)' }}>
        Conversations
      </div>

      <nav className="flex-1 overflow-y-auto mt-2 px-2.5 pb-4 space-y-0.5">
        {sorted.map((h) => (
          <NavLink
            key={h._id}
            to={`/app/c/${h._id}`}
            className="group flex items-start gap-2.5 px-3 py-2.5 rounded-xl text-[13px] leading-snug transition-colors"
            style={({ isActive }) => ({
              background: isActive ? 'var(--panel-raised)' : 'transparent',
              color: isActive ? 'var(--ink)' : 'var(--ink-soft)',
            })}
          >
            <MessageSquare size={14} className="mt-0.5 shrink-0 opacity-60" />
            <span className="flex-1 min-w-0">
              <span className="block truncate">{h.title}</span>
              <span className="text-[11px]" style={{ color: 'var(--ink-faint)' }}>{timeAgo(h.updatedAt)}</span>
            </span>
            {confirmingId === h._id ? (
              <span className="flex items-center gap-1 shrink-0 mt-0.5">
                <button
                  onClick={(e) => confirmDelete(e, h._id)}
                  title="Confirm delete"
                  className="p-1 rounded-md transition-colors"
                  style={{ background: '#c0522f', color: '#fff' }}
                >
                  <Check size={12} />
                </button>
                <button
                  onClick={cancelDelete}
                  title="Cancel"
                  className="p-1 rounded-md hover:bg-black/5 transition-colors"
                  style={{ color: 'var(--ink-faint)' }}
                >
                  <X size={12} />
                </button>
              </span>
            ) : (
              <button
                onClick={(e) => askDelete(e, h._id)}
                title="Delete conversation"
                className="opacity-0 group-hover:opacity-100 shrink-0 p-1 rounded-md hover:bg-black/5 transition-opacity mt-0.5"
                style={{ color: 'var(--ink-faint)' }}
              >
                <Trash2 size={13} />
              </button>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="border-t px-3 py-3" style={{ borderColor: 'var(--line)' }}>
        <div className="flex items-center gap-2.5 px-2">
          <div
            className="w-8 h-8 rounded-full flex items-center justify-center text-[12.5px] font-semibold shrink-0"
            style={{ background: 'var(--accent-soft)', color: 'var(--accent)' }}
          >
            {(user?.name || 'U').charAt(0).toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-[13px] truncate font-medium" style={{ color: 'var(--ink)' }}>{user?.name || 'Guest'}</p>
            <p className="text-[11px] truncate" style={{ color: 'var(--ink-faint)' }}>{user?.email || ''}</p>
          </div>
          <button
            onClick={handleLogout}
            title="Log out"
            className="p-1.5 rounded-lg hover:bg-white/5 shrink-0 transition-colors"
            style={{ color: 'var(--ink-soft)' }}
          >
            <LogOut size={15} />
          </button>
        </div>
      </div>
    </aside>
  )
}