import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { ArrowRight, Sparkles } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import logo from '../assets/logo.png'

export default function Login() {
  const { login, signup } = useAuth()
  const { showToast } = useToast()
  const navigate = useNavigate()
  const location = useLocation()

  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    try {
      if (mode === 'signup') {
        await signup({ name, email, password })
        setMode('login')
        setPassword('')
        showToast('Account created — sign in below.', 'success')
      } else {
        await login({ email, password })
        navigate(location.state?.from || '/app', { replace: true })
      }
    } catch (err) {
      showToast(err.message || 'Something went wrong', 'error')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div
      className="min-h-screen flex items-center justify-center px-6 relative overflow-hidden"
      style={{ background: 'var(--bg)' }}
    >
      <div
        className="absolute -top-40 -left-32 w-96 h-96 rounded-full blur-3xl opacity-20 pointer-events-none"
        style={{ background: 'var(--accent)' }}
      />
      <div
        className="absolute -bottom-40 -right-32 w-96 h-96 rounded-full blur-3xl opacity-20 pointer-events-none"
        style={{ background: 'var(--accent-2)' }}
      />

      <div className="w-full max-w-sm relative">
        <div className="flex items-center gap-2.5 justify-center mb-9">
          <div
            className="w-9 h-9 flex items-center justify-center rounded-xl"
          >
            <img src={logo} alt="logo" className="h-10 w-10 rounded-full" />
          </div>
          <span className="font-display font-semibold text-[20px] tracking-tight" style={{ color: 'var(--ink)' }}>
            IPS
          </span>
        </div>

        <div
          className="rounded-2xl border p-7"
          style={{ background: 'var(--panel)', borderColor: 'var(--line)' }}
        >
          <h1 className="font-display font-semibold text-[21px]" style={{ color: 'var(--ink)' }}>
            {mode === 'login' ? 'Sign in' : 'Create account'}
          </h1>
          <p className="mt-1.5 text-[13.5px]" style={{ color: 'var(--ink-soft)' }}>
            Access the standards recommendation workspace.
          </p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            {mode === 'signup' && (
              <Field label="Name" value={name} onChange={setName} placeholder="Prakash Dubey" required />
            )}
            <Field label="Email" value={email} onChange={setEmail} placeholder="you@department.gov.in" type="email" required />
            <Field label="Password" value={password} onChange={setPassword} placeholder="••••••••" type="password" required />

            <button
              type="submit"
              disabled={submitting}
              className="w-full flex items-center justify-center gap-2 text-[13.5px] font-semibold py-2.5 rounded-xl mt-2 transition-opacity hover:opacity-90 disabled:opacity-60"
              style={{ background: 'var(--accent)', color: '#0b0d12' }}
            >
              {submitting ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'}
              {!submitting && <ArrowRight size={14} strokeWidth={2.5} />}
            </button>
          </form>

          <p className="mt-5 text-[12.5px] text-center" style={{ color: 'var(--ink-soft)' }}>
            {mode === 'login' ? "Don't have an account? " : 'Already have an account? '}
            <button
              onClick={() => setMode(mode === 'login' ? 'signup' : 'login')}
              className="font-semibold hover:underline"
              style={{ color: 'var(--accent)' }}
            >
              {mode === 'login' ? 'Create one' : 'Sign in'}
            </button>
          </p>
        </div>
      </div>
    </div>
  )
}

function Field({ label, value, onChange, placeholder, type = 'text', required }) {
  return (
    <label className="block">
      <span className="text-[12px] font-medium" style={{ color: 'var(--ink-soft)' }}>{label}</span>
      <input
        type={type}
        required={required}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="mt-1.5 w-full text-[14px] px-3.5 py-2.5 rounded-xl border outline-none focus:border-[var(--accent)] transition-colors"
        style={{ borderColor: 'var(--line)', background: 'var(--surface)', color: 'var(--ink)' }}
      />
    </label>
  )
}
