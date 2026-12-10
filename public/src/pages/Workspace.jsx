import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  Send,
  FileText,
  User,
  Sparkles,
  ShieldCheck,
  Link2,
  ListChecks,
} from 'lucide-react'
import { useHistory } from '../context/HistoryContext'
import { useToast } from '../context/ToastContext'
import logo from '../assets/logo.png'

const SAMPLE_QUERY =
  'Supply and installation of hot-rolled structural steel sections for a warehouse frame, load-bearing, weather-exposed, IS-compliant grade required.'

const NEW_CHAT_KEY = '__new__'

export default function Workspace() {
  const { conversationId } = useParams()
  const navigate = useNavigate()

  const { conversations, loadConversation, createConversation, sendMessage } =
    useHistory()
  const { showToast } = useToast()

  const [draft, setDraft] = useState('')
  // which chat is currently waiting for the model (null = nothing pending)
  const [pendingFor, setPendingFor] = useState(null)
  // first message of a brand-new chat, shown while the conversation is created
  const [firstMessage, setFirstMessage] = useState(null)
  const [loadingConv, setLoadingConv] = useState(false)

  const bottomRef = useRef(null)

  const pending = pendingFor !== null
  const conversation = conversationId ? conversations[conversationId] : null

  let messages = conversation?.messages || []
  if (!conversationId && firstMessage) {
    messages = [{ _id: 'first-msg', role: 'user', text: firstMessage }]
  }

  const showTyping = pendingFor === (conversationId || NEW_CHAT_KEY)

  useEffect(() => {
    if (conversationId && !conversations[conversationId]) {
      setLoadingConv(true)
      loadConversation(conversationId)
        .catch((err) =>
          showToast(err.message || 'Could not load conversation', 'error')
        )
        .finally(() => setLoadingConv(false))
    }
  }, [conversationId, conversations, loadConversation, showToast])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length, showTyping])

  const handleSend = async (text) => {
    const value = String(typeof text === 'string' ? text : draft).trim()
    if (!value || pending) return

    setPendingFor(conversationId || NEW_CHAT_KEY)
    setDraft('') // clear the box immediately

    try {
      if (!conversationId) {
        setFirstMessage(value) // show user's bubble + typing dots right away
        const id = await createConversation(value)
        navigate(`/app/c/${id}`)
        return
      }

      await sendMessage(conversationId, value)
    } catch (err) {
      console.error('[Workspace] Send error:', err)
      setDraft(value) // give the text back so nothing is lost
      showToast(err?.message || 'Something went wrong', 'error')
    } finally {
      setFirstMessage(null)
      setPendingFor(null)
    }
  }

  const isEmpty = !conversationId && !firstMessage

  return (
    <main
      className="flex-1 min-w-0 flex flex-col h-screen"
      style={{ background: 'var(--bg)' }}
    >
      {isEmpty ? (
        <div className="flex-1 flex flex-col items-center justify-center px-6">
          <div
            className="w-14 h-14 rounded-2xl flex items-center justify-center mb-5"
            style={{
              background: 'var(--panel)',
              border: '1px solid var(--line)',
              boxShadow: '0 12px 35px rgba(0,0,0,0.18)',
            }}
          >
            <img src={logo} alt="IPS" className="h-11 w-11 rounded-full" />
          </div>

          <h1
            className="font-display font-semibold text-[28px] text-center max-w-xl leading-[1.2]"
            style={{ color: 'var(--ink)' }}
          >
            What are you procuring today?
          </h1>

          <p
            className="mt-3 text-[14.5px] text-center max-w-lg leading-relaxed"
            style={{ color: 'var(--ink-soft)' }}
          >
            Describe a product, material, or procurement requirement. IPS
            Assistant will help identify the relevant Indian Standards and
            compliance requirements.
          </p>

          <div className="w-full max-w-2xl mt-8">
            <Composer
              value={draft}
              onChange={setDraft}
              onSend={handleSend}
              autoFocus
              busy={pending}
            />
          </div>

          <button
            onClick={() => handleSend(SAMPLE_QUERY)}
            disabled={pending}
            className="mt-4 text-[13px] inline-flex items-center gap-1.5 hover:opacity-80 transition-opacity disabled:opacity-40"
            style={{ color: 'var(--accent-2)' }}
          >
            <Sparkles size={13} />
            Try a sample specification
          </button>
        </div>
      ) : (
        <>
          <div className="flex-1 overflow-y-auto workspace-scroll">
            <div className="max-w-3xl mx-auto px-6 py-8 space-y-7">
              {loadingConv && !conversation && (
                <p className="text-[13px]" style={{ color: 'var(--ink-faint)' }}>
                  Loading conversation…
                </p>
              )}

              {messages.map((m, i) => (
                <Message key={m._id || `${m.role}-${i}`} m={m} />
              ))}

              {showTyping && <TypingBubble />}

              <div ref={bottomRef} />
            </div>
          </div>

          <div
            className="border-t px-6 py-4"
            style={{ borderColor: 'var(--line)', background: 'var(--bg)' }}
          >
            <div className="max-w-3xl mx-auto">
              <Composer
                value={draft}
                onChange={setDraft}
                onSend={handleSend}
                busy={pending}
              />
            </div>
          </div>
        </>
      )}
    </main>
  )
}

/* =========================================================
   COMPOSER
========================================================= */

function Composer({ value, onChange, onSend, autoFocus, busy }) {
  const ref = useRef(null)

  // auto-grow textarea up to max height
  useEffect(() => {
    const el = ref.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`
  }, [value])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (!busy) onSend()
    }
  }

  return (
    <div
      className="rounded-2xl border flex items-end gap-2 p-2.5"
      style={{
        borderColor: 'var(--line)',
        background: 'var(--panel)',
        boxShadow: '0 12px 32px -12px rgba(0,0,0,0.5)',
      }}
    >
      <FileText
        size={17}
        className="ml-1.5 mb-2.5 shrink-0"
        style={{ color: 'var(--ink-faint)' }}
      />

      {/* NOT disabled while busy: keeps focus, user can type the next message */}
      <textarea
        ref={ref}
        autoFocus={autoFocus}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Describe a product, specification, or ask a follow-up…"
        rows={1}
        className="flex-1 bg-transparent outline-none resize-none text-[14.5px] py-2 max-h-40 placeholder:opacity-50"
        style={{ color: 'var(--ink)' }}
      />

      <button
        onClick={() => onSend()}
        className="shrink-0 w-10 h-10 flex items-center justify-center rounded-xl transition-all hover:scale-[1.03] hover:opacity-90 disabled:opacity-40"
        style={{ background: 'var(--accent)', color: '#0b0d12' }}
        disabled={!value.trim() || busy}
      >
        <Send size={15} strokeWidth={2.5} />
      </button>
    </div>
  )
}

/* =========================================================
   MESSAGE
========================================================= */

function Message({ m }) {
  if (m.role === 'user') {
    return (
      <div className="flex justify-end gap-2.5">
        <div
          className="max-w-[78%] rounded-2xl rounded-br-md px-4 py-3 text-[14.5px] leading-relaxed whitespace-pre-wrap"
          style={{ background: 'var(--bubble-user)', color: 'var(--ink)' }}
        >
          {m.text}
        </div>

        <div
          className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 mt-0.5"
          style={{ background: 'var(--panel-raised)', color: 'var(--ink-soft)' }}
        >
          <User size={13} />
        </div>
      </div>
    )
  }

  return (
    <div className="flex gap-3">
      <div className="shrink-0 mt-0.5">
        <div
          className="w-9 h-9 rounded-full flex items-center justify-center"
          style={{ background: 'var(--panel)', border: '1px solid var(--line)' }}
        >
          <img src={logo} alt="IPS Assistant" className="h-8 w-8 rounded-full" />
        </div>
      </div>

      <div className="flex-1 min-w-0 max-w-[920px] space-y-4">
        <div
          className="rounded-2xl rounded-tl-md px-5 py-4"
          style={{
            background: 'var(--panel)',
            border: '1px solid var(--line)',
            boxShadow: '0 10px 30px rgba(0,0,0,0.10)',
          }}
        >
          <div
            className="flex items-center gap-2 mb-3 pb-3 border-b"
            style={{ borderColor: 'var(--line)' }}
          >
            <Sparkles size={14} style={{ color: 'var(--accent-2)' }} />
            <span
              className="text-[12px] font-medium uppercase tracking-[0.08em]"
              style={{ color: 'var(--ink-soft)' }}
            >
              IPS Assistant
            </span>
          </div>

          <div
            className="text-[14.5px] leading-7 whitespace-pre-wrap"
            style={{ color: 'var(--ink)' }}
          >
            {m.text}
          </div>
        </div>

        {/* Matched standards (this was missing -> cards never appeared) */}
        <ResultsSection results={m.results} />
      </div>
    </div>
  )
}

/* =========================================================
   RESULTS (standards returned by the model service)
========================================================= */

function ResultsSection({ results }) {
  const seen = new Set()

  const items = (Array.isArray(results) ? results : []).filter((r) => {
    if (!r || (!r.id && !r.title)) return false
    const key = `${(r.id || '').toLowerCase()}|${(r.title || '').toLowerCase()}`
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })

  if (items.length === 0) return null

  return (
    <section className="results-section">
      <div className="results-section-header">
        <div className="results-heading">
          <div className="results-heading-icon">
            <ListChecks size={16} />
          </div>
          <div>
            <h2>Matched Indian Standards</h2>
            <p>Retrieved from the verified procurement database</p>
          </div>
        </div>
        <div className="results-count">{items.length}</div>
      </div>

      <div className="results-list">
        {items.map((r, i) => {
          const allied = (Array.isArray(r.allied) ? r.allied : [])
            .filter(Boolean)
            .slice(0, 3)
          const hasCert =
            r.certification && r.certification.toLowerCase() !== 'not specified'

          return (
            <article
              key={`${r.id}-${i}`}
              className={
                'standard-card' +
                (i === items.length - 1 ? ' standard-card-last' : '')
              }
            >
              <div className="standard-card-top">
                <div className="standard-card-title-area">
                  <div className="standard-number-row">
                    <span className="standard-index">
                      {String(i + 1).padStart(2, '0')}
                    </span>
                    <span className="standard-type">
                      <FileText size={11} />
                      {r.id || 'Standard'}
                    </span>
                  </div>

                  {r.title && <h3 className="standard-title">{r.title}</h3>}
                  {r.version && (
                    <span className="standard-version">{r.version}</span>
                  )}
                </div>

                {typeof r.match === 'number' && (
                  <div className="match-badge">
                    <span>{r.match}%</span>
                    <small>match</small>
                  </div>
                )}
              </div>

              {(allied.length > 0 || hasCert) && (
                <div className="standard-details">
                  {allied.length > 0 && (
                    <div className="standard-detail">
                      <div className="detail-icon">
                        <Link2 size={13} />
                      </div>
                      <div className="detail-content">
                        <span className="detail-label">Technical / allied</span>
                        <div className="detail-values">
                          {allied.map((a, j) => (
                            <span key={j} className="detail-value">
                              {a.length > 300 ? `${a.slice(0, 300)}…` : a}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}

                  {hasCert && (
                    <div className="standard-detail">
                      <div className="detail-icon certification-icon">
                        <ShieldCheck size={13} />
                      </div>
                      <div className="detail-content">
                        <span className="detail-label">Certification</span>
                        <div className="detail-values">
                          <span className="detail-value certification-value">
                            {r.certification}
                          </span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </article>
          )
        })}
      </div>
    </section>
  )
}

/* =========================================================
   TYPING
========================================================= */

function TypingBubble() {
  return (
    <div className="flex gap-3">
      <div className="shrink-0 mt-0.5">
        <div
          className="w-9 h-9 rounded-full flex items-center justify-center"
          style={{ background: 'var(--panel)', border: '1px solid var(--line)' }}
        >
          <img src={logo} alt="IPS Assistant" className="h-8 w-8 rounded-full" />
        </div>
      </div>

      <div
        className="flex items-center gap-1 px-4 py-3 rounded-2xl self-start"
        style={{ background: 'var(--panel)', border: '1px solid var(--line)' }}
      >
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className="w-1.5 h-1.5 rounded-full dot"
            style={{
              background: 'var(--ink-faint)',
              animationDelay: `${i * 0.15}s`,
            }}
          />
        ))}
      </div>
    </div>
  )
}